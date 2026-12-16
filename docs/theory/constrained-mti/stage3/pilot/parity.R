# Input and expected results are lossless little-endian binary64.
args <- commandArgs(TRUE)
source(args[1])
stream <- file(args[2],"rb")
read_values <- function(n) readBin(stream,"double",n,size=8,endian="little")
checked <- clipped <- 0
max_error <- 0
compare <- function(observed, expected, tol=1e-9) {
  err <- max(abs(observed-expected))
  max_error <<- max(max_error,err)
  if (!is.finite(err) || err > tol) stop("disagreement at ",checked+1, " max absolute error ",err)
}
repeat {
  header <- read_values(8)
  if (!length(header)) break
  n <- header[1]; k <- header[2]; e <- header[3]
  h <- header[4]; Tupper <- header[5]; mu <- header[6]; sdY <- header[7]; oracle <- header[8]
  x <- read_values(n)
  stopifnot(length(x)==n,mti_count(n,".90")==k)
  if (h==0) {
    cdf <- pexp
    M <- function(y) 1-(1+y)*exp(-y)
  } else {
    cdf <- function(y) pnorm(log(y)/h)/pnorm(Tupper)
    M <- function(y) exp(h^2/2)*pnorm(log(y)/h-h)/pnorm(Tupper)
  }
  for (method in c("scan","A","B","common_A","common_B","plugin_A","oracle_A")) {
    expected <- read_values(12)
    stopifnot(length(expected)==12)
    if (method=="scan") {
      f <- mti_fit(x,k,Inf)
    } else if (method=="oracle_A") {
      b <- max(0,e-oracle*mti_margin()["t"]/sqrt(n))
      f <- mti_fit(x,k,b)
      compare(b/sdY,expected[12]/sdY)
    } else {
      rule <- if (method=="plugin_A") "plugin" else if (method %in% c("A","B")) "content" else "common"
      obj <- mti_infer(x,e,ordinary=endsWith(method,"B"),rule=rule)
      f <- obj$fit
      stopifnot(obj$k==k)
      if (rule=="content") {
        pilotslot <- if (method=="A") "pilotA" else "pilotB"
        assign(pilotslot,c(as.numeric(f$lower),as.numeric(f$upper)))
      } else {
        stopifnot(obj$status=="adjusted", obj$clipped_to_zero==as.logical(expected[9]))
        clipped <- clipped+as.integer(obj$clipped_to_zero)
        p <- c(as.numeric(obj$pilot$lower),as.numeric(obj$pilot$upper))
        stopifnot(all(p==(if (endsWith(method,"B")) pilotB else pilotA)))
        compare(c(obj$influence_sd/sdY,obj$margin["t"],as.numeric(obj$budget)/sdY),c(expected[10:11],expected[12]/sdY))
      }
    }
    # Freeze the Python budget before checking R's own floating-point refit.
    if (method %in% c("common_A","plugin_A","common_B","oracle_A")) {
      frozen <- if (method=="common_B") mti_ordinary(x,k,expected[12]) else
        mti_fit(x,k,expected[12])
      stopifnot(as.numeric(frozen$lower)==expected[1],as.numeric(frozen$upper)==expected[2])
    }
    l <- as.numeric(f$lower); u <- as.numeric(f$upper)
    actual <- sum(x>=l & x<=u)
    stopifnot(l==expected[1],u==expected[2],f$closed_count==actual,actual==expected[3])
    truth <- mti_evaluate(f,cdf,M,mu,.90,e)
    stopifnot(truth$joint==as.logical(expected[8]))
    compare(c(as.numeric(f$closed_shift)/sdY,as.numeric(f$tilt)/sdY,truth$p,truth$shift/sdY),expected[4:7])
    checked <- checked+1
  }
}
close(stream)
stopifnot(checked==as.integer(args[3]))
cat(checked,"matched R fits passed,",clipped,"clipped refits, maximum continuous error",max_error,"\n")
