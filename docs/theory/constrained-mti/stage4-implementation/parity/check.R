# Binary input, all cases in screen stream 411. Run with check.py.
args <- commandArgs(TRUE)
source("parity/mti4.R")
input <- file(args[1],"rb")
read_n <- function(n) readBin(input,"double",n,size=8,endian="little")
worst <- checked <- frozen <- clipped <- cases <- 0
compare <- function(x,y) {
  err <- max(abs(x-y))
  if (!is.finite(err) || err>1e-9) stop("continuous difference ",err)
  worst <<- max(worst,err)
}
verify_hull <- function(f,row) {
  stopifnot(as.numeric(f$lower)==row[1], as.numeric(f$upper)==row[2],
            f$closed_count==row[3])
}
method_names <- c("raw","zero","common","ordinary","plugin","boot","anchor","empirical",
    "oracle","range","scan","upper","low","high","drift","ref_half","ref_same",
    "ref_four","pool_half","pool_same","pool_four")
V <- function(x) mean((x-mean(x))^2)
repeat {
  header <- read_n(17L)
  if (length(header)==0L) break
  stopifnot(length(header)==17L)
  cases <- cases + 1
  n <- header[2]; s <- header[4]; k <- header[5]; e <- header[6]
  h <- header[7]; upper <- header[8]; mu <- header[9]; sdY <- header[10]
  seed <- header[11:12]
  x <- read_n(n)
  y <- read_n(4*n)
  stopifnot(length(y)==4*n)
  stopifnot(length(x)==n,mti_count(n,".90")==k)
  p <- mti_prepare(x)
  if (h==0) {
    F0 <- pexp
    M0 <- function(y) 1-(1+y)*exp(-y)
  } else {
    F0 <- function(y) pnorm(log(y)/h)/pnorm(upper)
    M0 <- function(y) exp(h^2/2)*pnorm(log(y)/h-h)/pnorm(upper)
  }
  cdf <- if (s>0) F0 else function(y) 1-F0(-y)
  first <- if (s>0) M0 else function(y) M0(-y)-mu
  cap <- if (h==0) qexp(.99) else exp(h*qnorm(.99*pnorm(upper)))
  variance <- c(low=(.9*sdY)^2,high=(1.1*sdY)^2,
                drift=V(pmin(s*y[seq_len(n)],cap)),
                ref_half=V(y[seq_len(n/2)]),ref_same=V(y[seq_len(n)]),ref_four=V(y))
  methods <- if (header[16]) c(method_names,"largeB") else method_names
  for (method in methods) {
    ispool <- startsWith(method,"pool_")
    if (ispool) {
      m <- switch(method,pool_half=n/2,pool_same=n,pool_four=4*n)
      xx <- c(x,y[seq_len(m)])
      prep <- mti_prepare(xx)
      count <- mti_count(length(xx),".90")
    } else {
      xx <- x
      prep <- p
      count <- if (method=="range") n else k
    }
    expected <- read_n(13L)
    stopifnot(length(expected)==13L)
    # Try Python's exact binary budget before calculating an R-specific one.
    fixed <- if (method=="ordinary") mti_ordinary(p,k,expected[10]) else
      mti_fit(prep,count,epsilon=expected[10])
    verify_hull(fixed,expected)
    if (is.finite(expected[10])) stopifnot((abs(fixed$closed_shift)<=gmp::as.bigq(expected[10]))==expected[13])
    frozen <- frozen+1
    if (method=="raw") {
      raw <- f <- mti_infer(p,e,rule="content")$fit
      member <- x>=expected[1] & x<=expected[2]
      within <- mean((x[member]-mean(x[member]))^2)
      emp <- mean((x-mean(x))^2)
      score <- member*(x-mean(x[member]))/mean(member) - (x-mean(x))
      ident <- emp - (2-1/mean(member))*within
      compare(ident/sdY^2,mean((score-mean(score))^2)/sdY^2)
      compare(ident/sdY^2,(expected[12]/sdY)^2)
    } else if (method=="zero") {
      f <- mti_fit(p,k,tilt=0)
    } else if (method %in% c("scan","range")) {
      f <- mti_fit(p,count,epsilon=Inf)
    } else if (method %in% c("oracle","upper")) {
      scale <- if (method=="oracle") header[17] else sdY
      b <- max(0,e-scale*mti_margin()["t"]/sqrt(n))
      compare(b/sdY,expected[10]/sdY)
      f <- mti_fit(p,k,epsilon=b)
      clipped <- clipped+as.integer(b==0)
    } else {
      res <- if (ispool) mti_infer(prep,e) else if (method %in% names(variance)) {
        mti4_infer(p,e,method="anchor",variance=variance[[method]])
      } else switch(method,
        common = mti_infer(p,e),
        ordinary = mti_infer(p,e,ordinary=TRUE),
        plugin = mti_infer(p,e,rule="plugin"),
        boot = mti4_infer(p,e,seed=seed),
        largeB = mti4_infer(p,e,B=1999L,seed=seed),
        anchor = mti4_infer(p,e,method="anchor",variance=sdY^2),
        empirical = mti4_infer(p,e,method="anchor",variance=emp))
      f <- res$fit
      stopifnot(res$status=="adjusted",res$k==count,
                res$clipped_to_zero==(expected[10]==0))
      if (method!="ordinary" && !ispool)
        stopifnot(res$pilot$lower==raw$lower,res$pilot$upper==raw$upper)
      applied <- if (is.null(res$applied_scale)) res$influence_sd else res$applied_scale
      compare(c(as.numeric(res$budget)/sdY,res$margin["t"],applied/sdY),
              c(expected[10]/sdY,expected[11],expected[12]/sdY))
      if (method=="boot") {
        compare(res$bootstrap$raw,header[13])
        stopifnot(res$bootstrap$floor_active==header[14])
      }
      if (method=="largeB" || (method=="boot" && !header[16]))
        stopifnot(res$bootstrap$infinite==header[15])
      clipped <- clipped+as.integer(res$clipped_to_zero)
    }
    verify_hull(f,expected)
    stopifnot(sum(xx>=expected[1]&xx<=expected[2])==f$closed_count)
    truth <- mti_evaluate(f,cdf,first,s*mu,".90",e)
    stopifnot(truth$mass==expected[7],(truth$shift< -e)==expected[8],
              (truth$shift>e)==expected[9])
    compare(c(as.numeric(f$closed_shift)/sdY,truth$p,truth$shift/sdY),
            c(expected[4]/sdY,expected[5],expected[6]/sdY))
    checked <- checked+1
  }
}
close(input)
stopifnot(checked==as.integer(args[2]),checked==frozen,cases==512)
cat("Cases",cases,"computed fits",checked,"frozen fits",frozen,
    "adjusted clips",clipped,"maximum error",worst,"\n")
