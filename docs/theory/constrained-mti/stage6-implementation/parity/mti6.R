# Stage 6 development interface, fixed c=.90 and gamma=.95.
.mti6_here <- local({
  paths <- Filter(Negate(is.null), lapply(sys.frames(), function(f) f$ofile))
  if (!length(paths)) stop("Use source() on parity/mti6.R")
  dirname(normalizePath(tail(paths,1)[[1]]))
})
source(file.path(.mti6_here,"../../stage5-implementation/parity/mti5.R"), local=TRUE)
.mti6_actions <- c("common","midC","project","midL","lower",paste0("grid",1:7),
                   "raw","boot","zero","plugin","rate","out")

# a is the frozen screen constant. Do not estimate it on this dataset.
mti6_menu <- function(y,allowance,seed,a) {
  stopifnot(is.numeric(a),length(a)==1L,is.finite(a),a>=0)
  prep <- mti_prepare(y)
  m <- mti5_menu(prep,allowance,seed)
  if (m$status!="adjusted") return(m)
  n <- m$n
  rho <- m$boot$rho
  z0 <- mti_margin()[["t"]]
  # Plackett integration and root-finding are independent of the Python solver.
  tau <- min(z0,mti_margin(rho=rho)[["t"]])
  unit <- .mti_center(prep)$unit
  scale <- m$boot$influence_sd/unit
  stopifnot(is.finite(scale),scale>0,tau>0)
  e <- m$budgets$raw
  budget <- function(t) {
    stopifnot(t>=0,t<=z0)
    step <- t*scale/sqrt(n)
    if (!is.finite(step) || (t>0 && step==0)) stop("Invalid inward step")
    b <- e-gmp::as.bigq(step)*gmp::as.bigq(unit)
    if (b<0) gmp::as.bigq(0) else b
  }
  m$budgets$plugin <- budget(tau)
  m$fits$plugin <- mti_fit(prep,m$k,m$budgets$plugin)
  # Evaluate the width ratio directly, avoiding cancellation near R=1.
  den <- m$fits$plugin$width
  num <- m$fits$raw$width
  stopifnot(den>=num,num>0)
  ratio <- as.numeric(num/den)
  if (!is.finite(ratio) || ratio==0) stop("Invalid width ratio")
  m$budgets$rate <- budget(tau*max(0,1-a/sqrt(n)))
  m$budgets$out <- budget(tau*ratio)
  m$fits$rate <- mti_fit(prep,m$k,m$budgets$rate)
  m$fits$out <- mti_fit(prep,m$k,m$budgets$out)
  stopifnot(identical(names(m$budgets),.mti6_actions),
            identical(names(m$fits),.mti6_actions),
            m$budgets$common<=m$budgets$plugin,
            m$fits$common$width>=den)
  for (j in c("plugin","rate","out")) {
    f <- m$fits[[j]]
    b <- m$budgets[[j]]
    stopifnot(b>=m$budgets$plugin,b<=e,
              f$width>=num,f$width<=den,
              f$closed_count>=m$k,abs(f$tilt)<=b)
  }
  m$a <- a
  m$rho <- rho
  m$tau <- tau
  m$R <- as.numeric((den-num)/den)
  m$v <- m$boot$influence_sd
  m
}

# Read a full, expanded eight-row table, including cells unused in a given test.
mti6_policy <- function(name,file=file.path(.mti6_here,"policies.csv")) {
  stopifnot(is.character(name),length(name)==1,!is.na(name))
  z <- read.csv(file,colClasses="character",check.names=FALSE)
  stopifnot(identical(names(z),c("policy","cell","a","price","leverage",.mti6_actions)))
  z <- z[z$policy==name,,drop=FALSE]
  codes <- sort(do.call(paste0,expand.grid(rep(list(0:1),3))))
  stopifnot(identical(sort(z$cell),codes))
  get_cut <- function(x) {
    v <- unique(as.numeric(x))
    stopifnot(length(v)==1L,is.finite(v),v>=0)
    v
  }
  p <- as.matrix(data.frame(lapply(z[.mti6_actions],as.numeric),check.names=FALSE))
  rownames(p) <- z$cell
  stopifnot(all(is.finite(p)),all(p>=0),all(p<=1),
            max(abs(rowSums(p)-1))<1e-10,all(p[,c("raw","boot","zero")]==0))
  structure(list(name=name,a=get_cut(z$a),price=get_cut(z$price),
                 leverage=get_cut(z$leverage),p=p),class="mti6_policy")
}

# Supply a separate U[0,1) variate for conditional policy sampling.
mti6_choose <- function(menu,policy,u) {
  stopifnot(inherits(policy,"mti6_policy"),is.numeric(u),length(u)==1L,
            is.finite(u),u>=0,u<1)
  if (menu$status!="adjusted") return(menu)
  stopifnot(identical(menu$a,policy$a))
  code <- paste0(as.integer(menu$price>policy$price),as.integer(menu$clip),
                 as.integer(menu$lev>policy$leverage))
  p <- policy$p[code,]
  stopifnot(identical(names(p),.mti6_actions),abs(sum(p)-1)<1e-10,all(p>=0))
  pos <- which(p>0)
  j <- tail(pos,1L)
  mass <- 0
  for (i in pos) {
    mass <- mass+p[i]
    if (mass>u) {
      j <- i
      break
    }
  }
  name <- names(p)[j]
  b <- menu$budgets[[name]]
  f <- menu$fits[[name]]
  stopifnot(b>=menu$budgets$lower,b<=menu$budgets$raw,
            f$closed_count>=menu$k,abs(f$tilt)<=b)
  list(status=menu$status,joint=menu$joint,k=menu$k,policy=policy$name,code=code,
       probabilities=p,action=name,budget=b,fit=f,
       features=c(price=menu$price,clip=menu$clip,leverage=menu$lev),
       rho=menu$rho,tau=menu$tau,R=menu$R,v=menu$v)
}

mti6_select <- function(y,allowance,seed,u,policy) {
  mti6_choose(mti6_menu(y,allowance,seed,policy$a),policy,u)
}
