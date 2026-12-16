# Exact reference implementation of unpenalized scalar MTI. Requires gmp.
# Numeric data and allowances are the binary values passed. For exact
# decimal/rational inputs use character vectors ("0.1", "1/10").
if (!requireNamespace("gmp", quietly = TRUE)) stop("Install the R package gmp")

.mti_q <- function(x) {
  if (inherits(x, "bigq") || inherits(x, "bigz")) {
    stopifnot(length(x) > 0, !any(is.na(x)))
    return(gmp::as.bigq(x))
  }
  stopifnot(length(x) > 0, is.null(dim(x)), !anyNA(x))
  if (is.numeric(x) && !is.object(x)) {
    stopifnot(all(is.finite(x)))
    return(gmp::as.bigq(x))
  }
  stopifnot(is.character(x),
            all(grepl("^-?([0-9]+(/[0-9]+)?|[0-9]*\\.[0-9]+)$", x)))
  # Parse separately. GMP may interpret leading zeros as octal.
  digits <- function(z) gmp::as.bigz(sub("^0+(?=[0-9])", "", z, perl = TRUE))
  a <- sub("^-", "", x)
  den <- rep("1", length(a))
  fr <- grepl("/", a)
  dec <- grepl(".", a, fixed = TRUE)
  den[fr] <- sub(".*/", "", a[fr])
  den[dec] <- paste0("1", strrep("0", nchar(sub(".*\\.", "", a[dec]))))
  den <- digits(den)
  stopifnot(all(den > 0))
  num <- digits(sub("\\.", "", sub("/.*", "", a)))
  gmp::as.bigq(num * ifelse(startsWith(x, "-"), -1L, 1L), den)
}

.mti_scalar <- function(x) {
  stopifnot(length(x) == 1L)
  .mti_q(x)
}

.mti_band <- function(e) {
  if (identical(e, Inf)) return(NULL)
  e <- .mti_scalar(e)
  stopifnot(e >= 0)
  e
}

.mti_data <- function(y) {
  x <- .mti_q(y)
  n <- length(x)
  stopifnot(n >= 2L)
  x <- x[order(as.numeric(x))]
  # Exact insertion on any unresolved near-ties.
  if (any(diff(x) < 0)) {
    for (i in 2:n) {
      j <- i
      while (j > 1 && x[j] < x[j - 1]) {
        x[c(j - 1, j)] <- x[c(j, j - 1)]
        j <- j - 1
      }
    }
  }
  run <- c(TRUE, diff(x) != 0)
  group <- cumsum(run)
  list(x = x, n = n, prefix = c(gmp::as.bigq(0), cumsum(x)),
       mu = sum(x) / n, ties = !all(run),
       first = which(run)[group], last = c(which(run)[-1] - 1L, n)[group])
}

# Slice start t is zero-based and mass m is in observation units.
.mti_indices <- function(t, m) {
  list(i = as.integer(floor(t)) + 1L, j = -as.integer(floor(-(t + m))))
}

.mti_knots <- function(dat, m) {
  m <- .mti_scalar(m)
  n <- dat$n
  stopifnot(m > 1, m <= n)
  count <- as.integer(floor(n - m)) + 1L
  t <- gmp::as.bigq(seq_len(count) - 1L)
  if (m != floor(m)) {
    t <- t[rep(seq_len(count), each = 2L)] + rep(gmp::as.bigq(0:1), count) * (floor(m) + 1 - m)
  }
  ix <- .mti_indices(t, m)
  i <- ix$i
  j <- ix$j
  total <- dat$prefix[j + 1L] - dat$prefix[i] -
    (t - i + 1) * dat$x[i] - (j - t - m) * dat$x[j]
  list(m = m, t = t, d = total / m - dat$mu, i = i, j = j,
       width = dat$x[j] - dat$x[i])
}

.mti_result <- function(dat, m, t, d, method) {
  ix <- .mti_indices(t, m)
  left <- dat$first[ix$i]
  right <- dat$last[ix$j]
  size <- right - left + 1L
  retained <- (dat$prefix[right + 1L] - dat$prefix[left]) / size
  a <- dat$x[left]
  b <- dat$x[right]
  list(lower = a, upper = b, width = b - a, mass = m, start = t, tilt = d,
       closed_count = size, closed_shift = retained - dat$mu,
       singleton = isTRUE(a == b), ties = dat$ties, method = method)
}

.mti_target <- function(dat, p, delta, label = "fixed") {
  delta <- .mti_scalar(delta)
  z <- which(p$d == delta)
  if (length(z)) {
    t <- p$t[z[1L]]
  } else {
    h <- sum(p$d < delta)
    if (!h || h == length(p$d)) stop("Requested tilt is unattainable")
    t <- p$t[h] + (delta - p$d[h]) * (p$t[h+1L] - p$t[h]) /
      (p$d[h+1L] - p$d[h])
  }
  .mti_result(dat, p$m, t, delta, label)
}

