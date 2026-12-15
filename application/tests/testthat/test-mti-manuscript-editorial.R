root <- normalizePath(if (file.exists("main.tex")) "." else "../../..")
editorial_main <- paste(readLines(file.path(root, "main.tex")), collapse = "\n")
editorial_flat <- function(x) gsub("[[:space:]]+", " ", x)
editorial_between <- function(text, first, last) {
  start <- regexpr(first, text, fixed = TRUE)[1]
  stopifnot(start > 0L)
  remainder <- substring(text, start + nchar(first))
  end <- regexpr(last, remainder, fixed = TRUE)[1]
  stopifnot(end > 0L)
  substring(remainder, 1L, end - 1L)
}

testthat::test_that("the introduction opens with tolerance and excludes motivating anecdotes", {
  intro <- editorial_between(editorial_main, "\\label{sec:introduction}",
    "\\section{Fixed-Content Interval Targets}")
  abstract <- editorial_between(editorial_main, "\\begin{abstract}", "\\end{abstract}")
  testthat::expect_true(startsWith(trimws(intro), "Let \\(D_n=(Y_1,\\ldots,Y_n)\\)"))
  testthat::expect_equal(sum(grepl("\\section{Introduction}", readLines(file.path(root, "main.tex")), fixed = TRUE)), 1L)
  opening <- gsub("\\\\ref\\{[^}]*\\}", "", paste(abstract, intro))
  testthat::expect_false(grepl("pharmaceutical|historical vignette|39[- ]observation|58[.,]7", opening, ignore.case = TRUE))
  testthat::expect_true(grepl("\\mathrm{Beta}(s-r,n+1-s+r)", intro, fixed = TRUE))
  testthat::expect_true(grepl("Dirichlet process (DP) prior", intro, fixed = TRUE))
  testthat::expect_true(grepl("\\ref{sec:pharma-application}", intro, fixed = TRUE))
  testthat::expect_true(grepl("\\section{Pharmaceutical", editorial_main, fixed = TRUE))
})

testthat::test_that("the MPI entry score keeps its population and fixed-ranking qualifications", {
  mpi <- editorial_between(editorial_main, "\\section{The Mean-Preserving Interval Target}",
    "\\section{Mean-Tilted Intervals}")
  score <- editorial_flat(substring(mpi, regexpr("write \\(I_{t,0}\\)", mpi, fixed = TRUE)[1]))
  for (text in c("S_F(y)=\\inf", "\\E[Y\\mid S_F(Y)]=\\mu", "population statements",
    "A fitted score need not have either property", "independent exchangeable calibration sample",
    "iid observations and continuous scores", "\\mathrm{Beta}(k,m+1-k)",
    "conditional on the training sample", "presupposes a fixed ranking",
    "Searching over tilts using the calibration observations can change that ranking")) {
    testthat::expect_true(grepl(text, score, fixed = TRUE), info = text)
  }
  testthat::expect_equal(lengths(regmatches(mpi, gregexpr("S_F(y)=\\inf", mpi, fixed = TRUE))), 1L)
})

testthat::test_that("placement identities and the shortest-window reference occur in their theory sections", {
  tilt <- editorial_between(editorial_main, "\\label{prop:mean-tilt}",
    "\\begin{proposition}[Global identification")
  testthat::expect_true(grepl("I_{c,\\delta}=[a_\\delta,b_\\delta]", tilt, fixed = TRUE))
  testthat::expect_true(grepl("\\mu-\\frac{c}{1-c}\\delta", tilt, fixed = TRUE))
  testthat::expect_true(grepl("\\mu-1.9\\sigma", tilt, fixed = TRUE))
  placement <- editorial_between(editorial_main, "\\label{thm:profiled-mean-tilt}",
    "Finite second moments make both endpoint tilt values finite")
  testthat::expect_true(grepl("M_c'(u)=\\frac{Q(u+c)-Q(u)}{c}=\\frac{W_c(u)}{c}>0", placement, fixed = TRUE))
  scan <- editorial_between(editorial_main, "\\paragraph{Uniform-scan reference.}",
    "The scan chooses a retained count")
  testthat::expect_true(grepl("\\citet{DiBucchianico2001}", scan, fixed = TRUE))
  testthat::expect_true(grepl("\\min_{1\\le i\\le n-k+1}", scan, fixed = TRUE))
})

