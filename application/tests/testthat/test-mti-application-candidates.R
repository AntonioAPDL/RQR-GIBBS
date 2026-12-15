mac_env <- function() {
  e <- new.env(parent = globalenv())
  sys.source(testthat::test_path("..", "..", "scripts", "lib", "mti_application_candidates.R"), e)
  e
}

test_that("source reads require opt-in and reject modified bytes without overwriting", {
  e <- mac_env()
  f <- tempfile(); on.exit(unlink(f), add = TRUE)
  expect_error(e$mac_source(f, list()), "explicit opt-in")
  writeLines("original", f)
  record <- list(bytes = file.info(f)$size, sha256 = e$mac_sha256(f))
  expect_identical(e$mac_source(f, record), f)
  writeLines("modified", f)
  before <- readBin(f, "raw", file.info(f)$size)
  expect_error(e$mac_source(f, record, download = TRUE), "Changed source bytes")
  expect_identical(readBin(f, "raw", file.info(f)$size), before)
})

test_that("repeated measurements are distinct from physical tablets", {
  e <- mac_env()
  d <- data.frame(Position = "P1", Size = rep(c("L", "M"), each = 4),
    Tablet = rep(c("L001", "L002", "M001", "M002"), each = 2),
    Replicate = rep(1:2, 4), Day = "D1", Operator = "A", check.names = FALSE)
  d[["Thickness [micron]"]] <- seq_len(8)
  original <- d
  s <- e$mac_thickness(d)
  expect_identical(d, original)
  expect_equal(s$measurement_rows, 8)
  expect_equal(s$distinct_unit_ids, 4)
  expect_equal(s$sampling_groups, 2)
  expect_true(s$repeated_unit_ids)
  expect_false(s$independence_established)
  expect_error(e$mac_thickness(rbind(d, d[1, ])), "Duplicate measurement keys")
  d$Tablet[1] <- NA
  expect_error(e$mac_thickness(d), "identifiers")
  d <- original; d$Size[1] <- "M"
  expect_error(e$mac_thickness(d), "multiple size classes")
  d <- original; names(d)[names(d) == "Thickness [micron]"] <- "Thickness [mm]"
  expect_error(e$mac_thickness(d), "required columns")
})

test_that("wide hourly measurements preserve group membership without asserting independence", {
  e <- mac_env()
  d <- data.frame(Hour = c("H1", "H2"))
  for (j in 1:6) d[[paste0("Sample", j)]] <- c(j, j + 6)
  d$Sample1[1] <- NA_real_
  x <- e$mac_syringe(d)
  expect_equal(x$measurement_rows, 12)
  expect_equal(x$distinct_unit_ids, 12)
  expect_equal(x$sampling_groups, 2)
  expect_equal(x$missing_responses, 1)
  expect_false(x$independence_established)
  expect_equal(e$mac_syringe(d[2:1, ]), x)
  d$Hour[2] <- "H1"
  expect_error(e$mac_syringe(d), "identifiers")
})

test_that("invalid responses and duplicate part IDs are rejected", {
  e <- mac_env()
  d <- data.frame(part_id = 1:3, check.names = FALSE)
  d[["Weight target value"]] <- 1
  d[["Weight value"]] <- c(1, 1, 2)
  expect_equal(e$mac_weight(d)$largest_tie, 2)
  d$part_id[2] <- 1
  expect_error(e$mac_weight(d), "identifiers")
  expect_error(e$mac_summary("test", c(1, Inf), 1:2, 1:2, 2, "test"), "finite")
  expect_error(e$mac_summary("test", c(NA_real_, NA_real_), 1:2, 1:2, 2, "test"), "No observed")
  expect_error(e$mac_summary("test", 1:2, 1, 1:2, 2, "test"), "lengths")
})

test_that("sample range limits agree with the exact finite-sample probability", {
  e <- mac_env()
  for (n in c(2, 40, 50, 100, 500, 1000)) for (content in c(.9, .95, .99))
    expect_equal(e$mac_range_confidence(n, content),
      1 - n * content^(n - 1) + (n - 1) * content^n, tolerance = 1e-12)
  expect_equal(vapply(c(.9, .95, .99), e$mac_minimum_n, integer(1), confidence = .95), c(46L, 93L, 473L))
  expect_equal(e$mac_range_confidence(40, .95), .6009359349, tolerance = 1e-9)
  expect_error(e$mac_range_confidence(1, .9), "Invalid")
  expect_error(e$mac_range_confidence(50, 1), "Invalid")
  expect_error(e$mac_minimum_n(.9, 1), "Invalid")
})

