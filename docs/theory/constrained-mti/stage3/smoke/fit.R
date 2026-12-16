# Run via smoke/run.py from stage3 after building the engine.
source("engine/mti.R")
args <- commandArgs(trailingOnly=TRUE)
run <- function(path) {
  cells <- read.csv(file.path(path, "design.csv"), colClasses="character")
  input <- file(file.path(path, "samples.bin"), "rb")
  on.exit(close(input), add=TRUE)
  result <- file(file.path(path, "response.bin"),"wb")
  on.exit(close(result), add=TRUE)
  elapsed <- numeric(nrow(cells))
  meta <- budgets <- list()
  id <- 0L
  for (j in seq_len(nrow(cells))) {
    t0 <- proc.time()[["elapsed"]]
    cell <- cells[j,]
    n <- as.integer(cell$n)
    k <- as.integer(cell$k)
    nr <- as.integer(cell$draws)
    stopifnot(mti_count(n,cell$content,cell$tolerance_confidence)==k)
    for (i in seq_len(nr)) {
      x <- readBin(input,"double",n=n, endian="little")
      stopifnot(length(x)==n)
      y <- mti_prepare(x)
      for (m in c("scan","raw_A","raw_B","common_A","common_B","plugin_A")) {
        id <- id+1L
        record <- tryCatch({
          if (m=="scan") {
            a <- list(fit=mti_fit(y,k,epsilon=Inf),budget=Inf,status="shortest")
          } else {
            rule <- if (startsWith(m,"raw")) "content" else sub("_.*","",m)
            a <- mti_infer(y, .1, content=cell$content,level=cell$tolerance_confidence,
                           rule=rule,ordinary=endsWith(m,"_B"))
          }
          f <- a$fit
          list(status=a$status,budget=as.character(a$budget),values=c(as.numeric(f$lower),as.numeric(f$upper),
            as.numeric(f$tilt),f$closed_count,as.numeric(f$closed_shift),as.numeric(a$budget),
            as.numeric(isTRUE(a$clipped_to_zero)),if(is.null(a$influence_sd)) NA_real_ else a$influence_sd))
        }, error=function(e) list(status=paste("ERROR",conditionMessage(e)),budget="NA",values=rep(NA_real_,8)))
        stopifnot(length(record$values)==8L)
        meta[[id]] <- record$status
        budgets[[id]] <- record$budget
        writeBin(as.double(record$values),result,endian="little")
      }
    }
    elapsed[j] <- proc.time()[["elapsed"]]-t0
  }
  stopifnot(length(readBin(input,"double",n=1L))==0L)
  writeLines(unlist(budgets),file.path(path,"budgets.txt"))
  writeLines(unlist(meta),file.path(path,"status.txt"))
  writeLines(as.character(elapsed),file.path(path,"elapsed.txt"))
  writeLines(c(R.version.string,as.character(packageVersion("gmp"))),file.path(path,"r-version.txt"))
}
run(args[1])
