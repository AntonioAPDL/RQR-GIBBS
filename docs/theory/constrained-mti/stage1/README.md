# Constrained MTI theory and priority review

This directory is the stage 1 research record. It extends the manuscript at 150a7b7 and the earlier research design at 8107fa4. No article files, historical results, or full production runs were changed. For the 21-page report, compile [MTI_Stage1.tex](MTI_Stage1.tex) twice with pdflatex in this directory. All results labeled as derivations are research arguments awaiting review. The searches identify substantial direct precedents and do not certify priority.

## Reading order

| Question | Main argument | Supporting material |
|---|---|---|
| What does the original loss identify? | Pages 2–5 | [Empirical audit](empirical_prior.md) includes shadow geometry, fractional and weighted samples, score obstruction, penalized comparison |
| What happens after selection? | Pages 6–11 | [Asymptotic audit](asymptotic_prior.md) separates smooth optimization results from empirical first-order binding |
| Why do the count and posterior thresholds look similar? | Page 9 | [Scan derivation](scan_limit.md) including Gaussian precedents |
| Which distribution applies when the slope vanishes? | Page 16 | [Regime proofs](regimes.md) gives local processes, rank localization and a reproducible arcsine diagnostic |
| How narrow can honest intervals be? | Page 17 | [Limits and lower bounds](limits.md) includes the full small-allowance proof, counterexamples and a stronger bounded example |
| Is the Gaussian penalty compatible with direct fitting? | Pages 18–19 | [Rational solver](penalized.py) and [historical replay](mode_audit.py) |
| Which argument most needs a second proof? | Pages 12–15 | Conditional local spacings at a crossing chosen with the same data. Deterministic designs only. Review the core conditioning, bin averaging and tightness before citing it as settled. |

## Claims to keep separate

1. The unpenalized, scalar and distinct-sample algorithm profiles the width of **global fixed-tilt loss minimizers**. It differs from minimizing width subject to an ordinary sample mean bound. The two empirical displacements can differ at finite n. No statement extends automatically to regression, posterior means or equal tail probabilities.
2. For a known content target and confidence, a final closed-count gate protects mass simultaneously over included candidates. A fixed nonzero absolute displacement allowance additionally has **pointwise asymptotic** joint protection under Theorem 8. Theorem 8 requires a unique population optimum, consistent pilot, finite variance, iid continuous samples and the specified refit. It has no finite-n joint guarantee. The allowance must be fixed in response units. A sample-standardized budget requires accounting for scale estimation.
3. For strict activity the Gaussian orthant result is an equality. An active inequality at a smooth contact is a different regime. Adaptive selection across budgets requires simultaneous inference. For an unrestricted absolute mean requirement there are impossibility theorems. Earlier finite joint certificates with known physical bounds are in [the parent study](../MTI_Joint.tex).
4. Published geometry already includes the zero-tilt path and prescribed barycenter slices. Established methods give orthant probabilities for smooth active constraints. The proposed contribution should name the specific algorithm, nonregular selection arguments and limits. The zero-tilt geometric construction is not a priority claim.
5. The original fixed Gaussian root penalty permits a separate sorted solution. Its target mass is shifted. Conditional on a fixed selected target, an objective certificate does not validate the chosen menu or provide post-selection uncertainty.

## Reproduction

Use Python 3 with NumPy 2.3.5, SciPy 1.17.0 and pandas 2.2.3. The exact reference solvers need only the standard library. Run from this folder. Seeds and all constants are in the scripts. The parent scan implementation and revision scripts ship in this same branch.

    python check_stage.py
    python penalized.py
    python mode_audit.py
    python scan_limit.py
    python crossing.py
    python calibration.py
    pdflatex MTI_Stage1.tex
    pdflatex MTI_Stage1.tex

- [check_stage.py](check_stage.py) includes an exact solver, a direct dual bound and independent exhaustive search with boundary tests. The historical routine in revision/fractional.py is unchanged. For exact rational classification use this new implementation. The floating prototype can misclassify an equality by roundoff.
- [penalized.py](penalized.py) uses a separate sum-range scan and exact certificate. [mode_summary.csv](mode_summary.csv) and [mode_by_q.csv](mode_by_q.csv) summarize the archived winning targets only. Grid q is rounded to eight decimals after checking the discrepancy is below 1e-13. Other inputs are converted from their round-trip binary floating values to exact rational numbers. The gap8, gap6, gap4 columns count objective gaps above 1e-8, 1e-6, 1e-4. Endpoint6 and endpoint3 count maximum coordinate changes above 1e-6 and 1e-3. Eligibility reuses the old DP probability test. Historical samples overlap.
- [scan_limit.csv](scan_limit.csv) is numerical integration of a limit, distinct from the exact count. The rho rows are illustrative values. [crossing.csv](crossing.csv) gives the random-rank diagnostic. Probability of lag zero, the conditional width gain when positive, KS distances and correlations are diagnostics only. The scaled gain uses raw response units. No inference is claimed from a goodness-of-fit test. The finite-horizon ballot identity is also checked in check_stage.py.
- [calibration.csv](calibration.csv) uses 2,000 shared samples per law and size. The pilot correction estimates the variance from the original fit. The correlation correction uses a 101-node linear interpolation to approximate the theoretical threshold, appropriate here for numerical diagnostics only. Use root solving or a refining grid for asymptotic implementation. The common margin ignores correlation. An inward correction exceeding the budget triggers fractional MPI rather than nonreturn. The simulated .10 SD allowance is fixed in raw units under each law. The CSV reports mean widths in population SD units. B18, B25 and B44 are Beta(1,8), Beta(2,5) and Beta(4,4). EXP is unit exponential and LN is lognormal with log SD 1.25. The independent simulation on page 15 uses different seeds.
- Additional numerical checks are embedded in regimes.md and limits.md. The scripts create only small aggregate tables. Reproduction overwrites those summaries. Use fresh random streams for any confirmatory study.

The report source and five proof and priority notes are the canonical repository versions. Compiled PDFs follow the existing repository exclusion for LaTeX artifacts.