test_that("the gear reader validates its source format", {
  e <- mac_env()
  f <- tempfile(); on.exit(unlink(f), add = TRUE)
  writeLines("unrecognized format", f)
  expect_error(e$mac_gear(f), "Unexpected gear source header")
})

test_that("spreadsheet cells use structured strings and reject ambiguous indices", {
  e <- mac_env()
  sheet <- xml2::read_xml(paste0("<worksheet><sheetData><row>",
    "<c r='A1' t='s'><v>0</v></c><c r='B1'><v>10.2</v></c>",
    "<c r='C1' t='inlineStr'><is><t>mass</t></is></c>",
    "</row></sheetData></worksheet>"))
  expect_equal(e$mac_cells(sheet, "mg")$value, c("mg", "10.2", "mass"))
  expect_error(e$mac_cells(sheet, character()), "shared-string index")
  bad <- xml2::read_xml("<worksheet><c r='A1'/><c r='A1'/></worksheet>")
  expect_error(e$mac_cells(bad, character()), "identifiers")
})

test_that("unknown scientific criteria cannot become eligibility and model results are unused", {
  e <- mac_env()
  criteria <- as.list(setNames(rep(TRUE, 8), c("raw_access", "units_confirmed", "population_defined",
    "sampling_suitable", "two_sided_purpose", "unequal_tails_suitable", "reuse_terms_adequate", "prior_scale_reviewed")))
  candidate <- list(id = "test", source = "public source", disposition = "reviewed",
    reason = "description", criteria = criteria)
  expect_true(e$mac_decisions(list(candidate))$eligible_for_study_design)
  duplicate <- candidate
  duplicate$criteria <- c(duplicate$criteria, list(raw_access = FALSE))
  expect_error(e$mac_decisions(list(duplicate)), "duplicate scientific")
  expect_error(e$mac_decisions(list(candidate, candidate)), "identifiers")
  expect_error(e$mac_decisions(list()), "No candidate")
  candidate$criteria$unequal_tails_suitable <- FALSE
  expect_false(e$mac_decisions(list(candidate))$eligible_for_study_design)
  expect_equal(e$mac_decisions(list(candidate))$failed_criteria, "unequal_tails_suitable")
  expect_equal(e$mac_decisions(list(candidate))$unconfirmed_criteria, "")
  candidate$criteria$unequal_tails_suitable <- TRUE
  candidate$criteria["sampling_suitable"] <- list(NULL)
  expect_false(e$mac_decisions(list(candidate))$eligible_for_study_design)
  expect_equal(e$mac_decisions(list(candidate))$failed_criteria, "")
  expect_equal(e$mac_decisions(list(candidate))$unconfirmed_criteria, "sampling_suitable")
  candidate$model_width_gain <- 1000
  expect_false(e$mac_decisions(list(candidate))$eligible_for_study_design)
  candidate$criteria$units_confirmed <- "unknown"
  expect_error(e$mac_decisions(list(candidate)), "true, false, or null")
  candidate$criteria$units_confirmed <- TRUE
  candidate$criteria$raw_access <- NULL
  expect_error(e$mac_decisions(list(candidate)), "Missing or duplicate scientific")
})

test_that("source identifiers and paths are checked before accessing files", {
  e <- mac_env()
  expect_error(e$mac_review(list(sources = list())), "No source")
  record <- list(id = "one", file = "one.csv")
  expect_error(e$mac_review(list(sources = list(record, record))), "identifiers")
  second <- list(id = "two", file = "one.csv")
  expect_error(e$mac_review(list(sources = list(record, second))), "identifiers")
  record$file <- "../outside.csv"
  expect_error(e$mac_review(list(sources = list(record))), "inside the cache")
})

test_that("command-line options cannot trigger fitting or ambiguous modes", {
  root <- normalizePath(testthat::test_path("..", "..", ".."))
  script <- file.path(root, "application/scripts/review_mti_application_candidates.R")
  protected <- c("main.tex", "rqr-gibbs-supplement.tex",
    "docs/data/application_candidates_20261215/candidate_decisions.csv")
  paths <- file.path(root, protected)
  before <- vapply(paths, function(x) digest::digest(file = x, algo = "sha256"), character(1))
  invalid <- list(character(), "--fit", c("--prepare", "--verify"),
    c("--verify", "--download"), c("--prepare", "--prepare"))
  for (args in invalid) {
    output <- suppressWarnings(system2(file.path(R.home("bin"), "Rscript"),
      c(shQuote(script), args), stdout = TRUE, stderr = TRUE))
    expect_equal(attr(output, "status"), 1)
    expect_true(any(grepl("No fitting mode exists", output, fixed = TRUE)))
  }
  expect_identical(vapply(paths, function(x) digest::digest(file = x, algo = "sha256"), character(1)), before)
})

