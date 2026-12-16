# Public-interface regression cases. Run from stage3 after building the engine.
source("engine/mti.R")
Q <- gmp::as.bigq
near <- function(x,y,tol=5e-10) {
  stopifnot(length(x)==length(y),all(is.finite(x)),all(is.finite(y)),
            all(abs(x-y)<=tol*pmax(1,abs(y))))
}
fail <- function(expr) inherits(try(force(expr),silent=TRUE),"try-error")
# Stage 2 loses the scale at both extremes. Verify the failure separately.
old <- new.env(parent=.GlobalEnv)
sys.source("../stage2/mti.R",envir=old)
x <- (seq_len(500)/500)^2
stopifnot(old$mti_infer(x,.01)$status=="adjusted")
for (b in c(1e-180,1e170)) {
  stopifnot(old$mti_infer(x*b,.01*b)$status=="count only, unstable influence scale")
}
cat("Reproduced the two Stage 2 scale failures.\n")

# Do not infer rank ties from approximately equal floating values. Compare
# exact membership against the *supplied* values and the expected closed count.
members <- function(data,f) {
  values <- Q(data)
  keep <- values>=f$lower & values<=f$upper
  stopifnot(sum(keep)==f$closed_count,
            sum(values[keep])/sum(keep)-sum(values)/length(data)==f$closed_shift)
  keep
}

# Independent check on the original scale, applied to moderate data only.
recompute <- function(data,o) {
  j <- members(data,o$pilot)
  m <- mean(data[j])
  v <- data-mean(data)
  d <- m-mean(data)
  score <- j*(data-m)/mean(j)-v
  phi <- if (d<=0) score else -score
  e <- as.numeric(o$allowance)
  if (o$units!="absolute") {
    z <- data
    if (o$units=="clipped_sd") {
      ir <- o$clip*IQR(z)*length(z)^.25
      z <- pmin(median(z)+ir,pmax(median(z)-ir,z))
    }
    z <- z-mean(z)
    s <- sqrt(sum(z^2)/length(z))
    near(o$estimated_sd,s)
    phi <- phi+e*(z^2-s*s)/(2*s)
    e <- e*s
  }
  sD <- sqrt(mean((phi-mean(phi))^2))
  near(o$influence_sd,sD)
  c0 <- as.numeric(o$content)
  rh <- if (o$units=="absolute") {
    c0*abs(d)/sqrt(c0*(1-c0))/sD
  } else cor(j,phi)
  rh <- min(1-1/length(data),max(0,rh))
  near(o$rho,rh)
  if (o$rule %in% c("common","plugin")) {
    z <- o$margin[["z"]]
    t <- o$margin[["t"]]
    rho <- if (o$rule=="common") 0 else rh
    prob <- integrate(function(a) dnorm(a)*pnorm((t-rho*a)/sqrt(1-rho^2)),
                      -Inf,z,rel.tol=1e-11)$value
    near(prob,as.numeric(o$level))
    near(as.numeric(o$budget),max(0,e-sD*t/sqrt(length(data))))
  }
  invisible(TRUE)
}

# The fixed e, standardized and capped modes should preserve the same rows,
# even under reversal of sign. The particular x has no pilot width ties.
scales <- c(1e-180,-1e-180,1e170,-1e170)
transforms <- 0L
for (u in c("absolute","sd","clipped_sd")) {
  for (r in c("common","plugin","local")) {
    if (u!="absolute" && r=="local") next
    a <- if (u=="absolute") .01 else .05
    # A small cap ensures actual clipping in the capped case.
    base <- mti_infer(x,a,units=u,rule=r,clip=.15,backend="reference")
    stopifnot(base$status=="adjusted")
    recompute(x,base)
    selected <- members(x,base$fit)
    pilot <- members(x,base$pilot)
    for (factor in scales) {
      data <- x*factor
      for (backend in c("fast","reference")) {
        f <- mti_infer(data,if (u=="absolute") abs(factor)*a else a,
                       units=u,rule=r,clip=.15,backend=backend)
        stopifnot(f$status=="adjusted",identical(f$k,base$k),
                  identical(members(data,f$fit),selected),
                  identical(members(data,f$pilot),pilot),
                  f$clipped_to_zero==base$clipped_to_zero)
        near(f$influence_sd/abs(factor),base$influence_sd)
        near(as.numeric(f$budget)/abs(factor),as.numeric(base$budget))
        near(f$rho,base$rho)
        near(f$margin,base$margin)
        if (u!="absolute") near(f$estimated_sd/abs(factor),base$estimated_sd)
        transforms <- transforms+1L
      }
    }
  }
}
cat(transforms,"extreme-unit and reflected inference checks passed\n")

