# Stage 4 development interface. Source after building both shared libraries.
.mti4_here <- local({
  frames <- Filter(Negate(is.null), lapply(sys.frames(), function(f) f$ofile))
  if (!length(frames)) stop("Use source() on parity/mti4.R")
  dirname(normalizePath(tail(frames,1)[[1]]))
})
source(file.path(.mti4_here,"../../stage3/engine/mti.R"), local=TRUE)
.mti4_roots <- getNativeSymbolInfo("roots4", PACKAGE=dyn.load(
  file.path(.mti4_here,"../study/roots4.so")))

# seed is a pair of unsigned 31-bit integer words c(low,high).
mti4_infer <- function(y, allowance, content="0.90", level="0.95",
                       method=c("boot","anchor"), B=399L, seed=NULL,
                       variance=NULL, backend="fast") {
  method <- match.arg(method)
  if (method=="boot") {
    stopifnot(is.null(variance), is.numeric(seed), length(seed)==2L,
              all(is.finite(seed)), all(seed==floor(seed)),
              all(seed>=0), all(seed<2^31), is.numeric(B), length(B)==1L,
              is.finite(B), B==floor(B), B>=1, B<2^31)
  } else {
    stopifnot(is.null(seed), missing(B), is.numeric(variance),
              length(variance)==1L, is.finite(variance), variance>0)
  }
  sample <- mti_prepare(y,backend)
  out <- mti_infer(sample,allowance,content,level,backend=backend)
  out$rule <- method
  if (out$status!="adjusted") return(out)
  out$common_fit <- out$fit
  out$common_budget <- out$budget
  n <- out$n
  dat <- .mti_center(sample)
  unit <- gmp::as.bigq(dat$unit)
  keep <- seq.int(out$pilot$first,out$pilot$last)
  x <- dat$x
  d <- as.numeric(out$pilot$closed_shift/unit)
  phi <- -x
  phi[keep] <- phi[keep]+(x[keep]-d)/(length(keep)/n)
  phi <- out$orientation*phi
  scale <- .mti_sd(phi)
  t0 <- out$margin[["t"]]
  t <- t0
  if (method=="boot") {
    roots <- .C(.mti4_roots,as.double(sort(phi)),as.integer(n),as.integer(B),
                 as.integer(seed[1]),as.integer(seed[2]),roots=double(B))$roots
    stopifnot(!anyNA(roots), all(roots > -Inf))
    prob <- as.numeric(out$level)/pnorm(out$margin[["z"]])
    stopifnot(prob>0,prob<1)
    j <- ceiling((B+1)*prob)
    q <- if (j>B) Inf else sort(roots,partial=j)[j]
    out$bootstrap <- list(B=B,seed=seed,rank=j,prob=prob,raw=q,
                          infinite=sum(is.infinite(roots)),floor_active=q<=t0)
    t <- max(q,t0)
  } else {
    # Divide the external SD by the power of two before squaring.
    within <- .mti_sd(x[keep])
    ratio <- sqrt(variance)/dat$unit
    if (!is.finite(ratio^2) || ratio^2==0) stop("External variance outside numerical range")
    v2 <- ratio^2 - (2-1/as.numeric(out$content))*within^2
    out$anchor <- list(variance=variance,unit=dat$unit,
                       normalized_radicand=v2,negative=v2<0)
    scale <- sqrt(max(0,v2))
  }
  out$margin["t"] <- t
  out$applied_scale <- scale*dat$unit
  if (!is.finite(out$applied_scale) || (scale>0 && out$applied_scale==0))
    stop("Applied influence scale outside numerical range")
  if (is.infinite(t)) {
    b <- gmp::as.bigq(0)
  } else {
    step <- t*scale/sqrt(n)
    if (!is.finite(step) || (step==0 && scale>0)) stop("Invalid adjustment")
    b <- out$pilot_budget-gmp::as.bigq(step)*unit
    if (b<0) b <- gmp::as.bigq(0)
  }
  out$fit <- mti_fit(sample,out$k,epsilon=b,backend=backend)
  out$budget <- b
  out$clipped_to_zero <- isTRUE(b==0)
  out$joint <- "development rule, no finite-sample joint guarantee"
  stopifnot(out$fit$closed_count>=out$k, abs(out$fit$tilt)<=b)
  if (method=="boot") stopifnot(b<=out$common_budget,
                                 out$fit$width>=out$common_fit$width)
  out
}