testthat::test_that("cited works have unique keys and the corrected verified identities", {
  bib <- paste(readLines(file.path(root, "refs.bib")), collapse = "\n")
  headers <- regmatches(bib, gregexpr("@[[:alpha:]]+\\{[^,]+,", bib))[[1]]
  keys <- sub("^@[[:alpha:]]+\\{", "", sub(",$", "", headers))
  testthat::expect_false(anyDuplicated(keys) > 0L)
  for (key in c("ChoiPourmohamadSanso2025DPTolerance", "PourmohamadRichardsonSanso2026CalibratedBNP",
    "DiBucchianico2001", "Gupta2022Nested", "Hulsman2022Tolerance", "Liang2024")) {
    testthat::expect_equal(sum(keys == key), 1L)
    testthat::expect_true(grepl(key, editorial_main, fixed = TRUE))
  }
  testthat::expect_true(grepl("Choi, Seokjun", bib, fixed = TRUE))
  testthat::expect_false(grepl("Choi, Yuna", bib, fixed = TRUE))
  testthat::expect_true(grepl("10.1080/01621459.2026.2663588", bib, fixed = TRUE))
  testthat::expect_false(grepl("Conformal prediction after efficiency-oriented model selection", bib, fixed = TRUE))
})

testthat::test_that("the reader revision defines the model before candidate selection", {
  computation <- editorial_between(editorial_main,
    "\\section{Generalized-Posterior Computation}",
    "\\section{Calibrated MTI Tolerance Intervals}")
  tolerance <- editorial_between(editorial_main, "\\label{sec:mti-tolerance}",
    "\\section{Simulation Study}")
  for (text in c("F_x(y)=\\Pr(Y\\le y\\mid X=x)",
                 "an unpenalized empirical MPI estimator")) {
    testthat::expect_true(grepl(text, editorial_main, fixed = TRUE), info = text)
  }
  for (label in c("eq:mti-generalized-posterior", "eq:mti-augmented-posterior",
                  "eq:mti-root-conditionals", "eq:mti-scale-conditional")) {
    testthat::expect_true(grepl(paste0("\\label{", label, "}"), computation,
                               fixed = TRUE), info = label)
  }
  testthat::expect_true(grepl("c=q", computation, fixed = TRUE))
  testthat::expect_true(grepl("marginal\nslice-within-Gibbs", computation, fixed = TRUE))
  testthat::expect_lt(regexpr("eq:mti-dp-content", tolerance, fixed = TRUE)[1],
                      regexpr("Candidate Construction and Selection", tolerance,
                              fixed = TRUE)[1])
  for (text in c("\\alpha_0=1", "H=\\Normal(0,4^2)",
                 "N_n(I)", "atoms at observed values")) {
    testthat::expect_true(grepl(text, tolerance, fixed = TRUE), info = text)
  }
  construction <- editorial_between(tolerance,
    "\\begin{algorithmblock}{Calibrated MTI interval construction}",
    "\\end{algorithmblock}")
  testthat::expect_false(grepl("Gibbs", construction, fixed = TRUE))
  testthat::expect_true(grepl("For the Gibbs comparison", tolerance, fixed = TRUE))
  supplement <- paste(readLines(file.path(root, "rqr-gibbs-supplement.tex")),
                      collapse = "\n")
  testthat::expect_false(grepl("tab:supp-support-map", supplement, fixed = TRUE))
  testthat::expect_false(grepl("finite-panel|assurance|approximation layer|external target specification",
                              paste(editorial_main, supplement)))
  testthat::expect_true(grepl("conditional on development", supplement, fixed = TRUE))
})

testthat::test_that("formal results use propositions consistently with stable labels", {
  expected <- list(
    "main.tex" = c("prop:population-characterization", "thm:quantile-window",
      "prop:mean-tilt", "thm:profiled-mean-tilt"),
    "rqr-gibbs-supplement.tex" = c("thm:supp-quantile-window",
      "prop:supp-convex-order", "prop:supp-mean-tilt", "thm:supp-profiled-risk",
      "thm:supp-fractional-balance", "prop:supp-mti-posterior-proper",
      "prop:supp-dp-content-law")
  )
  for (file in names(expected)) {
    text <- paste(readLines(file.path(root, file)), collapse = "\n")
    for (obsolete in c("\\begin{theorem}", "\\end{theorem}",
                       "\\newtheorem{theorem}", "Theorem")) {
      testthat::expect_false(grepl(obsolete, text, fixed = TRUE), info = file)
    }
    statements <- regmatches(text, gregexpr(
      "(?s)\\\\begin\\{proposition\\}.*?\\\\end\\{proposition\\}",
      text, perl = TRUE))[[1]]
    testthat::expect_length(statements, length(expected[[file]]))
    for (i in seq_along(statements)) {
      testthat::expect_true(grepl(paste0("\\label{", expected[[file]][i], "}"),
                                  statements[i], fixed = TRUE))
    }
  }
  testthat::expect_true(grepl(
    "Propositions~\\ref{thm:quantile-window} and~\\ref{thm:profiled-mean-tilt}",
    editorial_main, fixed = TRUE))
})