# At n=100 the two omitted extremes and symmetric pilot stay fixed across
# the threshold. Construct the equality using the public rounded threshold.
x0 <- (seq_len(100)-50.5)^3
for (backend in c("fast","reference")) {
  pilot <- mti_infer(x0,1,rule="local",backend=backend)
  e0 <- unname(pilot$local_threshold*pilot$influence_sd/10)
  for (delta in c(-1e-7,0,1e-7)) {
    y <- mti_infer(x0,e0*(1+delta),rule="local",backend=backend)
    stopifnot(y$status=="adjusted", y$influence_sd==pilot$influence_sd,
              y$below_local_threshold==(delta<0), y$clipped_to_zero==(delta<=0),
              (y$budget==0)==(delta<=0))
    if (delta==0) {
      stopifnot(y$fit$tilt==0,grepl("asymptotic",y$joint))
    }
  }
  # Qualification, unit and rule compatibility.
  f <- mti_infer(1:5,.1,backend=backend)
  stopifnot(is.na(f$k), f$fit$lower==-Inf, f$fit$upper==Inf)
  for (case in list(c(50,".9"),c(100,".95"),c(500,".99"))) {
    n <- as.integer(case[1L])
    full <- mti_infer(seq_len(n),.1,case[2L],backend=backend)
    stopifnot(full$status=="count only",full$fit$lower==1,full$fit$upper==n,
              full$fit$closed_count==n,full$fit$closed_shift==0)
  }
  stopifnot(mti_infer(c(1,1,2:99),.1,backend=backend)$status=="count only",
            mti_infer(x,.0,backend=backend)$status=="count only",
            fail(mti_infer(x,.5,rule="local",units="sd",backend=backend)),
            fail(mti_infer(x,.5,rule="local",ordinary=TRUE,backend=backend)),
            fail(mti_fit(x,2,tilt=1000,backend=backend)),
            fail(mti_fit(c(1,2,Inf),2,backend=backend)),
            fail(mti_fit(c("2","1/0"),2,backend=backend)))
}
cat("Local equality, qualification and invalid-input regressions passed\n")

# All threshold decisions are categorical. Compare ordinary versus fractional
# fit results through the backends at each computed budget independently.
set.seed(31071963)
trials <- 0L
for (law in c("ln","exp")) for (i in 1:3) {
  x <- if (law=="ln") rlnorm(100,sdlog=1.25) else rexp(100)
  for (unit in c("absolute","sd","clipped_sd"))
    for (rule in c("common","plugin"))
      for (ordinary in c(FALSE,TRUE)) {
        a <- mti_infer(x,.1,units=unit,rule=rule,ordinary=ordinary,backend="fast")
        b <- mti_infer(x,.1,units=unit,rule=rule,ordinary=ordinary,backend="reference")
        stopifnot(a$status==b$status,a$k==b$k,a$fit$closed_count>=a$k,
                  a$fit$lower==b$fit$lower,a$fit$upper==b$fit$upper)
        if (a$status=="adjusted") {
          recompute(x,a)
          recompute(x,b)
          stopifnot(a$pilot$lower==b$pilot$lower,a$pilot$upper==b$pilot$upper,
                    a$clipped_to_zero==b$clipped_to_zero)
          near(as.numeric(a$budget),as.numeric(b$budget))
        }
        for (check in list(a,b)) {
          if (ordinary) stopifnot(abs(check$fit$closed_shift)<=check$budget)
          alt <- if (ordinary) {
            mti_ordinary(x,a$k,check$budget,backend="reference")
          } else mti_fit(x,a$k,check$budget,backend="reference")
          stopifnot(alt$lower==check$fit$lower,alt$upper==check$fit$upper,
                    alt$start==check$fit$start,alt$mass==check$fit$mass,
                    alt$tilt==check$fit$tilt)
        }
        trials <- trials+1L
      }
}
cat(trials,"paired fitted-budget checks passed\n")

# Cache identity matters at exact eligibility boundaries. With n=k=2,
# A_2=(1-c)^2. Binary64 .9 is slightly larger than 9/10.
for (pass in 1:2) {
  mti_clear_cache()
  if (pass==2) stopifnot(is.na(mti_count(2,.9,"0.01")))
  stopifnot(mti_count(2,"0.9","0.01")==2L,is.na(mti_count(2,.9,"0.01")),
            mti_count(2,Q("9/10"),Q("1/100"))==2L)
}
for (k in c(2,3,4)) for (backend in c("fast","reference")) {
  x <- c(2,1,5,8,12,0)
  prep <- mti_prepare(x,backend)
  for (es in list(c(0,.1,2,Inf),c("0","1/10","2"),Q(c("0","1/10","2")))) {
    fits <- mti_batch(prep,k,es,backend=backend)
    stopifnot(length(fits)==length(es))
    for (i in seq_along(es)) {
      got <- fits[[i]]
      f <- mti_fit(rev(x),k,es[i],backend=backend)
      stopifnot(f$start==got$start,f$tilt==got$tilt,
                got$closed_count==f$closed_count)
    }
  }
}
# Under width ties reflection switches the winning original block.
stopifnot(mti_fit(1:4,2,Inf)$lower==1,mti_fit(-(1:4),2,Inf)$lower == -4)
stale <- unserialize(serialize(mti_prepare(1:4),NULL))
stopifnot(fail(mti_fit(stale,2,0)),fail(mti_fit(mti_prepare(1:4),2,0,backend="reference")))
cat("Cache identity, prepared inputs, permutations and tie conventions passed\n")
