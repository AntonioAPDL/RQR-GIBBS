# Independent full path and population threshold comparisons.
source("../../stage3/engine/mti.R")
q <- gmp::as.bigq
data <- file(commandArgs(TRUE)[1],"rb")
take <- function(n) {
  z <- readBin(data, "double", n, size=8, endian="little")
  stopifnot(length(z)==n)
  z
}
token <- function() rawToChar(readBin(data, "raw", take(1)))
case_n <- witness_n <- exact_n <- fit_n <- score_n <- error <- 0
compare <- function(a,b) {
  stopifnot(length(a)==length(b))
  delta <- max(abs(a-b))
  stopifnot(is.finite(delta),delta<1e-9)
  error <<- max(error,delta)
}
sample_path <- function() {
  v <- take(3)
  prep <- mti_prepare(take(v[1]))
  front <- mti_frontier(prep,v[2])
  stopifnot(length(front)==v[3])
  for (f in front) {
    j <- take(2)
    stopifnot(f$first==j[1]+1,f$last==j[2]+1,f$epsilon==q(token()))
  }
  witness_n <<- witness_n+length(front)
  case_n <<- case_n+1
  list(prep=prep,k=v[2],front=front)
}

# For uniform and triangular populations on [0,8] before affine transform,
# use exact rational conditional means, even at subnormal scales.
while (take(1)>0) {
  s <- sample_path()
  a <- q(token())
  b <- q(token())
  for (triangle in c(FALSE,TRUE)) for (c0 in c("1/2","9/10")) {
    threshold <- NULL
    for (f in s$front) {
      u <- (f$lower-b)/a
      v <- (f$upper-b)/a
      l <- min(u,v)
      h <- max(u,v)
      if (triangle) {
        p <- (h-l)*(h+l)/64
        d <- 2*(h*h+h*l+l*l)/(3*(h+l))-q("16/3")
      } else {
        p <- (h-l)/8
        d <- (l+h)/2-4
      }
      if (p>=q(c0)) {
        val <- max(f$epsilon,abs(d*a))
        threshold <- if (is.null(threshold)) val else min(threshold,val)
      }
    }
    expected <- token()
    if (expected=="inf") {
      stopifnot(is.null(threshold))
    } else {
      stopifnot(!is.null(threshold),threshold==q(expected))
    }
    exact_n <- exact_n+1
  }
}

# Compute continuous-population scores with R's distribution functions.
repeat {
  law <- take(1)
  if (law==0) break
  s <- sample_path()
  stopifnot(mti_count(s$prep$n)==s$k)
  v <- take(3)
  scale <- v[1]
  if (law==1) {
    F0 <- pexp
    M0 <- function(x) pgamma(x,shape=2)
    mu <- 1
  } else if (law==5) {
    F0 <- pnorm
    M0 <- function(x) -dnorm(x)
    mu <- 0
  } else {
    shape <- if (law==3) v[3] else 1.25
    trunc <- if (law==3) 3.5 else Inf
    norm <- pnorm(trunc)
    cutoff <- if (law==4) qlnorm(.99,sdlog=shape) else Inf
    inv <- function(x) ifelse(x>cutoff,cutoff+(x-cutoff)/3,x)
    F0 <- function(x) plnorm(inv(x),sdlog=shape)/norm
    M0 <- function(x) {
      m <- function(z) exp(shape^2/2)*pnorm(pmin(log(z)/shape,trunc)-shape)/norm
      out <- m(inv(x))
      if (law==4)
        out <- ifelse(x>cutoff,3*out-2*(m(cutoff)+cutoff*(F0(x)-F0(cutoff))),out)
      out
    }
    mu <- M0(Inf)
  }
  left <- vapply(s$front,function(f) as.numeric(f$lower)/scale,0.)
  right <- vapply(s$front,function(f) as.numeric(f$upper)/scale,0.)
  times <- vapply(s$front,function(f) as.numeric(f$epsilon)/abs(scale),0.)
  lo <- pmin(left,right)
  hi <- pmax(left,right)
  mass <- F0(hi)-F0(lo)
  shift <- sign(scale)*((M0(hi)-M0(lo))/mass-mu)
  expected <- matrix(take(2*length(mass)),ncol=2,byrow=TRUE)
  compare(mass,expected[,1])
  compare(shift,expected[,2]/abs(scale))
  stopifnot(all((mass>=.9)==(expected[,1]>=.9)))
  score_n <- score_n+length(mass)
  if (any(mass>=.9)) {
    compare(min(pmax(times,abs(shift))[mass>=.9]),v[2]/abs(scale))
  } else {
    stopifnot(v[2]==Inf)
  }
  for (probe in 1:4) for (policy in c("zero","local","plugin")) {
    row <- take(4)
    if (policy=="zero") {
      fit <- mti_fit(s$prep,s$k,0)
      stopifnot(row[2]==0)
    } else {
      guess <- mti_infer(s$prep,row[1],rule=policy)
      fit <- guess$fit
      stopifnot(guess$status=="adjusted")
      compare(as.numeric(guess$budget)/abs(scale),row[2]/abs(scale))
    }
    stopifnot(fit$first==row[3]+1,fit$last==row[4]+1)
    stopifnot(all((abs(shift)<=row[1]/abs(scale))==(abs(expected[,2])<=row[1])))
    fit_n <- fit_n+1
  }
}

stopifnot(length(readBin(data,"raw",1))==0)
close(data)
stopifnot(inherits(try(mti_frontier(1:5,6),silent=TRUE),"try-error"),
          inherits(try(mti_fit(1:5,3,-1),silent=TRUE),"try-error"),
          is.na(mti_count(6)),mti_infer(1:6,.1)$fallback,
          mti_fit(1:6,6,0)$closed_count==6,
          mti_infer(rep(1,500),.1,rule="local")$fallback)
cat("R/GMP:",case_n,"paths,",witness_n,"exact knots,",exact_n,"exact B,",
    score_n,"population scores,",fit_n,"fitted hulls. Maximum scaled discrepancy",error,"\n")
