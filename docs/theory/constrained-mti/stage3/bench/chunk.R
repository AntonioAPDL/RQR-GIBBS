# Standalone worker for the deterministic restart check. Called by restart.py.
args <- commandArgs(TRUE)
source("engine/mti.R")
RNGkind("Mersenne-Twister","Inversion","Rejection")
job <- read.csv(args[1],stringsAsFactors=FALSE)
record <- function(i) {
  r <- job[i,]
  set.seed(r$seed)
  x <- switch(r$law, exponential=rexp(r$n), lognormal=rlnorm(r$n,0,1.25),
              mirror=-rlnorm(r$n,0,1.25), tied=round(rexp(r$n),1))
  e <- if (r$law %in% c("lognormal","mirror"))
         .1*sqrt(expm1(1.25^2)*exp(1.25^2)) else .1
  out <- lapply(c("common","ordinary","plugin"),function(method) {
    z <- mti_infer(x,e,rule=if(method=="plugin") "plugin" else "common",
                   ordinary=method=="ordinary")
    h <- z$fit
    stopifnot(h$closed_count>=z$k)
    data.frame(id=r$id,seed=r$seed,n=r$n,law=r$law,method=method,
               status=z$status,k=z$k,lo=as.character(h$lower),hi=as.character(h$upper),
               tilt=as.character(h$tilt),closed_count=h$closed_count,
               budget=as.character(z$budget))
  })
  do.call(rbind,out)
}
rows <- do.call(rbind,lapply(seq_len(nrow(job)), record))
write.csv(rows,args[2],row.names=FALSE,quote=TRUE)
