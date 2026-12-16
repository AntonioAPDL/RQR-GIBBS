# Run in this directory after python fixtures.py <temporary directory>.
source("mti.R")
path <- commandArgs(TRUE)[1]
read_fixture <- function(name) read.csv(file.path(path,paste0(name,".csv")),
                                        header=FALSE, colClasses="character")
Q <- gmp::as.bigq
fail <- function(expr) inherits(try(force(expr), silent=TRUE), "try-error")
stopifnot(fail(mti_fit(1:3, 2, "1/0")), fail(mti_fit(1:3, 1)),
          fail(mti_fit(1:3, 2, tilt=100)), fail(mti_fit(c(1,NA,2), 2)),
          fail(mti_fit(1:3, 2, -1)), fail(mti_count(100, ".49")),
          fail(mti_fit(1:3,2,1,tilt=0)), fail(mti_fit(1:2, 3)))
stopifnot(.mti_q("0.09")==Q("9/100"), .mti_q(.1)!=Q("1/10"),
          mti_fit(c(0,1,2,5,8,12),3,2)$width == 4,
          mti_fit(c(0,1,2,10),2,0)$closed_shift == Q("13/12"),
          mti_fit(c(0,0,1,4,5),2,"1.5")$width == 1,
          mti_ordinary(c(0,0,1,4,5),2,"1.5")$width == 3,
          mti_fit(rep(1,5),2)$singleton, mti_fit(c(1,1,1,2),2,Inf)$closed_count==3,
          mti_ordinary(c(0,1,2,10),2,0)$width == 10,
          is.null(mti_ordinary(c(0,1,2,10),2,0,FALSE)),
          mti_count(5000) == 4555, mti_count(1000,".99") == 1000-2,
          is.na(mti_count(4)),mti_infer(1:10,.1)$status == "full line, no qualifying count",
          mti_infer(rep(1,200),1)$status == "count only")
