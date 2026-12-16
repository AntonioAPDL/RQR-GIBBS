# Repeated calls without explicit GC check that temporary external pointers
# do not exhaust physical memory in a moderate, single-worker batch.
source("engine/mti.R")
rss <- function(name) {
  v <- grep(paste0("^",name,":"), readLines("/proc/self/status"), value=TRUE)
  as.numeric(strsplit(v, "[[:space:]]+")[[1]][2])/1024
}
set.seed(31071963L + 290000000L)
n <- 5000
k <- mti_count(n)
e <- .1*sqrt(expm1(1.25^2)*exp(1.25^2))
invisible(mti_infer(rlnorm(n,0,1.25),e))
invisible(gc())
out <- data.frame()
for (b in 0:10) {
  if (b>0) {
    tic <- proc.time()[["elapsed"]]
    for (i in seq_len(50L)) {
      z <- mti_infer(rlnorm(n,0,1.25),e)
      stopifnot(z$fit$closed_count >= k, z$status=="adjusted")
    }
    elapsed <- proc.time()[["elapsed"]]-tic
  } else elapsed <- 0
  out <- rbind(out,data.frame(draws=b*50,seconds=elapsed,rss=rss("VmRSS"),peak=rss("VmHWM")))
}
print(out)
invisible(gc())
cat("RSS after full collection",rss("VmRSS"),"MiB\n")