.mti_pick <- function(dat, p, e) {
  ok <- if (is.null(e)) seq_along(p$d) else which(abs(p$d) <= e)
  zero <- .mti_target(dat, p, 0, "profile")
  if (!length(ok)) return(zero)
  z <- ok[p$width[ok] == min(p$width[ok])]
  z <- z[dat$x[p$i[z]] == dat$x[p$i[z[1L]]]]
  z <- z[abs(p$d[z]) == min(abs(p$d[z]))][1L]
  if (zero$width < p$width[z] ||
      (zero$width == p$width[z] && zero$lower <= dat$x[p$i[z]])) return(zero)
  .mti_result(dat, p$m, p$t[z], p$d[z], "profile")
}

mti_fit <- function(y, mass, epsilon = 0, tilt = NULL) {
  if (!is.null(tilt) && !missing(epsilon)) stop("Supply either tilt or epsilon")
  dat <- .mti_data(y)
  p <- .mti_knots(dat, mass)
  if (!is.null(tilt)) return(.mti_target(dat, p, tilt))
  .mti_pick(dat, p, .mti_band(epsilon))
}

# Exact right-continuous frontier. Return changes only. Equal thresholds
# are processed together. Resolve ties by lower endpoint, |tilt|, start.
mti_frontier <- function(y, mass) {
  dat <- .mti_data(y)
  p <- .mti_knots(dat, mass)
  best <- .mti_target(dat, p, 0, "profile")
  out <- list(c(list(epsilon = gmp::as.bigq(0)), best))
  l <- sum(p$d < 0)
  r <- length(p$d) - sum(p$d > 0) + 1L
  end <- length(p$d)
  while (l > 0 || r <= end) {
    if (r > end || (l > 0 && -p$d[l] <= p$d[r])) {
      h <- l
      l <- l - 1L
      # Use earliest start on a plateau.
      while (l > 0 && p$d[l] == p$d[h]) {
        h <- l
        l <- l - 1L
      }
    } else {
      h <- r
      r <- r + 1L
    }
    e <- abs(p$d[h])
    if (p$width[h] > best$width ||
        (p$width[h] == best$width && dat$x[p$i[h]] >= best$lower)) next
    best <- .mti_result(dat, p$m, p$t[h], p$d[h], "profile")
    slot <- length(out) + as.integer(e != out[[length(out)]]$epsilon)
    out[[slot]] <- c(list(epsilon = e), best)
  }
  out
}

# Ordinary means of whole blocks. For distinct values the first size
# settles the at-least problem whenever it qualifies. Otherwise use the monotone right endpoint search.
mti_ordinary <- function(y, k, epsilon, at_least = TRUE) {
  .mti_ordinary(.mti_data(y), k, .mti_band(epsilon), at_least)
}

.mti_ordinary <- function(dat,k,e,at_least,p=NULL) {
  stopifnot(is.numeric(k), length(k) == 1L, k == floor(k), k >= 2,
            k <= dat$n, is.logical(at_least), length(at_least) == 1, !is.na(at_least))
  if (is.null(p)) p <- .mti_knots(dat, k)
  ok <- dat$first[p$i] == p$i & dat$last[p$j] == p$j
  if (!is.null(e)) ok <- ok & abs(p$d) <= e
  z <- which(ok)
  best <- NULL
  if (length(z)) {
    z <- z[p$width[z] == min(p$width[z])][1L]
    best <- .mti_result(dat, p$m, p$t[z], p$d[z], "ordinary")
    if (!dat$ties) return(best)
  }
  if (!at_least) return(best)
  n <- dat$n
  j <- n
  mean_shift <- function(i,j) (dat$prefix[j+1L]-dat$prefix[i])/(j-i+1) - dat$mu
  for (i in which(dat$first == seq_len(n))) {
    if (i+k-1 > n) break
    j <- max(j, dat$last[i+k-1])
    if (!is.null(e) && mean_shift(i,j) < -e) next
    while (dat$first[j]-i >= k) {
      prev <- dat$first[j]-1L
      if (!is.null(e) && mean_shift(i,prev) < -e) break
      j <- prev
    }
    d <- mean_shift(i,j)
    if (!is.null(e) && d > e) next
    w <- dat$x[j]-dat$x[i]
    if (is.null(best) || w < best$width ||
        (w == best$width && dat$x[i] < best$lower))
      best <- .mti_result(dat, .mti_q(j-i+1), .mti_q(i-1), d, "ordinary")
  }
  best
}

