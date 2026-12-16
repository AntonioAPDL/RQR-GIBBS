# Run bash engine/build.sh once from stage3. Source this file from R.
# The Stage 2 definitions live in a private environment, unchanged.
.mti_dir <- local({
  src <- Filter(Negate(is.null), lapply(sys.frames(), function(f) f$ofile))
  if (length(src)) dirname(normalizePath(tail(src,1)[[1]])) else normalizePath("engine")
})
.mti_ref <- new.env(parent=baseenv())
# Stage 2 uses unqualified stats functions.
parent.env(.mti_ref) <- asNamespace("stats")
sys.source(file.path(.mti_dir,"../../stage2/mti.R"), .mti_ref)
.mti_q <- .mti_ref$.mti_q
.mti_scalar <- .mti_ref$.mti_scalar
.mti_band <- .mti_ref$.mti_band
.mti_lib <- local({
  so <- file.path(.mti_dir, "mti3.so")
  if (!file.exists(so)) stop("Run bash engine/build.sh from stage3 first")
  dll <- dyn.load(so)
  lapply(setNames(c("mt3_prepare","mt3_data","mt3_select"),c("prepare","data","select")),
         function(s) getNativeSymbolInfo(s,PACKAGE=dll))
})

.mti_cache <- new.env(parent=emptyenv())
mti_clear_cache <- function() {
  rm(list=ls(.mti_cache,all.names=TRUE),envir=.mti_cache)
  invisible(NULL)
}

# Encodings cannot alias a numeric binary input with an intended decimal value.
.mti_key <- function(x) {
  if (length(x)!=1L) stop("expected a scalar design")
  if (is.character(x) && !is.object(x) && !is.na(x) && !grepl(":",x,fixed=TRUE))
    return(paste0("s",x))
  if (is.numeric(x) && !is.object(x) && is.finite(x)) return(sprintf("d%a",x))
  paste0("q",as.character(.mti_scalar(x)))
}

.design <- function(content,level) {
  key <- paste("design",.mti_key(content),.mti_key(level),sep=":")
  hit <- .mti_cache[[key]]
  if (!is.null(hit)) return(hit)
  cc <- .mti_scalar(content)
  g <- .mti_scalar(level)
  stopifnot(cc >= 0.5, cc < 1, g > 0, g < 1)
  .mti_cache[[key]] <- list(key=key,cc=cc,g=g)
}

mti_count <- function(n,content="0.90",level="0.95") {
  stopifnot(length(n)==1,is.numeric(n),is.finite(n),n>=2,n==floor(n),n<=.Machine$integer.max)
  ds <- .design(content,level)
  key <- paste(ds$key,as.integer(n),sep=":")
  k <- .mti_cache[[key]]
  if (is.null(k)) {
    k <- .mti_ref$mti_count(n,ds$cc,ds$g)
    .mti_cache[[key]] <- k
  }
  k
}

mti_margin <- function(content="0.90", level="0.95", rho=0) {
  ds <- .design(content,level)
  stopifnot(ds$g>.5, is.numeric(rho), length(rho)==1, is.finite(rho),rho>=0,rho<1)
  key <- paste0("z:",ds$key)
  common <- .mti_cache[[key]]
  if (is.null(common)) {
    common <- .mti_ref$mti_margin(ds$cc,ds$g,0)
    stopifnot(all(is.finite(common)))
    .mti_cache[[key]] <- common
  }
  if (rho==0) return(common)
  z <- unname(common["z"])
  target <- as.numeric(ds$g)
  # Plackett integral. Only the design constant is cached, never a rounded rho.
  gap <- function(t) pnorm(t)*pnorm(z) - target + integrate(function(a)
    exp(-.5*(z^2+((t-z*sin(a))/cos(a))^2))/(2*pi),
    0,asin(rho),rel.tol=1e-11,abs.tol=1e-13)$value
  c(z=z,t=uniroot(gap,c(0,12),tol=1e-11)$root)
}

