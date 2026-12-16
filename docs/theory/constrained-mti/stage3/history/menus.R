# Run from the pinned source snapshot assembled by reproduce.sh.
Sys.setenv(OMP_NUM_THREADS=1, OPENBLAS_NUM_THREADS=1, MKL_NUM_THREADS=1)
library(rqrgibbs)
for (file in c("mti_gibbs_practical", "mti_profile_revision", "mti_gibbs_width_diagnosis",
               "mti_prior_screen", "mti_fixed_prior"))
  source(file.path("application/scripts/lib", paste0(file,".R")))
data.table::setDTthreads(1L)
RNGkind("Mersenne-Twister","Inversion","Rejection")
options(digits=17)
cfg <- mwd_json("application/config/mti_fixed_prior_20261114.json")
article <- mwd_json(mwd_json(cfg$diagnostic_config)$article_config)
stopifnot(mwd_file_hash(article$policy_csv)==article$policy_sha256)
context <- mps_context(cfg, tempdir())
design <- mfp_design("validation",cfg,context)
app <- mfp_application_design(cfg,context)
repaired <- new.env(parent=globalenv())
sys.source("repair.R", envir=repaired)
# Keep every trace, including discarded candidates, in the temporary work directory.
# Capture the return value from the original refinement call without changing it.
capture_refinement <- function(original) {
  force(original)
  function(...) {
    result <- original(...)
    saveRDS(result, paste0(Sys.getenv("MTI_TRACE_PREFIX"),"_refinement.rds"),compress=FALSE)
    result
  }
}
mfp_refine <- capture_refinement(mfp_refine)
repaired$mfp_refine <- capture_refinement(repaired$mfp_refine)
format_out <- function(d,path) {
  for (name in names(d)) if (is.double(d[[name]])) d[[name]] <- sprintf("%.17g",d[[name]])
  write.csv(d,path,row.names=FALSE)
}
replay <- function(id, application) {
  if (application) {
    task <- app[app$job_id==id,]
    ids <- context$training_ids[[task$training_key]]
    y <- context$observed[[task$response_id]][match(ids,context$observed$.analysis_row)]
    q0 <- context$scan$retained_fraction[context$scan$n==task$n & context$scan$content==task$content]
    seed <- 1670000000L+100L*id
    reference <- cfg$application_reference
    label <- paste0("app",id)
  } else {
    task <- design[design$job_id==id,]
    set.seed(task$data_seed)
    y <- context$laws[[task$response_id]]$r(task$n)
    q0 <- task$retained_fraction
    seed <- cfg$stages$validation$chain_seed_base+100L*id
    reference <- cfg$simulation_reference
    label <- paste0("sim",id)
  }
  rule <- context$policy[context$policy$n==task$n & context$policy$content==task$content,]
  stopifnot(nrow(task)==1,nrow(rule)==1,rule$screen==.995,length(y)==task$n)
  fit <- function(method) method(y,task$content,task$tolerance_confidence,q0,task$kappa,
    reference,context$profile,context$dp,as.list(rule[1,]),cfg$numerical,cfg$sampling,
    as.integer(seed),policy=NULL,sample_gibbs=FALSE)
  Sys.setenv(MTI_TRACE_PREFIX=label)
  r <- if (application) fit(repaired$mfp_fit_data) else fit(mfp_fit_data)
  reason <- if (isTRUE(r$returned)) "returned" else r$reason
  if (!application && identical(reason,"unresolved_profile_candidates")) {
    Sys.setenv(MTI_TRACE_PREFIX=paste0(label,"_retry"))
    retry <- fit(repaired$mfp_fit_data)
    cols <- c("candidate_index","target_content","mean_tilt","central_tilt")
    stopifnot(identical(r$candidates[cols],retry$candidates[cols]))
    r <- retry
  }
  stopifnot(!is.null(r$candidates))
  d <- r$candidates
  mark <- if (isTRUE(r$returned)) r$selected$candidate_index else 0
  fields <- c("candidate_index","target_content","mean_tilt","central_tilt",
              "initial_lower","initial_upper","initial_ecm_flag","lower","upper",
              "observed_count","ecm_converged","ecm_iterations","additional_iterations",
              "conditional_mode_cycles","knot_adjustments","coordinate_gap",
              "numerically_accurate","posterior_content_probability",
              "posterior_constraint_satisfied","base_mass","failure_reason")
  format_out(d[fields],paste0(label,"_candidates.csv"))
  format_out(data.frame(y=y),paste0(label,"_rows.csv"))
  info <- data.frame(label=label,law=task$response_id,n=task$n,c=task$content,
      rule=rule$screen,seed=if(application) NA_integer_ else task$data_seed,
      y_hash=r$sample_sha256,anchor=q0,rows=nrow(d),winner=mark,first=reason,
      final=if (r$returned) "returned" else r$reason)
  if (identical(label,"sim8001")) {
    # Exercise the true legacy no-return path with a deliberately unattainable gate.
    rule$screen <- rule$posterior_confidence <- .9999999
    Sys.setenv(MTI_TRACE_PREFIX=paste0(label,"_stress"))
    stress <- fit(mfp_fit_data)
    stopifnot(identical(stress$reason,"no_accurate_eligible_candidate"),
              identical(stress$candidates$target_content,d$target_content),
              identical(stress$candidates$mean_tilt,d$mean_tilt),
              identical(stress$candidates$lower,d$lower), identical(stress$candidates$upper,d$upper))
    cat("Control treatment",label,stress$reason,"\n")
  }
  cat(label,task$response_id,nrow(d),mark,reason,"\n")
  info
}
# Each finite menu is generated from raw data, count anchor and the actual policy.
simulations <- c(1,8001,10001,15001,37001,39001,41001,41002,48001,50001,55001)
applications <- c(1,33,1414,1503,2315,2960)
all <- c(lapply(simulations,replay,application=FALSE),
         lapply(applications,replay,application=TRUE))
format_out(do.call(rbind,all),"index.csv")
