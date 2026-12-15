#!/usr/bin/env Rscript

script <- normalizePath("figures/generate_tolerance_validation_primary_figure.R",
                        winslash = "/", mustWork = TRUE)
work_dir <- tempfile("tolerance-primary-figure-test-")
dir.create(work_dir, recursive = TRUE, showWarnings = FALSE)
on.exit(unlink(work_dir, recursive = TRUE, force = TRUE), add = TRUE)

row <- function(dgp, n, content, rep, method, success = TRUE,
                infeasible = FALSE, width = 2) {
  data.frame(
    dgp_id = dgp,
    n = n,
    guaranteed_content = content,
    tolerance_confidence = 0.95,
    method_id = method,
    success = success,
    infeasible = infeasible,
    width = width,
    stringsAsFactors = FALSE
  )
}

primary <- do.call(rbind, lapply(c("normal", "student_t3"), function(dgp) {
  do.call(rbind, lapply(c(500L, 1000L), function(n) {
    do.call(rbind, lapply(c(0.90, 0.95, 0.99), function(content) {
      do.call(rbind, lapply(1:4, function(rep) {
        rbind(
          row(dgp, n, content, rep, "tcsp_mc",
              success = !(dgp == "student_t3" && rep == 1L),
              width = 2 + content + rep / 10),
          row(dgp, n, content, rep, "wilks_minmax",
              success = TRUE, width = 4 + content + rep / 10)
        )
      }))
    }))
  }))
}))
young <- do.call(rbind, lapply(c("normal", "student_t3"), function(dgp) {
  do.call(rbind, lapply(c(500L, 1000L), function(n) {
    do.call(rbind, lapply(c(0.90, 0.95, 0.99), function(content) {
      do.call(rbind, lapply(1:4, function(rep) {
        row(dgp, n, content, rep, "young_mathew",
            success = rep != 1L || dgp == "normal",
            width = 1.8 + content + rep / 10)
      }))
    }))
  }))
}))
mti <- do.call(rbind, lapply(c("normal", "student_t3"), function(dgp) {
  do.call(rbind, lapply(c(500L, 1000L), function(n) {
    do.call(rbind, lapply(c(0.90, 0.95, 0.99), function(content) {
      do.call(rbind, lapply(1:4, function(rep) {
        row(dgp, n, content, rep,
            "mti_ecm_adaptive_screen_p995",
            success = rep != 1L || dgp == "normal",
            width = 1.7 + content + rep / 10)
      }))
    }))
  }))
}))

primary_path <- file.path(work_dir, "primary.csv")
young_path <- file.path(work_dir, "young.csv")
mti_path <- file.path(work_dir, "mti.csv")
policy_path <- file.path(work_dir, "policy.csv")
utils::write.csv(primary, primary_path, row.names = FALSE)
utils::write.csv(young, young_path, row.names = FALSE)
utils::write.csv(mti, mti_path, row.names = FALSE)
utils::write.csv(expand.grid(
  n = c(500L, 1000L),
  content = c(0.90, 0.95, 0.99),
  KEEP.OUT.ATTRS = FALSE
), policy_path, row.names = FALSE)
policy <- utils::read.csv(policy_path, stringsAsFactors = FALSE)
policy <- transform(
  policy,
  policy_id = "test_adaptive_policy",
  method_id = "mti_ecm_adaptive_cell",
  source_method_id = "mti_ecm_adaptive_screen_p995",
  tolerance_confidence = 0.95
)
policy <- policy[, c(
  "policy_id", "method_id", "source_method_id", "n", "content",
  "tolerance_confidence"
)]
utils::write.csv(policy, policy_path, row.names = FALSE)
out_dir <- file.path(work_dir, "figures")