mti_prepare <- function(y,backend="fast") {
  backend <- match.arg(backend,c("fast","reference"))
  if (inherits(y,"mti_sample")) {
    if (y$backend!=backend) stop("prepared backend mismatch")
    return(y)
  }
  plain <- is.numeric(y) && !is.object(y)
  if (plain) {
    stopifnot(length(y)>=2,is.null(dim(y)),all(is.finite(y)))
    raw <- as.double(y)
  } else {
    raw <- as.character(.mti_q(y))
    stopifnot(length(raw)>=2)
  }
  n <- length(raw)
  if (backend=="reference") {
    dat <- .mti_ref$.mti_data(y)
    return(structure(list(backend=backend,n=n,dat=dat),class="mti_sample"))
  }
  ptr <- .Call(.mti_lib$prepare,raw)
  structure(list(backend=backend,n=n,ptr=ptr),class="mti_sample")
}

# Numerical inference uses the same exact centering convention in both
# backends. Convert deviations, not large uncentered observations.
.mti_center <- function(prep) {
  ptr <- if (prep$backend=="fast") prep$ptr else
    .Call(.mti_lib$prepare,as.character(prep$dat$x))
  v <- .Call(.mti_lib$data,ptr)
  x <- v[seq_len(prep$n)]
  ties <- v[prep$n+1L]==1
  if (any(!is.finite(x)) || (!ties && any(diff(x)<=0)))
    stop("normalized observations outside numerical precision; use exact hulls only")
  list(x=x,unit=2^v[prep$n+2L],ties=ties)
}

.mti_decode <- function(a,h,label,frontier=FALSE) {
  v <- gmp::as.bigq(a[,h])
  i <- as.integer(a[8,h])
  j <- as.integer(a[9,h])
  ans <- list(lower=v[1],upper=v[2],width=v[3],mass=v[4],start=v[5],tilt=v[6],
              closed_count=j-i+1L,closed_shift=v[7],singleton=isTRUE(v[3]==0),
              ties=a[11,h]=="1",method=label,backend="fast",first=i+1L,last=j+1L)
  if (frontier) ans <- c(list(epsilon=v[10]),ans)
  ans
}

.mti_select <- function(dat,m,mode,e=NULL) {
  if (dat$backend=="reference") {
    ref <- .mti_ref
    if (mode==4L) {
      ans <- ref$mti_frontier(dat$dat$x,m)
      return(lapply(ans,function(f) c(f,list(backend="reference"))))
    }
    p <- ref$.mti_knots(dat$dat,m)
    fit <- switch(mode+1L,ref$.mti_pick(dat$dat,p,e),ref$.mti_target(dat$dat,p,e),
                  ref$.mti_ordinary(dat$dat,as.integer(m),e,TRUE,p),
                  ref$.mti_ordinary(dat$dat,as.integer(m),e,FALSE,p))
    if (!is.null(fit)) {
      fit$backend <- "reference"
      fit$first <- 1L+sum(dat$dat$x<fit$lower)
      fit$last <- sum(dat$dat$x<=fit$upper)
    }
    return(fit)
  }
  a <- .Call(.mti_lib$select,dat$ptr,as.character(m),mode,as.character(e))
  if (ncol(a)==0L) return(NULL)
  if (mode==4L) return(lapply(seq_len(ncol(a)),function(h) .mti_decode(a,h,"profile",TRUE)))
  .mti_decode(a,1L,c("profile","fixed","ordinary","ordinary")[mode+1L])
}

mti_fit <- function(y,mass,epsilon=0,tilt=NULL,backend="fast") {
  if (!is.null(tilt) && !missing(epsilon)) stop("Supply either tilt or epsilon")
  dat <- mti_prepare(y,backend)
  m <- .mti_scalar(mass)
  if (!is.null(tilt)) return(.mti_select(dat,m,1L,.mti_scalar(tilt)))
  .mti_select(dat,m,0L,.mti_band(epsilon))
}

