# Input contract: Rscript --vanilla bench/work.R variant outfile
# Run from stage3. A clean process per variant isolates peak memory.
args <- commandArgs(TRUE)
stopifnot(length(args)==2L)
variant <- match.arg(args[[1]],c("reference","fast"))
source("engine/mti.R")
RNGkind("Mersenne-Twister", "Inversion", "Rejection")
sha256 <- function(x) {
  path <- tempfile()
  on.exit(unlink(path))
  writeBin(serialize(x,NULL,version=2),path)
  substr(system2("sha256sum",path,stdout=TRUE),1,64)
}
hwm <- function() {
  rows <- readLines("/proc/self/status")
  as.numeric(strsplit(trimws(grep("^VmHWM:",rows,value=TRUE)), "[[:space:]]+")[[1]][2])/1024
}
# Match endpoints and membership, plus all reported frontier knots. Pilot
# adjustments are deliberately compared by the resulting membership here.
fields <- function(x,frontier=FALSE) {
  wanted <- c("lower","upper","closed_count")
  if (frontier) wanted <- c(wanted,"epsilon","start","tilt")
  stopifnot(all(wanted %in% names(x)))
  unname(vapply(x[wanted], as.character, ""))
}
summarize <- function(z, task) {
  if (task=="frontier") return(lapply(z,fields,TRUE))
  if (!is.null(z$fit))
    return(list(z$status,fields(z$fit),if(!is.null(z[["pilot"]])) fields(z[["pilot"]])))
  fields(z)
}
measure <- function(f, task) {
  # Reuse the same immutable input for all repetitions. A short unrecorded
  # call per API has already warmed the engine. Prime the calibration here.
  if (task %in% c("common","plugin","ordinary","tied")) {
    invisible(mti_count(length_x))
    invisible(mti_margin())
  }
  gc()
  tic <- proc.time()
  reps <- 1L
  its <- 0L
  repeat {
    for (i in seq_len(reps)) z <- f()
    its <- its + reps
    dt <- proc.time()-tic
    if (dt[["elapsed"]] >= .045 || its >= 4096L) break
    reps <- min(4096L - its, max(1L,ceiling(.055*its/max(.0005,dt[["elapsed"]]))-its))
  }
  list(z=z, reps=its,elapsed=unname(dt[3]),cpu=unname(dt[1]+dt[2]))
}
alloc <- function(f) {
  # Profile R allocations separately from timing. C++/GMP
  # allocations are not traced by this profiler.
  if (!capabilities("profmem")) return(rep(NA_real_,4))
  path <- tempfile()
  on.exit(unlink(path))
  Rprofmem(path,threshold=0)
  invisible(tryCatch(f(), finally=Rprofmem(NULL)))
  v <- grep("^[0-9]",readLines(path,warn=FALSE),value=TRUE)
  sizes <- as.numeric(sub(" .*","",v))
  c(length(sizes),sum(sizes)/2^20,sum(sizes>4096),sum(sizes[sizes>4096])/2^20)
}
choose_fn <- function(task,x,k,e) {
  ties <- round(x,1)
  stopifnot(anyDuplicated(ties)>0L)
  switch(task,
    fit = function() mti_fit(x,k,e,backend=variant),
    frontier = function() mti_frontier(x,k,backend=variant),
    tied = function() mti_infer(ties,e,backend=variant),
    cold = function() {mti_clear_cache();mti_infer(x,e,backend=variant)},
    common = function() mti_infer(x,e,backend=variant),
    ordinary = function() mti_infer(x,e,ordinary=TRUE,backend=variant),
    plugin = function() mti_infer(x,e,rule="plugin",backend=variant))
}
schedules <- c("fit","common","cold","ordinary","plugin","frontier","tied")
e <- .1*sqrt(expm1(1.25^2)*exp(1.25^2))
set.seed(31071963)
xx <- rlnorm(100,0,1.25)
for (task in schedules) for(i in 1:3) invisible(choose_fn(task,xx,98L,e)())
design <- data.frame(n=c(50,100,500,1000,2000,5000,20000),k=c(50,98,467,924,1835,4555,18200))
tasks <- expand.grid(rep=1:5,row=seq_len(nrow(design)),task=schedules,stringsAsFactors=FALSE)
# Upper benchmark is a scaling probe at a prescribed mass, without calibration.
tasks <- subset(tasks,row < 7 | task=="fit")
set.seed(31071963L+ifelse(variant=="fast",100L,200L))
tasks <- tasks[sample(nrow(tasks)),]
if (variant=="reference") tasks <- subset(tasks,row < 7)
for (m in seq_len(nrow(tasks))) {
  it <- tasks[m,]
  length_x <- design$n[it$row]
  k <- design$k[it$row]
  seed <- 31071963L + 270000000L + length_x*100L + it$rep
  set.seed(seed)
  x <- rlnorm(length_x,0,1.25)
  task <- it$task
  fn <- choose_fn(task,x,k,e)
  result <- measure(fn,task)
  hash <- sha256(summarize(result$z,task))
  # Record HWM before the final profile phase to avoid inflating timing RSS.
  out <- data.frame(backend=variant,n=length_x,k=k,task=task,rep=it$rep,
                    seed=seed,sha_input=sha256(x),sha_fit=hash,
                    elapsed_ms=1000*result$elapsed/result$reps,
                    cpu_ms=1000*result$cpu/result$reps,
                    calls=result$reps,window_s=result$elapsed,peak_mib=hwm())
  write.table(out,args[2],sep=",",row.names=FALSE,col.names=m==1,append=m>1)
  if(m %% 40 == 0L) cat(variant,m,"of",nrow(tasks),"completed\n")
}
# Profile one input per size and API. Restrict to moderate sizes for
# reference allocation tracing because large frontiers can produce huge logs.
for (n in c(100,500,1000,2000)) {
  k <- design$k[design$n==n]
  set.seed(31071963L + 270000000L + n*100L + 1L)
  x <- rlnorm(n,0,1.25)
  for (task in c("fit","common","frontier")) {
    fn <- choose_fn(task,x,k,e)
    invisible(mti_count(n));invisible(mti_margin())
    a <- alloc(fn)
    out <- data.frame(backend=variant,n=n,task=task,allocs=a[1],mib=a[2],large_allocs=a[3],large_mib=a[4])
    first <- n==100 && task=="fit"
    write.table(out,paste0(args[2],".alloc"),sep=",",row.names=FALSE,
                col.names=first,append=!first)
  }
}
