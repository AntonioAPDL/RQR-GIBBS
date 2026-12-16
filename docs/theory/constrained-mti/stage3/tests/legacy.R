# Evaluate every Stage 2 assertion in its own environment. The test resolves
# the four model calls to the specified backend, with all constants unchanged.
args <- commandArgs(TRUE)
backend <- match.arg(args[[2]],c("fast","reference"))
source("engine/mti.R")
expr <- parse(file="../stage2/test_mti.R")
stopifnot(identical(expr[[1]],quote(source("mti.R"))))
tester <- new.env(parent=.GlobalEnv)
for (name in c("mti_fit","mti_frontier","mti_ordinary","mti_infer")) {
  tester[[name]] <- local({
    f <- get(name, envir=.GlobalEnv)
    function(...) f(...,backend=backend)
  })
}
cat("Stage 2 suite with", backend, "backend\n")
invisible(eval(expr[-1L],envir=tester))
