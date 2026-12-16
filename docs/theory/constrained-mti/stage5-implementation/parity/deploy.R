source("mti5.R")
args <- commandArgs(TRUE)
fixed <- mti5_policy("fixed",args[2])
adaptive <- mti5_policy("adaptive",args[2])
dense_fixed <- mti5_policy("dense_fixed",args[2])
dense_adaptive <- mti5_policy("dense_adaptive",args[2])
input <- file(args[1],"rb")
read_n <- function(n) {
  y <- readBin(input,"double",n,size=8,endian="little")
  stopifnot(length(y)==n)
  y
}
for (i in seq_len(as.integer(args[3]))) {
  h <- read_n(5)
  x <- read_n(h[1])
  m <- mti5_menu(x,h[2],h[3:4])
  for (p in list(fixed,adaptive,dense_fixed,dense_adaptive)) {
    t <- read_n(16)
    v <- mti5_choose(m,p,h[5])
    stopifnot(v$status=="adjusted",strtoi(v$code,base=2L)==t[1],
              v$action==colnames(p$p)[1+t[2]],
              as.numeric(v$fit$lower)==t[3],as.numeric(v$fit$upper)==t[4],
              max(abs(v$probabilities-t[5:16]))<1e-14)
    if (i==1) {
      w <- mti5_select(x,h[2],h[3:4],h[5],p)
      stopifnot(w$action==v$action,w$fit$lower==v$fit$lower,w$fit$upper==v$fit$upper)
    }
  }
}
stopifnot(length(readBin(input,"raw",1))==0)
close(input)

# Force synthetic policy cells and exact thresholds. Prices and cutoffs are
# intentionally equal to check that equality goes to the lower branch.
a <- adaptive
a$price <- a$leverage <- .5
a$p[,] <- 0
a$p[,"common"] <- .25
a$p[,"lower"] <- .75
for (price in c(.5,.6)) for (clip in c(FALSE,TRUE)) for (lev in c(.5,.6)) {
  m$price <- price
  m$clip <- clip
  m$lev <- lev
  code <- paste0(as.integer(price==.6),as.integer(clip),as.integer(lev==.6))
  for (u in c(0,.25,.99)) {
    z <- mti5_choose(m,a,u)
    stopifnot(z$code==code,z$action==if (u<.25) "common" else "lower")
  }
}
stopifnot(inherits(try(mti5_choose(m,a,1),silent=TRUE),"try-error"),
          inherits(try(mti5_choose(m,a,-.2),silent=TRUE),"try-error"))
stopifnot(mti5_select(rep(1,500),.1,c(1,2),.8,a)$status=="count only",
          startsWith(mti5_select(1:8,.1,c(1,2),.8,a)$status,"full line"))
cat(as.integer(args[3])*4,"R/Python policy selections, 24 synthetic boundary tests",
    "and fallback checks passed\n")
