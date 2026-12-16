# Stage 9. Source this script from an R session with the gmp package.
# Stage 2 supplies only exact input handling, the scan count and normal margins.
.mti9 <- local({
  paths <- Filter(Negate(is.null), lapply(sys.frames(), function(f) f$ofile))
  if (!length(paths)) stop("Use source() on mti9.R")
  here <- dirname(normalizePath(tail(paths,1)[[1]]))
  e <- new.env(parent=asNamespace("stats"))
  sys.source(file.path(here,"../../stage2/mti.R"), e)
  e
})

# Exact centered block sums Z. On the bridge between i and i+1 the
# displacement varies over (Z[i], Z[i+1])/k with both roots fixed.
.mti9_blocks <- function(dat,k) {
  stopifnot(is.numeric(k),length(k)==1L,is.finite(k),floor(k)==k,k>=2,k<dat$n)
  k <- as.integer(k)
  idx <- seq_len(dat$n-k+1L)
  a <- dat$x[idx]
  u <- dat$x[idx+k-1L]
  z <- dat$prefix[idx+k]-dat$prefix[idx]-k*dat$mu
  stopifnot(all(u>a),all(diff(z)>0))
  j <- idx[-length(idx)]
  H <- gmp::as.bigq("5/8")
  t <- gmp::as.bigq("1/4")
  # The centered graph has one ramp per open bridge. The rest is flat.
  A <- z[j]+H*(a[j]+u[j+1L]-2*dat$mu)
  B <- A+u[j+1L]-a[j]
  stopifnot(all(B>A),all(A[-1L]>=B[-length(B)]))
  list(dat=dat,k=k,z=z,a=a,u=u,H=H,t=t,j=j,A=A,B=B)
}

# Inverse of the graph evaluated without constructing the penalized mode.
# The i-th ramp contributes [y-A_i]_+ - [y-B_i]_+.
.mti9_edge <- function(g,y) {
  pos <- function(z) {
    z[z<0] <- 0
    z
  }
  (g$z[1L]+sum(pos(y-g$A)-pos(y-g$B)))/g$k
}

# All attainable block optimizers and spanning bridges, in rank order.
# At a block the cheapest feasible change of sum expands just one endpoint.
.mti9_min <- function(g,b,centered=FALSE) {
  z <- g$z
  j <- g$j
  a <- g$a
  u <- g$u
  mu <- g$dat$mu
  H <- if (centered) g$H else gmp::as.bigq(0)
  limit <- (g$k+if (centered) g$t else 0)*b
  left <- z[j]+H*(a[j]+u[j+1L]-2*mu)
  right <- left+diff(z)
  blocks <- which(c(TRUE,right<=limit) & c(left>= -limit,TRUE))
  bridges <- which(left<limit & right> -limit)
  lo <- a[blocks]
  hi <- u[blocks]
  if (centered && length(blocks)) {
    v <- z[blocks]+H*(lo+hi-2*mu)
    shift <- v-limit
    shift[shift<0] <- 0
    lo <- lo-shift/H
    shift <- -v-limit
    shift[shift<0] <- 0
    hi <- hi+shift/H
  }
  # Choose an interior witness on each open bridge. The midpoint convention
  # also works if the admissible part consists of a single interior point.
  tilt <- z[blocks]/g$k
  if (length(bridges)) {
    lo <- c(lo,a[bridges])
    hi <- c(hi,u[bridges+1L])
    p <- left[bridges]
    v <- right[bridges]
    p[p< -limit] <- -limit
    v[v>limit] <- limit
    tilt <- c(tilt,(z[bridges]+(p+v)/2-left[bridges])/g$k)
  }
  width <- hi-lo
  stopifnot(length(width)>0,all(width>0))
  keep <- which(width==min(width))
  # Secondary tie choice only affects the displayed witness.
  tied <- keep[lo[keep]==min(lo[keep])]
  i <- tied[abs(tilt[tied])==min(abs(tilt[tied]))][1L]
  lower <- lo[i]
  upper <- hi[i]
  members <- (g$dat$x>=lower & g$dat$x<=upper)
  count <- sum(members)
  score <- g$k*tilt[i]+H*(lower+upper-2*mu)
  stopifnot(abs(score)<=limit,count>=g$k,g$dat$ties || count<=g$k+1L)
  list(lower=lower,upper=upper,width=width[i],closed_count=count,
       closed_shift=sum(g$dat$x[members])/count-mu,tilt=tilt[i],
       all_lower=unique(lo[keep]),all_upper=unique(hi[keep]))
}

