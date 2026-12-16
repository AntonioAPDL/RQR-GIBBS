# Research interface. Source after building the Stage 3 and Stage 4 kernels.
.mti5_here <- local({
  frames <- Filter(Negate(is.null), lapply(sys.frames(), function(f) f$ofile))
  if (!length(frames)) stop("Use source() on parity/mti5.R")
  dirname(normalizePath(tail(frames,1)[[1]]))
})
source(file.path(.mti5_here,"../../stage4-implementation/parity/mti4.R"), local=TRUE)

mti5_menu <- function(y,allowance,seed,content="0.90",level="0.95") {
  p <- mti_prepare(y)
  stopifnot(.mti_scalar(allowance)>0)
  a <- mti4_infer(p,allowance,content,level,seed=seed)
  if (a$status!="adjusted") return(list(status=a$status,reason=a$reason,
                                       fit=a$fit,k=a$k,joint="none"))
  n <- p$n
  dat <- .mti_center(p)
  unit <- gmp::as.bigq(dat$unit)
  k <- a$k
  keep <- seq.int(a$pilot$first,a$pilot$last)
  x <- dat$x
  d <- as.numeric(a$pilot$closed_shift/unit)
  phi <- -x
  phi[keep] <- phi[keep]+(x[keep]-d)*(n/length(keep))
  z <- phi-mean(phi)
  lev <- max(abs(z))/sqrt(sum(z*z))
  t0 <- mti_margin(content,level)[["t"]]
  L <- a$pilot_budget-gmp::as.bigq(t0*.mti_sd(phi)/n^.25)*unit
  if (L<0) L <- gmp::as.bigq(0)
  C <- a$common_budget
  P <- if (a$budget<L) L else a$budget
  stopifnot(L<=P,P<=C)
  budgets <- list(common=C,midC=(C+P)/2,project=P,midL=(P+L)/2,lower=L)
  for (i in 1:7) budgets[[paste0("grid",i)]] <- L+(C-L)*i/8
  budgets <- c(budgets,list(raw=a$pilot_budget,boot=a$budget,zero=gmp::as.bigq(0)))
  fits <- lapply(budgets,function(b) mti_fit(p,k,b))
  stopifnot(fits$common$lower==a$common_fit$lower,fits$common$upper==a$common_fit$upper)
  price <- as.numeric((fits$lower$width-fits$common$width)/fits$common$width)
  stopifnot(is.finite(price),price>=0,is.finite(lev),lev>0)
  list(status="adjusted",joint="development policy, no finite-sample joint guarantee",
       n=n,k=k,budgets=budgets,fits=fits,price=price,clip=a$clipped_to_zero,
       lev=lev,boot=a)
}

# The exported table carries deployment probabilities for the bounded menu.
mti5_policy <- function(name=c("adaptive","fixed","dense_fixed","dense_adaptive"),file=file.path(.mti5_here,"policies.csv")) {
  name <- match.arg(name)
  actions <- c("common","midC","project","midL","lower",paste0("grid",1:7))
  z <- read.csv(file,colClasses="character",check.names=FALSE)
  stopifnot(identical(names(z),c("policy","cell","price","leverage",actions)))
  z <- z[z$policy==name,]
  codes <- sort(do.call(paste0,expand.grid(rep(list(0:1),3))))
  stopifnot(identical(sort(z$cell),codes))
  price <- unique(as.numeric(z$price))
  leverage <- unique(as.numeric(z$leverage))
  p <- as.matrix(data.frame(lapply(z[actions],as.numeric),check.names=FALSE))
  rownames(p) <- z$cell
  stopifnot(length(price)==1L,length(leverage)==1L,!is.na(price),!is.na(leverage),
            all(is.finite(p)),all(p>=0),all(p<=1),max(abs(rowSums(p)-1))<1e-10)
  structure(list(name=name,price=price,leverage=leverage,p=p),class="mti5_policy")
}

# The caller supplies a separate independent U[0,1) draw for policy sampling.
mti5_choose <- function(menu,policy,u) {
  stopifnot(inherits(policy,"mti5_policy"),is.numeric(u),length(u)==1L,
            is.finite(u),u>=0,u<1)
  if (menu$status!="adjusted") return(menu)
  code <- paste0(as.integer(menu$price>policy$price),as.integer(menu$clip),
                 as.integer(menu$lev>policy$leverage))
  p <- policy$p[code,]
  stopifnot(all(names(p)%in%names(menu$fits)),abs(sum(p)-1)<1e-10,all(p>=0))
  positive <- which(p>0)
  j <- tail(positive,1L)
  total <- 0
  for (i in positive) {
    total <- total+p[i]
    if (total>u) {
      j <- i
      break
    }
  }
  name <- names(p)[j]
  ans <- list(status=menu$status,joint=menu$joint,k=menu$k,policy=policy$name,
              code=code,probabilities=p,action=name,budget=menu$budgets[[name]],
              fit=menu$fits[[name]],features=c(price=menu$price,clip=menu$clip,
                                               leverage=menu$lev))
  stopifnot(ans$budget>=menu$budgets$lower,ans$budget<=menu$budgets$common,
            ans$fit$closed_count>=menu$k,abs(ans$fit$tilt)<=ans$budget)
  ans
}

mti5_select <- function(y,allowance,seed,u,policy=mti5_policy()) {
  mti5_choose(mti5_menu(y,allowance,seed),policy,u)
}