mti_ordinary <- function(y,k,epsilon,at_least=TRUE,backend="fast") {
  stopifnot(is.logical(at_least),length(at_least)==1L,!is.na(at_least))
  m <- .mti_scalar(k)
  stopifnot(m==floor(m))
  .mti_select(mti_prepare(y,backend),m,if (at_least) 2L else 3L,.mti_band(epsilon))
}

mti_frontier <- function(y,mass,backend="fast") {
  .mti_select(mti_prepare(y,backend),.mti_scalar(mass),4L)
}

mti_batch <- function(y,k,budgets,backend="fast") {
  dat <- mti_prepare(y,backend)
  m <- .mti_scalar(k)
  lapply(seq_along(budgets), function(i) .mti_select(dat,m,0L,.mti_band(budgets[i])))
}

# Weights refer to sorted rows. Closed membership includes every tied copy.
mti_weights <- function(fit,n) {
  stopifnot(length(n)==1L,n>=2,n==floor(n),!is.null(fit$start),fit$start+fit$mass<=n)
  left <- gmp::as.bigq(seq_len(n)-1L)
  a <- left
  a[left<fit$start] <- fit$start
  b <- left+1
  b[b>fit$start+fit$mass] <- fit$start+fit$mass
  w <- b-a
  w[w<0] <- 0
  w
}

mti_evaluate <- .mti_ref$mti_evaluate

# mti_count is exact for the design supplied. The pilot and refit select
# exact hulls. Gaussian quantiles and the standard error are numerical.
.mti_sd <- function(x) {
  r <- x - mean(x)
  b <- max(abs(r))
  if (!is.finite(b) || b==0) return(b)
  b*sqrt(mean((r/b)^2))
}

