# Run via python R/check.py. The first two groups can be run alone with Rscript check.R.
source("mti9.R")
q <- gmp::as.bigq
fmt <- function(a) as.numeric(c(a$C$lower,a$C$upper,a$dm,a$dp,a$T$lower,a$T$upper,
                                a$T1$lower,a$T1$upper))
worst <- 0
compare <- function(x,y,eps=1e-11) {
  stopifnot(length(x)==length(y))
  err <- max(abs(x-y))
  stopifnot(is.finite(err),err<=eps)
  worst <<- max(worst,err)
}
# Rational chart optimizers at fixed binary-exact inputs.
f <- read.delim("../validation/fixtures.tsv",check.names=FALSE)
stopifnot(nrow(f)>900)
multi <- affine <- 0
for (i in seq_len(nrow(f))) {
  row <- f[i,]
  x <- as.integer(strsplit(row$x,",")[[1]])
  k <- row$k
  z <- mti9_fit(x,k,row$b,row$e)
  stopifnot(identical(mti9_direct(x,k,row$b,row$e)$T,z$T))
  compare(fmt(z),unlist(row[5:12]))
  if (length(z$C$all_lower)>1) multi <- multi+1L
  for (pair in list(list("E",z$b),list("T",min(z$e,z$R)),list("T1",min(z$e,z$R1)))) {
    v <- .mti9$mti_fit(x,k,pair[[2]])
    w <- z[[pair[[1]]]]
    stopifnot(w$lower==v$lower,w$upper==v$upper)
  }
  if (i%%7!=1) next
  for (r in c(-3,5/4,2^-250,2^250)) {
    # Translate and scale rationally so tiny data never round to a tie.
    aa <- q(r)
    shift <- q("10000000000000000001/7")
    p <- mti9_fit(aa*q(x)+shift,k,abs(aa)*q(row$b),abs(aa)*q(row$e))
    stopifnot(p$R==z$R*abs(aa),p$dm==min(aa*z$dm,aa*z$dp),
              p$dp==max(aa*z$dm,aa*z$dp))
    targets <- c("E","T","C")
    if (r>0 || length(z$E$all_lower)==1L) {
      targets <- c(targets,"T1")
      stopifnot(p$R1==abs(aa)*z$R1)
    }
    for (key in targets) {
      v <- z[[key]]
      w <- p[[key]]
      lower <- shift+aa*(if (r<0) v$all_upper else v$all_lower)
      stopifnot(w$width==abs(aa)*v$width,
                setequal(as.character(lower),as.character(w$all_lower)),
                min(lower)==w$lower)
    }
    affine <- affine+1L
  }
}
cat(nrow(f),"independent fixture comparisons,",multi,"tied C cases,",
    affine,"exact affine transformations. Maximum float discrepancy",worst,"\n")

# Kink, near-kink and fallback tests.
z <- mti9_fit(c(0,1,4,7),2,0,.5)
stopifnot(z$dm==q("-1/2"),z$dp==z$dm,z$E$upper==7,z$C$upper==q("33/5"),
          z$T$upper==4,z$T$lower==1,z$C$lower==1,z$R1==q("5/8"))
z <- mti9_fit(c(0,1,4,5),3,"5/6",1)
stopifnot(length(z$T$all_lower)==2,z$T$lower==0,z$T$upper==4)
# A tie in the E pilot can change even the width of T1 after reflection.
x <- c(0,1,2,5,6)
z <- mti9_fit(x,3,"23/15",3)
w <- mti9_fit(-x,3,"23/15",3)
stopifnot(z$R==w$R,z$T$width==w$T$width,z$R1==q("157/90"),
          w$R1==q("389/180"),z$T1$width==4,w$T1$width==2)
z <- mti9_fit(c(0,0,1,2),3,0,.1)
stopifnot(z$dm==q("-5/48"),z$clipped,z$T$closed_count==4)
z <- mti9_fit(c("0","1.00000000000000000001","1","2"),2,"1/100","1")
stopifnot(z$E$width==q("1/100000000000000000000"))
stopifnot(mti9_infer(1:10,0)$status=="no qualifying count",
          mti9_infer(1:50,1)$status=="range forced",
          mti9_infer(rep(1:50,10),1)$status=="ties")
invalid <- function(expr) inherits(try(expr,silent=TRUE),"try-error")
stopifnot(invalid(mti9_fit(1:4,1,0,0)),invalid(mti9_fit(1:4,4,0,0)),
          invalid(mti9_fit(1:4,3,.1,0)),invalid(mti9_fit(c(2,2,3),2,0,1)),
          invalid(mti9_fit(c(2,3,Inf),2,0,1)),invalid(mti9_infer(1:4,-1)))
cat("Knot, tie, fallback and input checks passed.\n")

# Stage 7 allowance computations, Stage 9 compiled endpoints.
if (length(commandArgs(TRUE))) {
  con <- file(commandArgs(TRUE)[1],"rb")
  take <- function(n) {
    v <- readBin(con,"double",n,size=8,endian="little")
    stopifnot(length(v)==n)
    v
  }
  worst <- 0
  counter <- shared <- 0
  for (i in seq_len(take(1))) {
    v <- take(3)
    x <- take(v[1])
    z <- mti9_infer(x,v[3])
    stopifnot(z$status=="ok",z$k==v[2])
    for (rule in c("zero","plugin","two")) {
      target <- take(13)
      w <- z$rules[[rule]]
      compare(c(as.numeric(w$b),fmt(w),as.numeric(c(w$E$lower,w$E$upper,w$R,w$R1))),
              target,eps=1e-9)
      t <- mti9_fit(x,z$k,target[1],v[3])
      compare(fmt(t),target[2:9])
      for (key in c("E","T","T1")) {
        stopifnot(t[[key]]$lower==w[[key]]$lower,t[[key]]$upper==w[[key]]$upper)
      }
      shared <- shared+1L
      counter <- counter+1L
    }
  }
  close(con)
  cat(counter,"computed-policy checks,",shared,
      "shared-input checks. Maximum float discrepancy",worst,"\n")
}
