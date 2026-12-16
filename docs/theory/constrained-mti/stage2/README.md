# Stage 2 · Constrained mean-tilted intervals

Research record, 15 December 2026. Based on the [plan](../RESEARCH_PLAN.md) at 6c4b7a9 and the [Stage 1 dossier](../stage1/README.md). [Six-page summary source](MTI_Stage2.tex). No changes to the article, its application, the original model fits or their production schedule.

**Decision.** Proceed with an article about the constrained decision, the exact profile and the law after selection. Make the ordinary empirical filter a primary comparator. Use the exact count for finite-sample content and reserve the joint claim for a fixed law in the stated asymptotic regime. At nominal 95%, the lognormal diagnostic returned 89.45% joint success at n = 500 and 93.13% at n = 5,000. The selection proof survives. Reliable joint inference for highly skewed samples remains open without additional information.

## What was checked

| Question | Result and scope | Record |
|---|---|---|
| What does the unpenalized scalar loss identify? | All fixed-tilt minimizers, feasibility, atoms, boundary failures, population and scoring arguments | [Empirical proofs](empirical.md) |
| Does fractional fitting improve on ordinary filtering? | At distinct integer mass k the same width is attained by ordinary at-least-k fitting iff some admissible k- or (k+1)-block exists. The difference becomes visible at allowances of order 1/n. | [Exact checks](empirical.py) and [paired comparison](comparisons.md) |
| Can we reuse the data? | Yes under localization. Consistency, same-sample substitution, strict activity at both signs, lower bound at edges, stationary contact, common multiplier sharpness and a separate proposal for multiple optima | [Joint proofs](joint.md) |
| When is the sign of the active constraint insufficient? | At root-n allowances both sides enter. Includes the near-contact transition, the random-rank audit and an experimental two-sided margin | [Local analysis](local.md) |
| What if the sample SD determines the allowance? | An extra scale score is required. Positive association survives. A scale-only cap extends the lower guarantee under finite variance. | [Standardized theory](standardized.md) |
| Can we reduce conservatism? | Exact forward count recursion, DP gate, scan sharpness, bounded-support rank refinement and [18 paired comparisons](scan_pilot.csv) | [Scan audit](scan.md) |
| What failed for the lognormal? | The same observations affect the displacement and the estimated scale in adverse directions. Changing the optimizing block has little effect. | [Diagnostic design](diagnostic.md), [ordinary and skewness interventions](comparisons.md) |

### What the paper can claim

