source("../../stage3/engine/mti.R")
tab <- read.delim(commandArgs(TRUE)[1],header=FALSE,colClasses="character")
for (X in unique(tab$V1)) {
  dat <- mti_prepare(as.numeric(strsplit(X,",",fixed=TRUE)[[1]]))
  for (i in which(tab$V1==X)) {
    a <- .mti_select(dat,gmp::as.bigq(tab$V2[i]),0L,gmp::as.bigq(tab$V3[i]))
    stopifnot(a$lower==as.integer(tab$V4[i]),a$upper==as.integer(tab$V5[i]),
              a$closed_count==as.integer(tab$V6[i]),abs(a$tilt)<=gmp::as.bigq(tab$V3[i]))
  }
}