a <- c(0,1,2,5,8,12)
for (x in list(a*2^-60, a*2^30, a+2^51)) {
  stopifnot(mti_fit(x,3,2*(x[2]-x[1]))$width==4*(x[2]-x[1]))
}
huge <- c("100000000000000000003","100000000000000000002","100000000000000000000")
stopifnot(mti_fit(huge,2,Inf)$width==1)
counts <- read_fixture("counts")
for (j in seq_len(nrow(counts))) {
  r <- unlist(counts[j,],use.names=FALSE)
  stopifnot(identical(mti_count(as.numeric(r[1]),r[2],r[3]),as.integer(r[4])))
}
cat(nrow(counts),"count checks passed\n")
tab <- read.csv("../stage1/scan_limit.csv")
for (j in seq_len(nrow(tab))) {
  val <- mti_margin(tab$c[j],rho=tab$rho[j])
  stopifnot(max(abs(val - c(tab$z[j],tab$t[j]))) < 1e-9)
}
pairs <- read_fixture("pairs")
for (j in seq_len(nrow(pairs))) {
  r <- unlist(pairs[j,],use.names=FALSE)
  x <- as.numeric(strsplit(r[1]," ")[[1]])
  f <- mti_infer(x,.42,rule=r[2])
  stats <- c(f$k,as.numeric(f$fit$lower),as.numeric(f$fit$upper),f$rho,f$influence_sd,f$margin["t"])
  stopifnot(max(abs(stats - as.numeric(r[3:8]))) < 1e-8)
}
cat(nrow(pairs),"paired inference checks and",nrow(tab),"Gaussian roots passed\n")
data <- read_fixture("exact")
for (j in seq_len(nrow(data))) {
  r <- unlist(data[j,],use.names=FALSE)
  x <- strsplit(r[1]," ")[[1]]
  m <- r[2]
  e <- if (r[3]=="Inf") Inf else r[3]
  f <- mti_fit(x,m,e)
  got <- vapply(f[c("lower","upper","tilt","start")],as.character,"")
  stopifnot(all(got==r[4:7]))
  if (j%%5==1) {
    ff <- mti_fit(x,m,tilt=f$tilt)
    stopifnot(f$start == ff$start)
  }
}
cat(nrow(data),"exact fits passed\n")
set.seed(33719)
for (it in 1:100) {
  n <- sample(5:24,1)
  x <- sample(1:50,n,replace=it%%2==0)
  k <- sample(2:n,1)
  p <- mti_frontier(x,k)
  for (point in p) {
    f <- mti_fit(x,k,point$epsilon)
    stopifnot(point$start == f$start, point$tilt == f$tilt)
  }
  e <- sample(0:6,1)
  z <- mti_ordinary(x,k,e)
  a <- mti_fit(x,k,e)
  stopifnot(z$width >= a$width)
  if (!anyDuplicated(x) && !is.null(mti_ordinary(x,k,e,FALSE)))
    stopifnot(z$width == a$width,z$lower==a$lower)
}
set.seed(8625)
x <- rexp(500)
for (unit in c("absolute","sd","clipped_sd")) {
  a <- mti_infer(x,.1,units=unit,rule="plugin")
  b <- mti_infer(12-2*x,if(unit=="absolute") .2 else .1,units=unit,rule="plugin")
  stopifnot(a$fit$closed_count>=a$k,abs(a$rho-b$rho)<1e-12,
            abs(as.numeric(a$fit$width)*2-as.numeric(b$fit$width))<1e-12)
  v <- mti_evaluate(a$fit,pexp,function(z) 1-(z+1)*exp(-z),1,.9,.1)
  stopifnot(is.logical(v$joint),is.finite(v$shift))
}
cat("Frontier, ordinary-block, translation, reflection and failure checks passed\n")
# Independent ordinary search with integer comparisons, including ties.
for (it in 1:500) {
  n <- sample(4:15,1)
  x <- sort(sample(0:20,n,replace=TRUE))
  k <- sample(2:n,1)
  e <- sample(0:4,1)
  candidates <- expand.grid(lo=unique(x),hi=unique(x))
  for (ge in c(FALSE,TRUE)) {
    possible <- vapply(seq_len(nrow(candidates)),function(j) {
      inside <- x[x >= candidates$lo[j] & x <= candidates$hi[j]]
      m <- length(inside)
      (m == k || (ge && m > k)) && abs(n*sum(inside)-m*sum(x)) <= n*m*e
    },TRUE)
    res <- mti_ordinary(x,k,e,ge)
    stopifnot(is.null(res) == !any(possible))
    if (any(possible)) {
      span <- candidates$hi-candidates$lo
      span[!possible] <- Inf
      stopifnot(res$width==min(span),res$lower==min(candidates$lo[span==min(span)]))
    }
  }
}
for (e in c(.001,.04,.06,.08,.15,1)) {
  a <- mti_infer(seq_len(500)^1.4/500^1.4,e,rule="local")
  r <- sqrt(500)*e/a$influence_sd
  if (a$below_local_threshold) {
    stopifnot(a$budget==0)
  } else {
    t <- a$margin["t"]
    stopifnot(abs((pnorm(t)+pnorm(2*r-t)-1)*pnorm(a$margin["z"])-.95)<1e-10)
  }
}
cat("1000 exhaustive ordinary comparisons and local calibration passed\n")
set.seed(8625)
x <- rexp(500)
for (u in c("absolute","sd","clipped_sd")) {
  for (rule in c("common","content","plugin")) {
    f <- mti_infer(x,.1,units=u,rule=rule,ordinary=TRUE)
    a <- mti_infer(x,.1,units=u,rule=rule)
    stopifnot(abs(f$fit$closed_shift)<=f$budget,f$fit$closed_count>=f$k,
              f$fit$lower==a$fit$lower, f$fit$upper==a$fit$upper)
  }
}
f <- mti_infer(x,.000000001,ordinary=TRUE)
stopifnot(f$fit$closed_count==length(x), f$fit$closed_shift==0)
cat("Ordinary inference checks passed\n")