1. The population decision has a natural width frontier. Profile widths over fixed-tilt solutions. A single score for the optimal endpoints has a convex-level-set obstruction even within a smooth class. See the [construction](../stage1/empirical_prior.md) and [related scoring literature](https://arxiv.org/abs/1910.07912). A tilt-specific additive loss constant cannot be ignored when comparing minimized losses across tilts.
2. The count event controls content simultaneously over every candidate at one prespecified design. The same statement for the mean does not follow. Predeclare the allowance. Marginal lower bounds indexed by deterministic thresholds do not justify choosing the most favorable threshold after looking at the curve.
3. Distinguish the fractional tilt, ordinary shift on the selected observations, and shift in the population represented by the returned hull. The last requires a separate sampling calculation. For continuous iid data and zero allowance, a positive-width sample-endpoint interval will almost surely miss exact equality of population means.
4. Use the common adjustment as the main asymptotic reference and show the fitted-correlation sensitivity. Keep the skewness heuristic, rank penalty and scale-only clipping exploratory. The known-support refinement is a separate result for the bounded procedure. Its strongest gain was concentrated in one design.
5. Do not claim priority for prescribed-barycenter slices, ordinary shortest intervals, generic Gaussian constraint probabilities or classical scans. See the [empirical](../stage1/empirical_prior.md) and [asymptotic](../stage1/asymptotic_prior.md) literature audits. The new local phase calculations and sharper rank charge are proposed derivations. They have internal checks, no independent peer review and no established priority. The most delicate steps for external review are the conditional uniform phase, moving local windows, estimated clipping thresholds and inherited bounded directional tests.

### R reference

Use R with the gmp package. The examples run from this directory.

```r
source("mti.R")
x <- c(0,1,2,10)
mti_fit(x, 2, epsilon = "0.1")   # [1,10], tilt 0, ordinary shift 13/12
mti_fit(x, 2, tilt = 0)          # fixed attainable target
mti_ordinary(x, 2, "0.1")         # [0,10], full sample
mti_frontier(x, "3/2")          # exact change points in the fitted hull

set.seed(10)
y <- rexp(500)
mti_count(500, "0.9", "0.95")   # 467
fit <- mti_infer(y, allowance = .1)
fit[c("status","k","margin","influence_sd","joint")]
as.numeric(fit$fit$width)        # about 3.375831
mti_evaluate(fit$fit, pexp, function(x) 1-(1+x)*exp(-x), 1, .9, .1)
mti_infer(y, .1, ordinary = TRUE)
mti_infer(y, .1, rule = "plugin", units = "sd")
```

- Supply finite scalar data and mass in observation units, strictly above one through n. Numeric inputs denote their actual binary values. For intended rationals pass strings such as "3/2" or "0.1" (no exponent notation). Use small decimal strings for count probabilities to limit integer size. The loss fit and count gate use exact rational operations. Estimated scales, adjusted budgets and Gaussian integrals are numerical. Theorems assume negligible numerical error. Rounding output can invalidate a gate. Check the count again after changing endpoints.
- mti_fit returns exact gmp rationals. The start is zero-based in units of observations. At ties, fractional weights sit on equal atoms and every copy in the hull contributes to closed_count. A singleton uses coincident roots, reporting a width infimum if distinct roots are required. A full sample is the boundary case. mti_ordinary with at_least = FALSE returns NULL when no exact-count solution exists.
- mti_infer uses the same sorted observations for pilot and refit. Use content in [0.5,1) and confidence level in (0.5,1). Rules are content, common, plugin and local. The last is the experimental near-zero adjustment for absolute fractional fits. An empirical below_local_threshold flag is a warning about feasibility, never proof of impossibility. The ordinary option uses the ordinary mean for both passes. With units = "absolute", allowance is in response units. With "sd" or "clipped_sd" supply a fixed multiple of the unknown population SD. The latter caps the scale estimate at median plus or minus clip times n^(1/4) IQR. Prespecify clip. Constant data or degenerate capped scales need an absolute budget.
- A missing count returns the full line with its own status. A full-sample pilot, ties, zero budget input or unstable scale returns a count-only fit when the scale is defined. The status and joint fields describe which theoretical procedure ran. They do not test iid sampling, population uniqueness, moments or approximation quality. A selected full range can be narrower than the full support. It does not ensure mean equality for the population.
- This is a correctness reference for unpenalized scalar fits. It does not implement the separate Gaussian penalty, regression, Bayesian inference or a production simulation engine. The exact-arithmetic R loops and gmp object access can be expensive. The theoretical operation counts ignore bit complexity and copying. The Python experiments use floating-point selectors on continuous draws, checked independently on shared examples. For deliberate equality tests use rational arithmetic.

## Reproducibility

Verified on R 4.5.0, gmp 0.7.5, Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0 and pandas 2.2.3. Retain the parent directory structure because several scripts import earlier checks. The first group validates the algorithms. The second regenerates the development tables, with seeds inside each script. Some reuse the same observations. Never add their denominators as independent evidence.

```bash
python empirical.py --exact-only
python scan_check.py
dest=$(mktemp -d)
python fixtures.py "$dest"
Rscript --vanilla test_mti.R "$dest"

python empirical.py
python diagnostic.py
python ordinary.py
python skew.py
python standardized.py
python local.py
python scan_check.py --pilot | sed -n '/^n law allowance/,$p' | tr ' ' ',' > scan_pilot.csv
python check_tables.py
pdflatex -interaction=nonstopmode -halt-on-error MTI_Stage2.tex
```

The exact audit passed 8,512 sample/mass designs, 45,320 allocation checks and 74,932 band comparisons. The scan passed 6,027 exact comparisons plus direct path checks. The R tests passed 3,648 Python rational comparisons, 180 count cases, 15 Gaussian calibrations, 72 paired refits, 1,000 ordinary filter comparisons, boundary, tie, frontier, affine and local checks. Tests can detect implementation discrepancies. They cannot prove a distributional limit.

## Next decision before a confirmatory run

Keep the exact ordinary comparison, report both directions of mean failure and separate empirical filtering from population protection. Fix an interpretable allowance, law classes, minimum useful width saving and acceptable reliability tolerance. If small-sample joint protection is required, obtain credible support or tail assumptions and compare the corresponding honest procedures. If those assumptions are unavailable, retain the asymptotic qualification and publish the negative results. Revisit historical menus separately before replacing the archived ECM pathway. No data-dependent regime choice, production rerun or merge into main is implied.
