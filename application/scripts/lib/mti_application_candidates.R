mac_stop <- function(...) stop(..., call. = FALSE)

mac_sha256 <- function(path) digest::digest(file = path, algo = "sha256")

mac_source <- function(path, record, download = FALSE) {
  valid <- function(x) file.exists(x) && file.info(x)$size == record$bytes &&
    identical(mac_sha256(x), record$sha256)
  if (file.exists(path)) {
    if (!valid(path)) mac_stop("Changed source bytes: ", path)
    return(path)
  }
  if (!isTRUE(download)) mac_stop("Source absent; downloading requires explicit opt-in: ", path)
  dir.create(dirname(path), recursive = TRUE, showWarnings = FALSE)
  temp <- tempfile("source-", tmpdir = dirname(path))
  on.exit(unlink(temp), add = TRUE)
  utils::download.file(record$url, temp, quiet = TRUE, mode = "wb")
  if (!valid(temp)) mac_stop("Downloaded source bytes do not match: ", record$id)
  if (!file.rename(temp, path)) mac_stop("Cannot preserve verified source: ", path)
  path
}

mac_frame <- function(d, columns) {
  if (!is.data.frame(d) || !all(columns %in% names(d)) || !nrow(d))
    mac_stop("Missing required columns or observations.")
}

mac_ids <- function(x, unique = FALSE) {
  if (anyNA(x) || any(!nzchar(trimws(as.character(x)))) ||
    (unique && anyDuplicated(x))) mac_stop("Missing or duplicate observation identifiers.")
  invisible(TRUE)
}

mac_summary <- function(id, values, unit, group, source_rows, note) {
  if (!is.numeric(values) || !length(values) || any(is.infinite(values)))
    mac_stop("Responses must be numeric and finite when observed.")
  if (length(unit) != length(values) || length(group) != length(values))
    mac_stop("Observation and identifier lengths differ.")
  mac_ids(unit); mac_ids(group)
  x <- values[!is.na(values)]
  if (!length(x)) mac_stop("No observed responses.")
  variance <- mean((x - mean(x))^2)
  tab <- table(group)
  data.frame(candidate = id, source_rows = source_rows, measurement_rows = length(values),
    distinct_unit_ids = length(unique(unit)), sampling_groups = length(tab),
    min_measurements_per_group = min(tab), max_measurements_per_group = max(tab),
    missing_responses = sum(is.na(values)), distinct_values = length(unique(x)),
    largest_tie = max(table(x)), descriptive_skewness =
      if (variance > 0) mean((x - mean(x))^3) / variance^1.5 else NA_real_,
    repeated_unit_ids = anyDuplicated(unit) > 0, independence_established = FALSE,
    interpretation = note, stringsAsFactors = FALSE)
}

mac_syringe <- function(d) {
  samples <- paste0("Sample", 1:6)
  mac_frame(d, c("Hour", samples)); mac_ids(d$Hour, unique = TRUE)
  if (!all(vapply(d[samples], is.numeric, logical(1)))) mac_stop("Nonnumeric diameter.")
  mac_summary("syringe_diameter", as.vector(t(as.matrix(d[samples]))),
    as.vector(t(outer(d$Hour, samples, paste, sep = "/"))), rep(d$Hour, each = 6),
    nrow(d), "Distinct sample slots within hours; independence and physical units require confirmation.")
}

mac_thickness <- function(d) {
  mac_frame(d, c("Position", "Size", "Tablet", "Replicate", "Day", "Operator", "Thickness [micron]"))
  for (name in c("Position", "Size", "Tablet", "Replicate", "Day", "Operator")) mac_ids(d[[name]])
  key <- d[c("Tablet", "Position", "Replicate", "Day", "Operator")]
  if (anyDuplicated(key)) mac_stop("Duplicate measurement keys.")
  if (any(vapply(split(d$Size, d$Tablet), function(x) length(unique(x)) != 1, logical(1))))
    mac_stop("Tablet identifier belongs to multiple size classes.")
  mac_summary("tablet_thickness", d[["Thickness [micron]"]], d$Tablet, d$Size, nrow(d),
    "Row-weighted description of repeated measurements; five distinct tablets per size, not 225 independent tablets.")
}

mac_weight <- function(d) {
  mac_frame(d, c("part_id", "Weight target value", "Weight value"))
  mac_ids(d$part_id, unique = TRUE); mac_ids(d[["Weight target value"]])
  mac_summary("tablet_weight", d[["Weight value"]], d$part_id, d[["Weight target value"]], nrow(d),
    "Part IDs are unique; target value is not a verified lot identifier and units remain ambiguous.")
}

