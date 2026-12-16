source("mti6.R")
args <- commandArgs(TRUE)
policies <- if (length(args)>3) lapply(args[-(1:3)],mti6_policy,file=args[3]) else list()
data <- file(args[1],"rb")
read_n <- function(n) {
  z <- readBin(data,"double",n,size=8,endian="little")
  stopifnot(length(z)==n)
  z
}
scores <- err <- paths <- fits <- count <- 0
compare <- function(a,b) {
  stopifnot(length(a)==length(b))
  delta <- max(abs(a-b))
  if (!is.finite(delta) || delta>1e-9) stop("mismatch ",delta)
  err <<- max(err,delta)
}
verify <- function(f,v) {
  stopifnot(f$first==1+v[1],f$last==1+v[2],f$closed_count==v[2]-v[1]+1)
}
for (i in seq_len(read_n(1))) {
  x <- read_n(2)
  compare(mti_margin(rho=x[1])[["t"]],x[2])
}
for (i in seq_len(as.integer(args[2]))) {
  h <- read_n(14)
  n <- h[1]
  k <- h[2]
  x <- read_n(n)
  prep <- mti_prepare(x)
  m <- mti6_menu(prep,h[3],h[4:5],h[7])
  stopifnot(m$status=="adjusted",m$k==k)
  compare(c(m$price,m$clip,m$lev,m$rho,m$tau,m$R),h[8:13])
  compare(m$v/h[14],1)
  front <- mti_frontier(prep,k)
  if (read_n(1)==1) {
    law <- read_n(5)
    shape <- law[1]
    trunc <- law[2]
    a <- law[3]
    origin <- law[4]
    sdY <- abs(a)*law[5]
    if (shape==0) {
      F0 <- pexp
      M0 <- function(x) pgamma(x,shape=2)
      mu <- 1
    } else {
      F0 <- function(x) pnorm(pmin(log(x)/shape,trunc))/pnorm(trunc)
      M0 <- function(x) exp(shape^2/2)*pnorm(pmin(log(x)/shape,trunc)-shape)/pnorm(trunc)
      mu <- exp(shape^2/2)*pnorm(trunc-shape)/pnorm(trunc)
    }
    # This path includes zero and every change through the original e.
    fs <- Filter(function(f) f$epsilon<=m$budgets$raw,front)
    stopifnot(length(fs)==read_n(1))
    l <- (vapply(fs,function(f) as.numeric(f$lower),0.)-origin)/a
    r <- (vapply(fs,function(f) as.numeric(f$upper),0.)-origin)/a
    low <- pmin(l,r)
    high <- pmax(l,r)
    mass <- F0(high)-F0(low)
    shift <- a*((M0(high)-M0(low))/mass-mu)
    target <- matrix(read_n(7*length(fs)),ncol=7,byrow=TRUE)
    for (j in seq_along(fs)) verify(fs[[j]],target[j,])
    compare(mass,target[,3])
    compare(shift/sdY,target[,4])
    stopifnot(all((mass>=.9)==target[,5]),all((shift< -h[3])==target[,6]),
              all((shift>h[3])==target[,7]))
    scores <- scores+length(fs)
  }
  for (name in .mti6_actions) {
    v <- read_n(3)
    verify(mti_fit(prep,k,v[3]),v)
    verify(m$fits[[name]],v)
    compare(as.numeric(m$budgets[[name]])/h[3],v[3]/h[3])
    fits <- fits+1
  }
  for (r in 1:6) {
    v <- read_n(3)
    lo <- gmp::as.bigq(v[1])
    hi <- gmp::as.bigq(v[2])
    first <- mti_fit(prep,k,lo)
    first$epsilon <- lo
    ex <- Filter(function(f) f$epsilon>lo && f$epsilon<=hi,front)
    path <- c(list(first),ex)
    stopifnot(length(path)==v[3])
    for (f in path) {
      t <- read_n(3)
      witness <- gmp::as.bigq(rawToChar(readBin(data,"raw",t[3])))
      stopifnot(witness==f$epsilon)
      verify(f,t)
      paths <- paths+1
    }
  }
  for (pol in policies) {
    d <- read_n(4+length(.mti6_actions))
    u <- mti6_choose(m,pol,h[6])
    stopifnot(strtoi(u$code,base=2L)==d[1],u$action==.mti6_actions[d[2]+1],
              as.numeric(u$fit$lower)==d[3],as.numeric(u$fit$upper)==d[4])
    compare(u$probabilities,d[-(1:4)])
    if (i==1) {
      w <- mti6_select(prep,h[3],h[4:5],h[6],pol)
      stopifnot(u$action==w$action,u$budget==w$budget)
    }
    count <- count+1
  }
}
stopifnot(length(readBin(data,"raw",1))==0)
close(data)
# Synthetic cutoffs and randomization boundaries.
if (length(policies)) {
  pol <- policies[[1]]
  pol$price <- pol$leverage <- .5
  pol$p[,] <- 0
  pol$p[,"common"] <- .25
  pol$p[,"out"] <- .75
  for (price in c(.5,.55)) for (clip in c(FALSE,TRUE)) for (lev in c(.5,.55)) {
    m$price <- price
    m$clip <- clip
    m$lev <- lev
    code <- paste0(as.integer(price>.5),as.integer(clip),as.integer(lev>.5))
    for (u in c(0,.25,.99)) {
      z <- mti6_choose(m,pol,u)
      stopifnot(z$code==code,z$action==if (u<.25) "common" else "out")
    }
  }
  stopifnot(inherits(try(mti6_choose(m,pol,1),silent=TRUE),"try-error"))
}
stopifnot(mti6_menu(rep(1,500),.1,c(1,2),0)$status=="count only",
          startsWith(mti6_menu(1:8,.1,c(1,2),0)$status,"full line"),
          inherits(try(mti6_menu(1:500,.1,c(1,2),-1),silent=TRUE),"try-error"))
y <- (seq_len(500)/500)^2
small <- mti6_menu(y,.01,c(1,2),0)
large <- mti6_menu(y,.01,c(1,2),40)
same <- mti6_menu(y,1e-10,c(1,2),0)
old <- mti_infer(y,.01,rule="plugin")
stopifnot(small$budgets$rate==small$budgets$plugin,
          large$budgets$rate==large$budgets$raw,
          same$R==0,same$budgets$out==same$budgets$plugin,
          small$fits$plugin$lower==old$fit$lower,small$fits$plugin$upper==old$fit$upper,
          small$budgets$plugin==old$budget)
cat(args[2],"cases,",fits,"fits at shared and independently computed budgets,",
    paths,"rational witnesses,",scores,"population scores,",count,"deployments. Max continuous error",err,"\n")