.mti9_direct <- function(g,b,e) {
  stopifnot(0<=b,b<=e)
  dm <- .mti9_edge(g,-(g$k+g$t)*b)
  dp <- .mti9_edge(g, (g$k+g$t)*b)
  stopifnot(dm<=dp,dm*g$k>=g$z[1L],dp*g$k<=g$z[length(g$z)])
  R <- max(abs(dm),abs(dp))
  direct <- .mti9_min(g,min(e,R))
  stopifnot(abs(direct$tilt)<=min(e,R))
  list(k=g$k,b=b,e=e,dm=dm,dp=dp,R=R,clipped=R>e,T=direct)
}

mti9_direct <- function(x,k,b,e) {
  g <- .mti9_blocks(.mti9$.mti_data(x),k)
  .mti9_direct(g,.mti9$.mti_scalar(b),.mti9$.mti_scalar(e))
}

.mti9_rules <- function(g,b,e) {
  z <- .mti9_direct(g,b,e)
  emp <- .mti9_min(g,b)
  R1 <- b+(g$t*b+g$H*abs(emp$lower+emp$upper-2*g$dat$mu))/g$k
  approx <- .mti9_min(g,min(e,R1))
  ref <- .mti9_min(g,b,TRUE)
  stopifnot(abs(approx$tilt)<=min(e,R1),
            z$dm<=ref$tilt,ref$tilt<=z$dp,z$clipped || z$T$width<=ref$width)
  c(z,list(R1=R1,E=emp,C=ref,T1=approx))
}

# Given count and allowance, no statistical calibration assumed.
mti9_fit <- function(x,k,b,e) {
  dat <- .mti9$.mti_data(x)
  g <- .mti9_blocks(dat,k)
  .mti9_rules(g,.mti9$.mti_scalar(b),.mti9$.mti_scalar(e))
}

# Study design c=.90, confidence=.95. Pilot score uses the closed hull.
# Normalize before floating-point calculations and subtract in exact units.
.mti9_allowances <- function(g,e) {
  zero <- gmp::as.bigq(0)
  p <- .mti9_min(g,e)
  n <- g$dat$n
  if (e==0 || p$closed_count==n) {
    return(list(zero=zero,two=zero,plugin=e))
  }
  x <- g$dat$x
  span <- x[n]-x[1]
  inside <- x>=p$lower & x<=p$upper
  x0 <- as.numeric((x-g$dat$mu)/span)
  shift <- as.numeric(p$closed_shift/span)
  psi <- inside*(x0-shift)*(n/p$closed_count)-x0
  v <- sqrt(mean((psi-mean(psi))^2))
  stopifnot(is.finite(v),v>0)
  rho <- min(1-1/n,3*abs(shift)/v)
  common <- .mti9$mti_margin()
  tau <- min(common[["t"]],.mti9$mti_margin(rho=rho)[["t"]])
  se <- v/sqrt(n)
  prob <- .95/pnorm(common[["z"]])
  threshold <- qnorm((1+prob)/2)
  ratio <- as.numeric(e/span)/se
  inward <- function(t) max(zero,e-gmp::as.bigq(t*se)*span)
  two <- zero
  if (ratio>threshold) {
    error <- function(t) pnorm(t)+pnorm(2*ratio-t)-1-prob
    a <- common[["t"]]
    z <- if (error(a)>=0) a else if (error(threshold)<=0) threshold else
      uniroot(error,c(a,threshold),tol=1e-12)$root
    two <- inward(z)
  }
  list(zero=zero,two=two,plugin=inward(tau))
}

# Returns all three diagnostics. No population mean displacement guarantee.
mti9_infer <- function(x,e) {
  dat <- .mti9$.mti_data(x)
  e <- .mti9$.mti_scalar(e)
  stopifnot(e>=0)
  n <- dat$n
  k <- .mti9$mti_count(n)
  out <- list(n=n,k=k,e=e,status="ok",rules=NULL,fallback=NULL)
  if (is.na(k) || k==n || dat$ties) {
    out$status <- if (is.na(k)) "no qualifying count" else if (k==n) "range forced" else "ties"
    out$fallback <- list(lower=if (is.na(k)) -Inf else dat$x[1L],
                         upper=if (is.na(k))  Inf else dat$x[n],closed_count=n)
    return(out)
  }
  g <- .mti9_blocks(dat,k)
  out$rules <- lapply(.mti9_allowances(g,e),function(b) .mti9_rules(g,b,e))
  out
}