mac_gear <- function(path) {
  header <- readLines(path, n = 25, warn = FALSE)
  if (length(header) != 25 || !grepl("GEAR DIAMETER", header[1], fixed = TRUE) ||
    !grepl("DIAMETER", header[24], fixed = TRUE)) mac_stop("Unexpected gear source header.")
  d <- utils::read.table(path, skip = 25, col.names = c("diameter", "batch"))
  mac_ids(d$batch)
  mac_summary("gear_diameter", d$diameter, seq_len(nrow(d)), d$batch, nrow(d),
    "Ten source batches; individual rows do not establish iid sampling across batches.")
}

mac_cells <- function(sheet, shared_strings) {
  cells <- xml2::xml_find_all(sheet, "//*[local-name()='c']")
  address <- xml2::xml_attr(cells, "r")
  mac_ids(address, unique = TRUE)
  value <- xml2::xml_text(xml2::xml_find_first(cells, "./*[local-name()='v']"))
  type <- xml2::xml_attr(cells, "t")
  shared <- which(!is.na(type) & type == "s")
  index <- suppressWarnings(as.numeric(value[shared]))
  if (anyNA(index) || any(index < 0 | index != floor(index) | index >= length(shared_strings)))
    mac_stop("Invalid shared-string index in workbook.")
  value[shared] <- shared_strings[index + 1L]
  inline <- which(!is.na(type) & type == "inlineStr")
  value[inline] <- vapply(cells[inline], function(x)
    paste(xml2::xml_text(xml2::xml_find_all(x, ".//*[local-name()='t']")), collapse = ""), character(1))
  data.frame(cell = address, value = value, stringsAsFactors = FALSE)
}

mac_minitablets <- function(path) {
  workbook <- xml2::read_xml(unz(path, "xl/workbook.xml"))
  sheets <- xml2::xml_attr(xml2::xml_find_all(workbook, "//*[local-name()='sheet']"), "name")
  if (length(sheets) != 6 || sheets[4] != "Tablet_uniformity+RTS")
    mac_stop("Unexpected minitablet workbook layout.")
  xml <- xml2::read_xml(unz(path, "xl/sharedStrings.xml"))
  shared <- vapply(xml2::xml_find_all(xml, "//*[local-name()='si']"), function(x)
    paste(xml2::xml_text(xml2::xml_find_all(x, ".//*[local-name()='t']")), collapse = ""), character(1))
  cells <- mac_cells(xml2::read_xml(unz(path, "xl/worksheets/sheet4.xml")), shared)
  get <- function(address) cells$value[match(address, cells$cell)]
  if (!identical(get("B2"), "Mass uniformity [mg]") ||
    !identical(get(c("B3", "C3", "D3")), c("B1", "B2", "B4")) ||
    !identical(get("A15"), "Average")) mac_stop("Unexpected mass-unit or batch headers.")
  mass <- do.call(rbind, lapply(c("B", "C", "D"), function(column) {
    addresses <- paste0(column, 5:14)
    values <- suppressWarnings(as.numeric(get(addresses)))
    if (anyNA(values) || any(!is.finite(values))) mac_stop("Missing or nonnumeric minitablet masses.")
    data.frame(batch = get(paste0(column, 3)), response = "tablet mass", units = "mg",
      recorded_mass_values = length(values), source_cells = paste0(column, "5:", column, "14"),
      distinct_values = length(unique(values)), independence_established = FALSE,
      interpretation = "Ten mass values in one formulation batch; no pooling across batches.")
  }))
  list(workbook_sheets = data.frame(sheet_index = seq_along(sheets), sheet = sheets),
    minitablet_mass_counts = mass)
}

mac_range_confidence <- function(n, content) {
  if (any(!is.finite(n) | n < 2 | n != floor(n)) ||
    any(!is.finite(content) | content <= 0 | content >= 1)) mac_stop("Invalid n or content.")
  stats::pbeta(1 - content, 2, n - 1)
}

mac_minimum_n <- function(content, confidence) {
  if (length(content) != 1 || length(confidence) != 1 ||
    !is.finite(confidence) || confidence <= 0 || confidence >= 1) mac_stop("Invalid confidence.")
  n <- 2L
  while (mac_range_confidence(n, content) < confidence) {
    if (n > 1e7) mac_stop("Requested sample size exceeds review limit.")
    n <- n + 1L
  }
  n
}

