# Constrained MTI revision study

The manuscript has not been edited. This branch records an article plan, proofs under development, and narrowly scoped numerical experiments. No production jobs were launched. The working paper is at 150a7b7, the previous research at 0dc4f49. The new report source is MTI_Revision_Plan.tex. For the supporting proofs of the earlier bounded methods see ../MTI_Joint.tex.

## Reproduction

Use Python with NumPy, SciPy, pandas and matplotlib. Tested on 2.3.5, 1.17.0, 2.2.3 and 3.10.8 respectively. Work from this folder. The parent supplies methods.py, scan.py and reserve.py. Run only the desired pilot. Each overwrites its own small summary tables. All random seeds are explicit.

    python test_revision.py
    python fractional.py
    python active.py
    python bound.py
    python finite.py
    python relative.py
    python draw.py
    pdflatex MTI_Revision_Plan.tex
    pdflatex MTI_Revision_Plan.tex

The raw article inputs are unnecessary for these checks. The earlier folder preserves the prior audit and code, alongside selected aggregate results. Its README gives setup for those scripts.

## Reading the experiments

All designs here use c=.90. B18, B25, B44 mean Beta(1,8), Beta(2,5), Beta(4,4). EXP is unit exponential and LN is lognormal with log SD 1.25. The finite study also includes 99% U[.02,.16] mixed with 1% U[.97,1]. Widths and mean absolute displacements are divided by the true population SD. The imposed absolute tolerance for each design uses its specified SD, never a sample estimate. The standardized scan does not use SD in fitting.

- fractional.csv uses 1,200 common draws per law and size. Each fit uses the 95% scan count. All are evaluated against the same .10 SD allowance. Inward uses a 1.645 standard error correction. MPI and loose use 0 and infinity as the training allowance. Negative adjusted allowances mean no answer. The fractional column records the share with positive interpolation weight among returned fits.
- active.csv uses 1,200 independent samples per cell with common data across the five variants and fixed whole-block searches. Raw uses z=t=0. Mass only uses z=normal .95 quantile and t=0. Bonf uses the .975 normal quantile twice, weighted uses .96 and .99, joint is an illustrative constant 1.93 twice. The latter targets no universal correlation and is distinct from the numerical optimum in oracle.csv. Width is conditional on return. All three success rates count no answer as failure. Do not compare across files as paired samples.
- oracle.csv assumes an interior lower active optimum. The influence variance and first-order width coefficients use integrations under the stated law. The optimized bivariate margins are population calculations only. Do not extrapolate them to a flat slope, vanishing allowance or transition point. The B44 row is deliberately excluded.
- finite.csv uses 600 common draws per cell. All width changes are relative to the parent Guard procedure. Content is the half-budget count-only comparator. Spread uses equal directional allocation, right uses .80 to the negative direction, tight uses scan confidence .96 and equal directions. Each uses a mean bracket from a three-stake product mixture. Anchor prior is a .25 atom at zero plus .25 each on Beta(1,s) for s in 2,20,200. Stakes 1,.65,.15 have weights .83,.12,.05. Hybrid uses .65 to the negative direction and reserves .30 per direction for a count alternative when n times the unit-scale allowance exceeds six. Hybrid was developed after looking at these samples. It is exploratory. Use fresh simulations before claiming improved performance. A tie in cell mean is assessed within 1e-7 SD. Width changes for individual draws use a 1e-10 threshold.
- bounds.csv gives a necessary upper boundary probability and expected width lower bound from limiting uniform contamination near 1. A zero is an uninformative bound. This is a uniform class statement for a fixed absolute allowance in raw units, held fixed under contamination. It does not hold with a different SD-dependent tolerance under each alternative.
- relative.csv treats the allowance as a fixed fraction of each law's own SD. Where no count qualifies, reps is zero and the reported confidence refers to the range.
- test_revision.py independently checks global loss minimization and the minimum feasible hull by linear programming and enumeration, checks one bivariate identity and reflection for the symmetric variant. Arithmetic is ordinary floating point except for the rational scan. These scripts are research experiments, not certified production code.

## Before commissioning full validation

1. Agree on endpoint decisions, error targets, application and feasible counts. Keep the old ECM and DP implementation frozen until replay.
2. Prove or quarantine every nonregular regime. Audit zero weights, near ties, stable prefix sums, certification rounding and model-based prior scaling. Provide an independent R implementation and test cases.
3. Recover the historical sample keys. Record manuscript and external package commits. Follow the repository instructions for builds. Start with a small paired replay and stop on discrepancies.
4. Lock candidates, seeds, error allocations, comparator conventions, performance endpoints and multiplicity families. Use an independent confirmatory stream. Require unique cell, replicate and method keys. Persist failure codes as outcomes.
5. Reconcile all outputs against the design manifest. Validate PDF and supplement references. No article results should be sourced from these development files.