test_that("offline evidence verification detects changed summaries without rewriting them", {
  e <- mac_env()
  directory <- tempfile(); on.exit(unlink(directory, recursive = TRUE), add = TRUE)
  review <- list(checks = data.frame(a = 1, b = "unit"))
  expect_invisible(e$mac_write_review(review, directory))
  expect_invisible(e$mac_write_review(review, directory, verify = TRUE))
  path <- file.path(directory, "checks.csv")
  writeLines("changed", path)
  expect_error(e$mac_write_review(review, directory, verify = TRUE), "differs")
  expect_equal(readLines(path), "changed")
})

test_that("committed assessment has no suitable replacement or implied tolerance guarantee", {
  e <- mac_env()
  root <- testthat::test_path("..", "..", "..")
  config <- jsonlite::fromJSON(file.path(root, "application/config/application_candidates_20261215.json"),
    simplifyVector = FALSE)
  expect_equal(length(config$sources), 10)
  expect_false(anyDuplicated(vapply(config$sources, `[[`, character(1), "id")) > 0)
  expect_true(all(vapply(config$sources, function(x)
    grepl("^[a-f0-9]{64}$", x$sha256) && x$bytes > 0, logical(1))))
  decision <- e$mac_decisions(config$candidates)
  expect_false(any(decision$eligible_for_study_design))
  expect_equal(nrow(decision), 8)
  expect_equal(decision$failed_criteria[decision$candidate == "syringe_diameter"], "")
  expect_true(grepl("prior_scale_reviewed", decision$unconfirmed_criteria[
    decision$candidate == "syringe_diameter"], fixed = TRUE))
  expect_equal(decision$failed_criteria[decision$candidate == "needle_shield_force"], "raw_access")
  f <- file.path(root, config$evidence_dir, "observation_summary.csv")
  if (file.exists(f)) {
    x <- read.csv(f)
    expect_equal(x$measurement_rows, c(150, 675, 137, 100))
    expect_equal(x$distinct_unit_ids, c(150, 15, 137, 100))
    expect_false(any(x$independence_established))
  }
  f <- file.path(root, config$evidence_dir, "minitablet_mass_counts.csv")
  if (file.exists(f)) {
    x <- read.csv(f)
    expect_equal(x$recorded_mass_values, c(10, 10, 10))
    expect_equal(x$batch, c("B1", "B2", "B4"))
    expect_false(any(x$independence_established))
  }
})

test_that("current application documentation matches the reported LaTeX inputs", {
  root <- normalizePath(testthat::test_path("..", "..", ".."))
  cfg_path <- "application/config/mti_fixed_prior_reporting_20261115.json"
  cfg <- jsonlite::fromJSON(file.path(root, cfg_path))
  readme <- readLines(file.path(root, "README.md"))
  start <- match("## Pharmaceutical Application", readme)
  historical <- match("### Historical Reproduction", readme)
  expect_true(is.finite(start) && is.finite(historical) && historical > start)
  current <- paste(readme[start:(historical - 1L)], collapse = "\n")
  for (path in c(cfg_path, cfg$evidence_dir, cfg$table_dir, cfg$figure_dir)) {
    expect_match(current, path, fixed = TRUE)
    expect_true(file.exists(file.path(root, path)))
  }
  expect_match(current, "make verify-mti-fixed-prior-report", fixed = TRUE)
  expect_match(current, "make verify-pharma-source", fixed = TRUE)
  expect_false(grepl("pharma_tolerance_application_mti_only_20261020.json", current, fixed = TRUE))
  expect_false(grepl("make pharma-mti-application-report", current, fixed = TRUE))
  expect_false(grepl("chronological", current, fixed = TRUE))
  main <- paste(readLines(file.path(root, "main.tex")), collapse = "\n")
  supplement <- paste(readLines(file.path(root, "rqr-gibbs-supplement.tex")), collapse = "\n")
  for (path in c(file.path(cfg$table_dir, "fct_tensile.tex"),
    file.path(cfg$figure_dir, "pharma_tensile.png"))) expect_match(main, path, fixed = TRUE)
  expect_match(supplement, file.path(cfg$table_dir, "tbl_rsd_weight.tex"), fixed = TRUE)
  expect_match(supplement, file.path(cfg$table_dir, "application_comparison.tex"), fixed = TRUE)
})