mac_decisions <- function(candidates) {
  required <- c("raw_access", "units_confirmed", "population_defined", "sampling_suitable",
    "two_sided_purpose", "unequal_tails_suitable", "reuse_terms_adequate", "prior_scale_reviewed")
  if (!length(candidates)) mac_stop("No candidate records supplied.")
  ids <- vapply(candidates, `[[`, character(1), "id")
  mac_ids(ids, unique = TRUE)
  do.call(rbind, lapply(candidates, function(x) {
    if (length(x$criteria) != length(required) || anyDuplicated(names(x$criteria)) ||
      !setequal(names(x$criteria), required)) mac_stop("Missing or duplicate scientific review criteria.")
    if (!all(vapply(x$criteria, function(y) is.null(y) ||
      (is.logical(y) && length(y) == 1 && !is.na(y)), logical(1))))
      mac_stop("Criteria must be true, false, or null.")
    criteria <- x$criteria[required]
    unresolved <- required[!vapply(criteria, isTRUE, logical(1))]
    failed <- required[vapply(criteria, function(y) identical(y, FALSE), logical(1))]
    unconfirmed <- required[vapply(criteria, is.null, logical(1))]
    data.frame(candidate = x$id, disposition = x$disposition,
      eligible_for_study_design = !length(unresolved), unresolved = paste(unresolved, collapse = ";"),
      failed_criteria = paste(failed, collapse = ";"),
      unconfirmed_criteria = paste(unconfirmed, collapse = ";"),
      reason = x$reason, source = x$source, stringsAsFactors = FALSE)
  }))
}

mac_review <- function(config, download = FALSE) {
  if (!length(config$sources)) mac_stop("No source records supplied.")
  source_ids <- vapply(config$sources, `[[`, character(1), "id")
  source_files <- vapply(config$sources, `[[`, character(1), "file")
  mac_ids(source_ids, unique = TRUE); mac_ids(source_files, unique = TRUE)
  if (any(source_files != basename(source_files)) || any(source_files %in% c(".", "..")))
    mac_stop("Source filenames must remain directly inside the cache directory.")
  # Downloaded R/Rmd files are documentation bytes only; never source them.
  paths <- setNames(vapply(config$sources, function(x)
    mac_source(file.path(config$cache_dir, x$file), x, download), character(1)),
    source_ids)
  csv <- function(id) utils::read.csv(paths[[id]], check.names = FALSE, stringsAsFactors = FALSE)
  counts <- rbind(mac_syringe(csv("syringe")), mac_thickness(csv("thickness")),
    mac_weight(csv("weight")), mac_gear(paths[["gear"]]))
  if (!identical(as.integer(counts$source_rows), c(25L, 675L, 137L, 100L)) ||
    !identical(as.integer(counts$distinct_unit_ids), c(150L, 15L, 137L, 100L)))
    mac_stop("Unexpected source observation or unit counts.")
  source_records <- do.call(rbind, lapply(config$sources, function(x)
    data.frame(id = x$id, file = x$file, bytes = x$bytes, sha256 = x$sha256, url = x$url)))
  feasibility <- data.frame(content = c(.90, .95, .99), confidence = .95)
  feasibility$minimum_n <- vapply(feasibility$content, mac_minimum_n, integer(1), confidence = .95)
  feasibility$range_confidence_at_n40 <- mac_range_confidence(40, feasibility$content)
  c(list(source_records = source_records, observation_summary = counts,
    candidate_decisions = mac_decisions(config$candidates), sample_range_feasibility = feasibility),
    mac_minitablets(paths[["minitablets"]]))
}

mac_write_review <- function(review, directory, verify = FALSE) {
  if (!verify) dir.create(directory, recursive = TRUE, showWarnings = FALSE)
  for (name in names(review)) {
    path <- file.path(directory, paste0(name, ".csv"))
    temp <- tempfile(fileext = ".csv")
    utils::write.csv(review[[name]], temp, row.names = FALSE, na = "")
    same <- file.exists(path) && identical(readBin(path, "raw", file.info(path)$size),
      readBin(temp, "raw", file.info(temp)$size))
    if (verify && !same) { unlink(temp); mac_stop("Review evidence differs: ", path) }
    if (!verify && !file.copy(temp, path, overwrite = TRUE)) mac_stop("Cannot write review evidence.")
    unlink(temp)
  }
  invisible(TRUE)
}
