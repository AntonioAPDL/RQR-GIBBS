# Run Rscript --vanilla engine/example.R from stage3 after bash engine/build.sh.
source("engine/mti.R")
x <- (seq_len(500)/500)^2
p <- mti_prepare(x)
z <- mti_infer(p, "0.01", content="0.90", level="0.95")
stopifnot(z$status=="adjusted", z$k==467L, z$fit$first==22, z$fit$last==489)
w <- mti_weights(z$fit,length(x))
stopifnot(sum(w)==z$k)
cat("k",z$k,"ranks",z$fit$first,z$fit$last,
    "closed count",z$fit$closed_count,"fitted budget",as.numeric(z$budget),"\n")
# Under the illustrative population model X = U^2 with U uniform on (0,1).
truth <- mti_evaluate(z$fit,sqrt,function(x) x^1.5/3,1/3,"0.90","0.01")
print(truth)
b <- mti_infer(p,"0.01",ordinary=TRUE)
stopifnot(abs(b$fit$closed_shift)<=b$budget)
raw <- mti_batch(p,z$k,c("0","0.005","0.01"))
stopifnot(raw[[1]]$width>=raw[[2]]$width,raw[[2]]$width>=raw[[3]]$width)
stopifnot(mti_fit(p,z$k,tilt=0)$width==raw[[1]]$width)
f <- mti_fit(c("0","1","3","7"),"5/2",epsilon="1/4")
r <- mti_fit(c("0","1","3","7"),"5/2",epsilon="1/4",backend="reference")
stopifnot(f$lower==r$lower,f$upper==r$upper,f$start==r$start)
cat("Exact rational example",as.character(f$lower),as.character(f$upper),"\n")