status <- system2(
  "Rscript",
  c(script, paste0("--primary-results=", primary_path),
    paste0("--mti-ecm-results=", mti_path),
    paste0("--mti-ecm-policy-csv=", policy_path),
    paste0("--young-mathew-results=", young_path),
    paste0("--output-dir=", out_dir)),
  stdout = TRUE,
  stderr = TRUE
)
if (!identical(attr(status, "status"), NULL)) {
  cat(status, sep = "\n")
  stop("Tolerance validation primary figure generator failed.",
       call. = FALSE)
}

png_path <- file.path(out_dir, "fig04_tolerance_validation_primary.png")
manifest_path <- file.path(
  out_dir, "tolerance_validation_primary_figure_manifest.csv"
)
stopifnot(file.exists(png_path), file.exists(manifest_path))
stopifnot(file.info(png_path)$size > 10000)

manifest <- utils::read.csv(manifest_path, stringsAsFactors = FALSE)
stopifnot("method_ids" %in% names(manifest))
stopifnot(all(manifest$method_ids ==
                "mti_ecm_adaptive_cell;young_mathew;wilks_minmax"))
stopifnot(any(grepl("fig04_tolerance_validation_primary.png",
                    manifest$relative_path, fixed = TRUE)))
stopifnot(any(grepl("primary.csv", manifest$relative_path, fixed = TRUE)))
stopifnot(any(grepl("mti.csv", manifest$relative_path, fixed = TRUE)))
stopifnot(any(grepl("policy.csv", manifest$relative_path, fixed = TRUE)))
stopifnot(any(grepl("young.csv", manifest$relative_path, fixed = TRUE)))

horizontal_dir <- file.path(work_dir, "horizontal")
horizontal_args <- c(script, paste0("--primary-results=", primary_path),
  paste0("--mti-ecm-results=", mti_path),
  paste0("--mti-ecm-policy-csv=", policy_path),
  paste0("--young-mathew-results=", young_path),
  paste0("--output-dir=", horizontal_dir),
  "--interval-layout=horizontal", "--delivery-y-min=0.7")
status <- system2("Rscript", horizontal_args, stdout = TRUE, stderr = TRUE)
stopifnot(is.null(attr(status, "status")))
horizontal_png <- file.path(horizontal_dir, basename(png_path))
horizontal_manifest <- utils::read.csv(file.path(horizontal_dir,
  basename(manifest_path)), stringsAsFactors = FALSE)
stopifnot(file.info(horizontal_png)$size > 10000,
          all(horizontal_manifest$interval_layout == "horizontal"),
          identical(horizontal_manifest$method_ids, manifest$method_ids))
first_hash <- digest::digest(file = horizontal_png, algo = "sha256")
status <- system2("Rscript", horizontal_args, stdout = TRUE, stderr = TRUE)
stopifnot(is.null(attr(status, "status")),
          identical(first_hash, digest::digest(file = horizontal_png, algo = "sha256")))
# The fixture has attainment 0.75: silently clipping it is disallowed.
clipped_args <- sub("--delivery-y-min=0.7", "--delivery-y-min=0.85",
                    horizontal_args, fixed = TRUE)
status <- suppressWarnings(system2("Rscript", clipped_args,
  stdout = TRUE, stderr = TRUE))
stopifnot(!is.null(attr(status, "status")),
          any(grepl("outside the displayed axis", status, fixed = TRUE)))
duplicate_path <- file.path(work_dir, "duplicate_ranges.csv")
utils::write.csv(data.frame(n = 100, content = .9,
  method_id = rep("mti_ecm_adaptive_cell", 2), delivery_min = .95,
  delivery_max = .99), duplicate_path, row.names = FALSE)
status <- suppressWarnings(system2("Rscript", c(script, "--primary-results=",
  "--mti-ecm-results=", paste0("--scenario-range-csv=", duplicate_path),
  paste0("--output-dir=", horizontal_dir), "--interval-layout=horizontal"),
  stdout = TRUE, stderr = TRUE))
stopifnot(!is.null(attr(status, "status")),
          any(grepl("one range per design/method", status, fixed = TRUE)))

cat("Tolerance validation primary figure test passed.\n")