mti_infer <- function(y, allowance, content="0.90", level="0.95",
                      rule=c("common","plugin","local","content"),
                      units=c("absolute","sd","clipped_sd"), clip=1,
                      ordinary=FALSE, backend="fast") {
  rule <- match.arg(rule)
  units <- match.arg(units)
  stopifnot(is.logical(ordinary),length(ordinary)==1L,!is.na(ordinary),
            is.numeric(clip),length(clip)==1L,is.finite(clip),clip>0)
  if (rule=="local" && (units!="absolute" || ordinary))
    stop("Local rule requires absolute, fractional fitting")
  a <- .mti_scalar(allowance)
  design <- .design(content,level)
  stopifnot(a>=0,design$g>.5)
  dat <- mti_prepare(y,backend)
  n <- dat$n
  k <- mti_count(n,content,level)
  out <- list(k=k,n=n,content=design$cc,level=design$g,rule=rule,units=units,
              ordinary=ordinary,allowance=a,clip=clip,backend=dat$backend,
              joint="none",fit=NULL,pilot=NULL,fallback=FALSE,reason="",status="count only")
  if (is.na(k)) {
    out$status <- "full line, no qualifying count"
    out$reason <- "range cannot meet design"
    out$fallback <- TRUE
    out$fit <- list(lower=-Inf,upper=Inf,width=Inf,closed_count=n,
                    closed_shift=0,method="full support",backend=dat$backend)
    return(out)
  }
  mass <- gmp::as.bigq(k)
  choose <- function(b) .mti_select(dat,mass,if (ordinary) 2L else 0L,b)
  # Center exactly and divide by a power of two before forming any squares.
  if (units!="absolute") {
    norm <- .mti_center(dat)
    v <- norm$x
    if (units=="clipped_sd") {
      rad <- clip*n^.25*IQR(v)
      center <- median(v)
      v <- pmin(center+rad,pmax(center-rad,v))
    }
    v <- v-mean(v)
    sd0 <- .mti_sd(v)
    if (!is.finite(sd0) || sd0<=0) stop("degenerate scale, use absolute units")
    out$estimated_sd <- sd0*norm$unit
    if (!is.finite(out$estimated_sd) || out$estimated_sd==0)
      stop("estimated SD outside numerical range")
    e <- a*gmp::as.bigq(sd0)*gmp::as.bigq(norm$unit)
  } else e <- a
  out$budget <- out$pilot_budget <- e
  out$fit <- pilot <- choose(e)
  out$ties <- pilot$ties
  stopifnot(pilot$closed_count>=k)
  if (rule=="content" || a==0 || k==n || pilot$ties || pilot$closed_count==n) {
    out$reason <- if (rule=="content") "content rule" else if (a==0) "zero allowance" else
      if (k==n) "range forced" else if (pilot$ties) "tied observations" else "full pilot"
    out$fallback <- rule!="content" && a!=0
    return(out)
  }
  if (units=="absolute") norm <- .mti_center(dat)
  unit <- gmp::as.bigq(norm$unit)
  j <- seq_len(n)>=pilot$first & seq_len(n)<=pilot$last
  pj <- pilot$closed_count/n
  d <- as.numeric(pilot$closed_shift/unit)
  y0 <- norm$x
  psi <- j*(y0-d)/pj-y0
  out$orientation <- if (pilot$closed_shift>0) -1L else 1L
  phi <- out$orientation*psi
  if (units!="absolute") {
    # Product form avoids premature underflow of sd0^2.
    phi <- phi+as.numeric(a)*((v/sd0)*v-sd0)/2
  }
  scale <- .mti_sd(phi)
  out$influence_sd <- scale*norm$unit
  if (!is.finite(out$influence_sd) || out$influence_sd<=0)
    stop("influence SD outside numerical range")
  cc <- as.numeric(design$cc)
  rho <- if (units=="absolute") cc*abs(d)/(sqrt(cc*(1-cc))*scale) else
    mean((j-pj)*(phi/scale))/sqrt(pj*(1-pj))
  out$rho <- min(max(rho,0),1-1/n)
  margin <- mti_margin(content,level,if (rule=="plugin") out$rho else 0)
  force_zero <- FALSE
  if (rule=="local") {
    target <- as.numeric(design$g)/pnorm(unname(margin["z"]))
    r0 <- qnorm((1+target)/2)
    ratio <- as.numeric(e/unit)*sqrt(n)/scale
    cutoff <- r0*scale/sqrt(n)
    out$local_threshold <- r0
    out$below_local_threshold <- e < gmp::as.bigq(cutoff)*unit
    force_zero <- e <= gmp::as.bigq(cutoff)*unit
    if (force_zero) {
      margin["t"] <- ratio
    } else {
      gap <- function(t) pnorm(t)+pnorm(2*ratio-t)-1-target
      lo <- unname(margin["t"])
      margin["t"] <- if (gap(lo)>=0) lo else if (gap(r0)<=0) r0 else
        uniroot(gap,c(lo,r0),tol=1e-11)$root
    }
  }
  # One binary64 inward step in normalized units, then exact subtraction.
  # No rounding of the fit tolerance outward by an arbitrary epsilon.
  step <- unname(margin["t"])*scale/sqrt(n)
  if (!is.finite(step) || (step==0 && !force_zero)) stop("invalid adjustment")
  b <- e-gmp::as.bigq(step)*unit
  if (force_zero || b<0) b <- gmp::as.bigq(0)
  out$fit <- choose(b)
  stopifnot(out$fit$closed_count>=k, abs(out$fit$tilt)<=b)
  out$pilot <- pilot
  out$margin <- margin
  out$budget <- b
  out$clipped_to_zero <- isTRUE(b==0)
  out$status <- "adjusted"
  out$joint <- if (isTRUE(out$below_local_threshold)) "local feasibility uncertain" else
    "pointwise asymptotic under stated assumptions"
  out
}
