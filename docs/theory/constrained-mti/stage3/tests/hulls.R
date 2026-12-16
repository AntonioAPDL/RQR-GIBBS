# Run from stage3 as Rscript --vanilla tests/hulls.R <backend> <fixture.csv>
args <- commandArgs(TRUE)
backend <- match.arg(args[[1]], c("original","reference","fast"))
source(if (backend == "original") "../stage2/mti.R" else "engine/mti.R")
opt <- if (backend == "original") list() else list(backend=backend)
read_rational <- function(x) if (x=="Inf") Inf else if (grepl("/",x) || nchar(x)>14) x else as.numeric(x)
D <- read.csv(args[[2]], colClasses="character",check.names=FALSE)
Q <- gmp::as.bigq
fields <- c("lower","upper","width","tilt","start","closed_count","closed_shift","mass")
check_one <- function(f, row, sorted) {
  if (D$a[row]=="empty") {
    stopifnot(is.null(f))
    return()
  }
  obs <- vapply(f[fields],as.character,"")
  expected <- unlist(D[row,6:13],use.names=FALSE)
  if (!all(obs==expected)) {
    bad <- which(obs!=expected)
    stop(sprintf("%s expected %s, received %s",paste(fields[bad],collapse=", "),
                 paste(expected[bad],collapse=", "),paste(obs[bad],collapse=", ")))
  }
  stopifnot(isTRUE(f$singleton == (f$lower == f$upper)))
  if (backend != "original" && D$mode[row] %in% c("fixed","change","binary")) {
    w <- mti_weights(f,length(sorted))
    stopifnot(all(w>=0 & w<=1),sum(w)==f$mass,
              sum(w*sorted)==f$mass*(sum(sorted)/length(sorted)+f$tilt),
              min(sorted[w>0])==f$lower,max(sorted[w>0])==f$upper)
  }
}
for (design in split(seq_len(nrow(D)),D$id)) {
  r <- design[1L]
  v <- as.numeric(strsplit(D$x[r]," ",fixed=TRUE)[[1]])
  sorted <- Q(sort(v))
  m <- read_rational(D$m[r])
  p <- do.call(mti_frontier,c(list(v,m),opt))
  changes <- design[D$mode[design]=="change"]
  stopifnot(length(p)==length(changes))
  current <- 0L
  for (row in design) {
    mode <- D$mode[row]
    arg <- D$arg[row]
    tryCatch({
      if (mode %in% c("ordinary","exact")) {
        got <- do.call(mti_ordinary,c(list(v,m,read_rational(arg),mode=="ordinary"),opt))
      } else if (mode=="fixed") {
        got <- do.call(mti_fit,c(list(v,m,tilt=read_rational(arg)),opt))
      } else if (mode=="change") {
        current <- current+1L
        got <- p[[current]]
        stopifnot(as.character(got$epsilon)==arg)
      } else {
        if (mode=="binary") {
          e <- as.numeric(arg)
        } else {
          # Potentially very large integer thresholds are passed as exact strings.
          e <- if (arg=="Inf") Inf else arg
          j <- if (arg=="Inf") length(p) else sum(vapply(p,function(z) z$epsilon<=Q(arg),TRUE))
          check_one(p[[j]],row,sorted)
        }
        got <- do.call(mti_fit,c(list(v,m,e),opt))
      }
      check_one(got,row,sorted)
    },error=function(err) {
      stop(sprintf("backend %s at row %d, design %s, x=%s m=%s %s=%s\n%s",
                   backend,row,D$id[row],D$x[row],m,mode,arg,conditionMessage(err)),call.=FALSE)
    })
  }
}
cat(backend,"passed",nrow(D),"exact endpoint, change-point and block comparisons on",
    length(unique(D$id)),"designs\n")