# Exact scan recurrence in scan.md. Prefer small decimal strings for speed.
mti_count <- function(n, content = "0.90", level = "0.95") {
  cc <- .mti_scalar(content)
  lev <- .mti_scalar(level)
  stopifnot(length(n) == 1L, is.numeric(n), is.finite(n), n >= 2, n == floor(n),
            cc >= 0.5, cc < 1, lev > 0, lev < 1)
  d <- gmp::denominator(cc)
  a <- d - gmp::numerator(cc)
  b <- d - 2*a
  central <- den <- d^n
  row <- (b+a)^n
  diag <- b^n
  k <- NA_integer_
  for (j in seq_len(n %/% 2) - 1L) {
    h <- gmp::as.bigz(j + 1)
    central <- central - 2*row + diag
    if (b > 0) {
      neighbor <- (a*(n-2*j)*diag) %/% (h*b)
      next_row <- (a*((n-j)*b*(row-diag) - a*(n-2*j)*diag)) %/% (h*b*(a+b))
      next_diag <- (a*a*(n-2*j)*(n-2*j-1)*diag) %/% (h*h*b*b)
    } else {
      neighbor <- gmp::as.bigz(0)
      next_row <- ((n-j)*row) %/% h
      next_diag <- if (2*h == n) next_row else gmp::as.bigz(0)
    }
    safe <- central - h*(next_row - row + diag + neighbor)
    stopifnot(safe >= 0, safe <= central, central <= den)
    if (safe * gmp::denominator(lev) < den * gmp::numerator(lev)) break
    k <- as.integer(n-j)
    row <- next_row
    diag <- next_diag
  }
  k
}

# Integrate the scan limit and then the Gaussian orthant. Plackett's
# derivative integrated with rho = sin(theta) keeps the integrand bounded.
mti_margin <- function(content = "0.90", level = "0.95", rho = 0) {
  cc <- as.numeric(.mti_scalar(content))
  lev <- as.numeric(.mti_scalar(level))
  stopifnot(cc >= .5, cc < 1, lev > .5, lev < 1,
            length(rho) == 1L, is.finite(rho), rho >= 0, rho < 1)
  quad <- function(f, upper) integrate(f, 0, upper, rel.tol = 1e-11, abs.tol = 1e-13)$value
  if (cc == .5) {
    z <- sqrt(qchisq(lev, 3))
  } else {
    scan <- function(z) {
      split <- z * sqrt(2*cc)
      f <- function(r) sqrt(2/pi)*r^2*exp(-r^2/2) * pnorm((split-r)/sqrt(2*cc-1))
      # Split at the conditional step, including its narrow transition.
      cuts <- sort(unique(c(0, pmax(0, split + c(-10,0,10)*sqrt(2*cc-1)), Inf)))
      sum(vapply(seq_len(length(cuts)-1L), function(i)
        integrate(f, cuts[i], cuts[i+1L], rel.tol=1e-11, abs.tol=1e-13)$value, 0.0))
    }
    z <- uniroot(function(z) scan(z) - lev, c(0, 15), tol=1e-11)$root
  }
  stopifnot(pnorm(z) > lev)
  t <- qnorm(lev/pnorm(z))
  if (rho > 0) {
    joint <- function(t) pnorm(t)*pnorm(z) + quad(function(a)
      exp(-.5*(z^2 + ((t-z*sin(a))/cos(a))^2))/(2*pi), asin(rho))
    t <- uniroot(function(t) joint(t) - lev, c(0, 12), tol=1e-11)$root
  }
  c(z = z, t = t)
}

