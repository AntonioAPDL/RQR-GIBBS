# Run from stage3. Seconds per call on this host, including object allocation.
source("../stage2/mti.R")
set.seed(31291)
bench <- function(expr, reps) {
  f <- substitute(expr)
  env <- parent.frame()
  invisible(eval(f, env))
  median(replicate(3, system.time(for (i in seq_len(reps)) eval(f,env))[["elapsed"]]/reps))
}
for (n in c(100L,500L,2000L,5000L)) {
  x <- rlnorm(n,0,1.25)
  k <- mti_count(n)
  reps <- if (n<=500) 5 else 1
  times <- c(count=bench(mti_count(n),reps),fit=bench(mti_fit(x,k,.4),reps),
             infer=bench(mti_infer(x,.4),reps),profile=bench(mti_frontier(x,k),1))
  print(c(n=n,k=k,times))
}
for (scale in c(1,1e-180,1e170)) {
  x <- (1:500/500)^2 * scale
  a <- mti_infer(x,.01*scale)
  print(list(scale=scale,status=a$status))
}
print(sessionInfo())
