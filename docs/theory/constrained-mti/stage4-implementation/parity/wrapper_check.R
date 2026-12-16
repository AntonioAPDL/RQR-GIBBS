# Additional regression checks for research wrappers.
source("parity/mti4.R")
seed <- c(12345,2^31-1)
x <- (seq_len(500)/500)^2
e <- .01
fails <- function(expr) inherits(try(force(expr),silent=TRUE),"try-error")
stopifnot(fails(mti4_infer(x,e)),fails(mti4_infer(x,e,seed=c(-1,0))),
          fails(mti4_infer(x,e,seed=seed,B=0)),
          fails(mti4_infer(x,e,seed=seed,variance=.1)),
          fails(mti4_infer(x,e,method="anchor",variance=0)))
# Untouched fallbacks from Stage 3.
stopifnot(mti4_infer(x,0,seed=seed)$reason=="zero allowance",
          mti4_infer(round(x,2),e,seed=seed)$reason=="tied observations",
          mti4_infer(x[1:50],e,seed=seed)$reason=="range forced",
          mti4_infer(x[1:3],e,seed=seed)$fit$width==Inf)
one <- mti4_infer(x,e,seed=seed,B=1)
stopifnot(one$bootstrap$rank==2,one$bootstrap$raw==Inf,
          one$clipped_to_zero,one$budget==0)
under <- mti4_infer(x,e,method="anchor",variance=1e-12)
stopifnot(under$anchor$negative,under$applied_scale==0,
          under$budget==under$pilot_budget)
fit <- function(b,method) {
  if (method=="boot") mti4_infer(x*b,e*abs(b),seed=seed)
  else mti4_infer(x*b,e*abs(b),method="anchor",variance=.07*b^2)
}
for (method in c("boot","anchor")) {
  baseline <- fit(1,method)
  for (b in c(2^-500,-2^-500,2^500,-2^500)) {
    o <- fit(b,method)
    mapped <- sort(c(as.numeric(o$fit$lower),as.numeric(o$fit$upper))/b)
    stopifnot(o$status=="adjusted",o$orientation==sign(b)*baseline$orientation,
              mapped==c(as.numeric(baseline$fit$lower),as.numeric(baseline$fit$upper)),
              o$budget==baseline$budget*gmp::as.bigq(abs(b)),
              o$applied_scale==abs(b)*baseline$applied_scale)
  }
}
cat("Input, fallback, variance truncation, bootstrap rank, scale and sign tests passed.\n")
