#!/usr/bin/env Rscript
arguments <- commandArgs(FALSE)
script <- sub("--file=", "", arguments[startsWith(arguments, "--file=")][1], fixed = TRUE)
setwd(normalizePath(file.path(dirname(script), "..", ".."), mustWork = TRUE))
source("application/scripts/lib/mti_application_candidates.R")
args <- commandArgs(TRUE)
if (anyDuplicated(args) || any(!args %in% c("--prepare", "--verify", "--download")) ||
  sum(c("--prepare", "--verify") %in% args) != 1L ||
  ("--verify" %in% args && "--download" %in% args))
  mac_stop("Use --prepare [--download] or --verify. No fitting mode exists.")
config <- jsonlite::fromJSON("application/config/application_candidates_20261215.json", simplifyVector = FALSE)
protected <- system2("git", c("ls-files", "--", "main.tex", "rqr-gibbs-supplement.tex",
  "refs.bib", "application/config", "tables", "figures/data"), stdout = TRUE)
before <- vapply(protected, mac_sha256, character(1))
review <- mac_review(config, download = "--download" %in% args)
mac_write_review(review, config$evidence_dir, verify = "--verify" %in% args)
if (!identical(before, vapply(protected, mac_sha256, character(1))))
  mac_stop("The review changed existing manuscript, configuration or reported data.")
print(review$candidate_decisions[c("candidate", "disposition", "eligible_for_study_design")], row.names = FALSE)
cat("Public source assessment completed. No fits, prior changes or manuscript replacements.\n")