# Fixed physical e or a multiple eta of population SD. The two estimated
# SD rules affect only the allowance. Data are never trimmed before fitting.
mti_infer <- function(y, allowance, content = "0.90", level = "0.95",
                      rule = c("common","plugin","local","content"),
                      units = c("absolute","sd","clipped_sd"), clip = 1,
                      ordinary = FALSE) {
  stopifnot(is.logical(ordinary), length(ordinary)==1, !is.na(ordinary))
  rule <- match.arg(rule)
  units <- match.arg(units)
  if (rule == "local" && units != "absolute") stop("Local rule requires absolute units")
  if (rule == "local" && ordinary) stop("Local theory requires fractional fitting")
  a <- .mti_scalar(allowance)
  stopifnot(a >= 0, .mti_scalar(level) > .5, is.numeric(clip),
            length(clip) == 1L, is.finite(clip), clip > 0)
  dat <- .mti_data(y)
  n <- dat$n
  k <- mti_count(n, content, level)
  out <- list(k=k, n=n, content=.mti_scalar(content), level=.mti_scalar(level),
              rule=rule, units=units, ordinary=ordinary, allowance=a, clip=clip, ties=dat$ties,
              joint="none", fit=NULL)
  if (is.na(k)) {
    out$status <- "full line, no qualifying count"
    out$fit <- list(lower=-Inf, upper=Inf, width=Inf, closed_count=n,
                    closed_shift=0, method="full support")
    return(out)
  }
  p <- .mti_knots(dat, k)
  choose_fit <- function(b) {
    if (ordinary) .mti_ordinary(dat, k, b, TRUE, p) else .mti_pick(dat, p, b)
  }
  if (units == "absolute") {
    e <- a
  } else {
    # Exact centering keeps the influence calculation translation stable.
    y0 <- as.numeric(dat$x - dat$mu)
    v <- y0
    if (units == "clipped_sd") {
      r <- clip * n^.25 * IQR(v)
      v <- pmin(median(v)+r, pmax(median(v)-r, v))
    }
    v <- v - mean(v)
    s <- sqrt(mean(v^2))
    stopifnot(is.finite(s), s > 0)
    e <- a * .mti_q(s)
    out$estimated_sd <- s
  }
  out$budget <- e
  out$fit <- pilot <- choose_fit(e)
  out$status <- "count only"
  if (rule == "content" || a == 0 || k == n || dat$ties || pilot$closed_count == n) return(out)
  y0 <- as.numeric(dat$x - dat$mu)
  J <- (dat$x >= pilot$lower & dat$x <= pilot$upper)
  d <- as.numeric(pilot$closed_shift)
  psi <- J*(y0-d)/mean(J) - y0
  phi <- if (d > 0) -psi else psi
  if (units != "absolute") phi <- phi + as.numeric(a) * (v^2 - s^2)/(2*s)
  scale <- sqrt(mean((phi-mean(phi))^2))
  if (!is.finite(scale) || scale <= 0) {
    out$status <- "count only, unstable influence scale"
    return(out)
  }
  cc <- as.numeric(out$content)
  rho <- if (units == "absolute") cc*abs(d)/(sqrt(cc*(1-cc))*scale) else
    mean((J-mean(J))*phi)/(sqrt(mean(J)*(1-mean(J)))*scale)
  rho <- min(max(rho, 0), 1-1/n)
  margin <- mti_margin(content, level, if (rule == "plugin") rho else 0)
  if (rule == "local") {
    target <- as.numeric(out$level) / pnorm(margin["z"])
    floor_r <- qnorm((1 + target)/2)
    ratio <- as.numeric(e)*sqrt(n)/scale
    out$below_local_threshold <- ratio < floor_r
    out$local_threshold <- unname(floor_r)
    if (ratio <= floor_r) {
      margin["t"] <- ratio
      out$joint <- "local feasibility uncertain"
    } else {
      boundary <- function(t) pnorm(t)+pnorm(2*ratio-t)-1-target
      lo <- margin["t"]
      margin["t"] <- if (boundary(lo) >= 0) lo else if (boundary(floor_r) <= 0)
        floor_r else uniroot(boundary, c(lo,floor_r),tol=1e-11)$root
    }
  }
  b <- max(0, as.numeric(e) - unname(margin["t"])*scale/sqrt(n))
  if (isTRUE(out$below_local_threshold)) b <- 0
  out$fit <- choose_fit(.mti_q(b))
  stopifnot(out$fit$closed_count >= k)
  out$pilot <- pilot
  out$influence_sd <- scale
  out$rho <- rho
  out$margin <- margin
  out$budget <- .mti_q(b)
  out$clipped_to_zero <- b == 0
  out$status <- "adjusted"
  if (!isTRUE(out$below_local_threshold))
    out$joint <- "pointwise asymptotic under stated assumptions"
  out
}

# Evaluate a returned closed hull under an atomless reference law.
# M(x) is E[Y 1(Y <= x)]. Accept functions of one scalar.
mti_evaluate <- function(fit, F, M, mu, content, epsilon) {
  stopifnot(!is.null(fit), is.function(F), is.function(M))
  if (identical(fit$method,"full support"))
    return(list(p=1, shift=0, mass=TRUE, balance=TRUE, joint=TRUE))
  l <- as.numeric(fit$lower)
  u <- as.numeric(fit$upper)
  p <- F(u) - F(l)
  stopifnot(is.finite(p), p > 0, p <= 1)
  shift <- (M(u) - M(l))/p - mu
  stopifnot(is.finite(shift))
  mass <- p >= as.numeric(.mti_scalar(content))
  balance <- abs(shift) <= as.numeric(.mti_scalar(epsilon))
  list(p=p, shift=shift, mass=mass, balance=balance, joint=mass && balance)
}
