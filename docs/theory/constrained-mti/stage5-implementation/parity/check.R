args <- commandArgs(TRUE)
source("mti5.R")
input <- file(args[1],"rb")
read_n <- function(n) {
  z <- readBin(input,"double",n,size=8,endian="little")
  stopifnot(length(z)==n)
  z
}
worst <- checked <- cases <- path_checks <- 0
compare <- function(x,y) {
  err <- max(abs(x-y))
  if (!is.finite(err) || err>1e-9) stop("continuous difference ",err)
  worst <<- max(worst,err)
}
verify_hull <- function(a,i,j) stopifnot(a$first==i+1,a$last==j+1,a$closed_count==j-i+1)
for (case in seq_len(as.integer(args[2]))) {
  header <- read_n(13)
  n <- header[1]; k <- header[2]; e <- header[3]; sdY <- header[4]
  x <- read_n(n)
  p <- mti_prepare(x)
  a <- mti5_menu(p,e,header[5:6])
  stopifnot(a$status=="adjusted",a$k==k)
  compare(c(a$price,a$clip,a$lev),header[7:9])
  shape <- header[10]; trunc <- header[11]; mu <- header[12]; direction <- header[13]
  if (shape==0) {
    F0 <- pexp
    M0 <- function(y) 1-(1+y)*exp(-y)
  } else {
    F0 <- function(y) pnorm(log(y)/shape)/pnorm(trunc)
    M0 <- function(y) exp(shape^2/2)*pnorm(log(y)/shape-shape)/pnorm(trunc)
  }
  cdf <- if (direction>0) F0 else function(y) 1-F0(-y)
  first <- if (direction>0) M0 else function(y) M0(-y)-mu
  for (name in names(a$fits)) {
    row <- read_n(8)
    b <- row[3]
    verify_hull(mti_fit(p,k,b),row[1],row[2])
    verify_hull(a$fits[[name]],row[1],row[2])
    compare(as.numeric(a$budgets[[name]])/sdY,b/sdY)
    result <- mti_evaluate(a$fits[[name]],cdf,first,direction*mu,".90",e)
    compare(c(result$p,result$shift/sdY),c(row[4],row[5]/sdY))
    stopifnot(result$mass==row[6],(result$shift< -e)==row[7],(result$shift>e)==row[8])
    checked <- checked+1
  }
  for (interval in 1:2) {
    bounds <- read_n(3)
    lo <- gmp::as.bigq(bounds[1]); hi <- gmp::as.bigq(bounds[2])
    front <- mti_frontier(p,k)
    ex <- Filter(function(f) f$epsilon>lo && f$epsilon<=hi,front)
    path <- c(list(mti_fit(p,k,lo)),ex)
    stopifnot(length(path)==bounds[3])
    for (f in path) {
      v <- read_n(2)
      verify_hull(f,v[1],v[2])
      path_checks <- path_checks+1
    }
  }
  cases <- cases+1
}
stopifnot(length(readBin(input,"raw",1))==0)
close(input)
cat(cases,"samples,",checked,"menu decisions at shared and computed budgets,",
    path_checks,"path witnesses. Max absolute error",worst,"\n")
