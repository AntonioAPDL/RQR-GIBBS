# Smoke test of the article design

## Reconciliation

The current article has **108** distribution/design cells. The [November 15 table](../../../../../figures/data/mti_fixed_prior_20261115/simulation_cells.csv) has 72. The [November 22 publication configuration](../../../../../application/config/mti_skewness_publication_20261122.json) explicitly records 72 historical plus 36 added cases. The [expanded primary table](../../../../../figures/data/mti_skewness_extension_20261121/primary_cells.csv) has 324 rows for ECM, Young–Mathew and Wilks. The [combined comparison](../../../../../figures/data/mti_gibbs_skewness_20261122/combined_cells.csv) includes Gibbs as well, for 432 rows. These files correspond to the families loaded by [main.tex](../../../../../main.tex). The audit joins the tables by law, n, content, confidence and method. All overlapping attempt counts, returns, attainments and mean widths agree to a relative and absolute tolerance of 1e−11. The 1,000 attempts per archived method/cell are historical context. Our new results use fresh samples with 32 attempts per method/cell.

| Available deletions n−k | Original | Added | Total |
|---|---:|---:|---:|
| 0 | 24 | 12 | 36 |
| 2 | 16 | 8 | 24 |
| More than 2 | 32 | 16 | 48 |

Here k is the minimum simultaneous scan count at the specified c and .95 confidence. We verify both sides of the threshold with [exact arithmetic](../../stage2/scan_check.py). These counts constrain the new methods. The original ECM menu need not employ them. All six new methods must coincide when k equals n. The population mean requirement can still fail. That case is useful for checking the evaluation protocol but cannot distinguish fitted widths.

## Reproduction

From stage3, after installing the documented engine prerequisites, run

    bash engine/build.sh
    python smoke/run.py
    python smoke/range_law.py

Optional --keep /absolute/local/cache retains the large binary inputs, elapsed times, per-fit statuses, and a row-level CSV in a separate directory. Use --out to redirect small results. The default temporary directory disappears after the run. No private application data are needed.

The [manifest](manifest.json) lists versions of Python, NumPy, pandas, SciPy, R and gmp in order, followed by hashes of the article inputs and the row-level CSV. In [design.csv](design.csv), each array hash is SHA-256 over the C-order 32 by n matrix of little-endian 64-bit responses. NumPy default_rng receives SeedSequence([31071963,301,law_index,n,i]) with zero-based replicate i and one-based law index from the publication configuration. Only the 1,536 distinct law/size/replicate draws are independent sampling units under the simulated design. The same observations appear for every method, and again across the content levels applicable to their size. The experiment measures implementation behavior. It is neither a large validation study nor a replay of the historical RNG.

### Distribution checks

[laws.py](laws.py) reconstructs responses in units of known population SD after subtracting the known population mean. The first eight laws come from the [legacy configuration](../../../../../application/config/rqr_bayes_uq_validation_mti_ecm_independent_guarded_20260827.json) referenced by the [extension configuration](../../../../../application/config/mti_skewness_extension_20261121.json). The extension configuration admits four further laws without conditions. We use sampled uniforms and inverse CDFs instead of the original R streams. The earlier lognormal has log SD 1.25 and agrees with the severe Stage 2 law after population standardization. The added law uses 1.50. The lighter, bounded matched and contact checks in the focused experiment are separate. The exponential also overlaps in law, with independent streams.

The asymmetric Laplace uses left mass .1 and exponential rates .9 and .1. The two-piece normal uses scales 1 and 12 and respective half-axis masses 1/13 and 12/13. In SciPy the inverse Gaussian with mean one and shape .25 uses mu=4, scale=.25. The Lomax survival is (1+x)^−3.5 for x≥0. For raw variable X with mean m and SD s, standardized Y=(X−m)/s has partial first moment (M_X(m+sy)−m F_X(m+sy))/s. Evaluate content via the two directly computed omitted tails, then divide the partial first moment difference by content to recover population displacement. No secondary test sample is needed.

The [law checks](law_check.csv) compare analytic first moment differences with independent integration of the quantile functions on three interior windows per law, and verify both tail probabilities, mass and displacement on all 36 archived [population references](../../../../../figures/data/mti_skewness_extension_20261121/population_content_references.csv). Maximum absolute discrepancies were 2.91e−14 and 2.05e−8 respectively. The largest archive discrepancy concerns Gamma(.5,1) near its lower boundary. These comparisons check parameterizations and integration. They do not certify identical random number generation.

### Fitting and denominators

[fit.R](fit.R) calls the compiled backend on each sample. Every fit uses the simultaneous count. The scan is unrestricted in mean. Raw A and B use an absolute allowance of .10 in standardized units, respectively enforcing fractional and ordinary observed balance. Common A and B tighten the allowance using their own pilot and the common multiplier. Plugin A uses the estimated correlation. These are continuous-law diagnostics at a predeclared absolute budget. The displaced empirical mean always subtracts the sample mean. The population evaluator subtracts zero. The 3,456 unrestricted scans, 10,368 count-only calls and 6,912 adjusted fits had their expected statuses. Count-only calls cover both raw methods in every design and all three adjusted methods when k=n.

[run.py](run.py) checks each returned pair of sample endpoints at the actual supplied budget, independently using exact integer prefix sums including larger sizes for the ordinary requirement if necessary. At integer mass a qualifying whole block suffices for both algorithms. If no block qualifies, A takes the crossing hull, while B must meet ordinary balance. This test checks the optimization given a budget. It does not independently derive the floating-point margin.

In [cells.csv](cells.csv) counts have denominator attempts (32). The low and high columns count population mean misses on either side. Tight violation refers to the ordinary empirical mean at the fitted allowance, with a 1e−12 diagnostic comparison tolerance on exported means. Original violation refers to that mean at .10. The Python endpoint audit itself uses exact feasibility comparisons. Widths, omitted tails and available influence scales are averages or indicated quantiles among returned fits with those measures. Clip counts adjustments truncated to zero. The interval lo95 to hi95 is a pointwise equal-tail exact binomial interval for the joint rate. Paired differences subtract common A on the same rows. Their standard errors are sample standard deviations of paired differences divided by the square root of 32. A zero paired standard error can simply reflect a small sample. No multiple-comparison or cross-cell independence claim is made.

## Observations from the implementation check

All 20,736 returned pairs passed the exact optimization checks. Six method calls on each of 3,456 sample/design rows reused 1,536 independently seeded samples across content. The deployed engine and R loop took 14.27 seconds on one worker, including startup, data transfer and writing binary fit records. Total elapsed time was 20.75 seconds with Python generation, reference checks, enumeration, summaries and writes. The timers are machine-dependent and exclude compilation and the analytic range calculation below.

Joint success counts are given only for checking the pipeline. The rows are heterogeneous mixtures of laws and design points with shared observations. They are inappropriate for estimating a common success probability. For each method the denominator is the number of sample/design pairs in the indicated stratum.

| Panel | Available deletions | Pairs | Scan | Raw A | Raw B | Common A | Common B | Plugin A |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Original | None | 768 | 702 | 702 | 702 | 702 | 702 | 702 |
| Added | None | 384 | 320 | 320 | 320 | 320 | 320 | 320 |
| Original | Two | 512 | 443 | 449 | 449 | 488 | 489 | 488 |
| Added | Two | 256 | 183 | 199 | 199 | 236 | 236 | 236 |
| Original | More than two | 1,024 | 413 | 683 | 683 | 981 | 981 | 980 |
| Added | More than two | 512 | 19 | 250 | 250 | 460 | 461 | 458 |

When n−k equaled two, the common fractional rule clipped 116 of 768 budgets to zero. The ordinary common rule used the full range in 154 of 768 cases. In the larger-deletion stratum, the corresponding figures were 12 and 12 out of 1,536. Monitor the status of the returned interval, particularly when the integer count leaves little room for adjustment.

## Exact law for the forced range

Consider $n\ge 2$ iid observations from an atomless law with strictly increasing quantile Q on (0,1) and finite mean μ. An interval with endpoints among the observations and retaining all n is necessarily the sample range. Allowing extrapolation would change this conclusion.

Let u be the smallest of the n uniform probability ranks and p their span. Then the joint density of the two statistics at $0<p<1$ and $0<u<1-p$ is $n(n-1)p^{n-2}$. Indeed, choose the two distinct observations supplying the minimum and maximum in n(n−1) ways and require the others to lie inside their span. The change of variables from the two order statistics to minimum and span has Jacobian one. Put

$$
B(t)=\int_0^t (Q(v)-\mu)\,dv,\qquad d_p(u)=\{B(u+p)-B(u)\}/p.
$$

The population content of the reported range is p and its displacement is $d_p(u)$. Therefore the probability of simultaneous success is exactly

$$
n(n-1)\int_c^1 p^{n-2}\ell(p)\,dp,
\qquad \ell(p)=\operatorname{length}\{u\in[0,1-p]:|d_p(u)|\le e\}.
$$

At fixed p the displacement is continuous and strictly increasing, as follows by shifting the averaging window. For threshold t put $r_p(t)=0$ if $t\le d_p(0)$ and $r_p(t)=1-p$ if $t\ge d_p(1-p)$. Use the unique interior root otherwise. Then $\ell(p)=r_p(e)-r_p(-e)$. The conditional length failing below the band is $r_p(-e)$ and the length failing above is $1-p-r_p(e)$. Since the integral of the centered quantile vanishes, $B(0)=B(1)=0$, including for unbounded support. Set $\ell(1)=0$. For a fixed continuous law, both extreme retained averages move monotonically toward zero as p increases. For a given content c, all intervals of mass at least c automatically satisfy the mean requirement exactly when both extreme mass-c averages lie in the band. No claim of distribution-free protection for an unknown pair of extreme averages follows.

Run `python smoke/range_law.py` for [the numerical integrations](range.csv). The script splits at the two possible threshold changes in p and uses 50 bisection steps for interior roots. The mass-only check replaces $\ell(p)$ by $1-p$ and yields $1-c^n-n(1-c)c^{n-1}$. Independent controls use the standardized uniform law, for which $\ell(p)=\min(1-p,2e/\sqrt{12})$ and both pieces integrate directly. Total masses agreed within 1e−10 and the uniform controls within 1e−12. For the twelve laws the largest observed absolute discrepancy between 48- and 96-node Gauss–Legendre evaluations was below 1.64e−9, a numerical diagnostic rather than a certified error bound.

| n | c | Mass pass | Normal joint | Exponential joint | Lognormal 1.25 joint | Inverse Gaussian joint |
|---:|---:|---:|---:|---:|---:|---:|
| 50 | .90 | .96621 | .90462 | .79552 | .67513 | .62742 |
| 100 | .95 | .96292 | .96235 | .92925 | .86851 | .83731 |
| 500 | .99 | .96025 | .96025 | .96025 | .96025 | .96025 |

At e=.10 on the population-standardized scale, all twelve range fits fall short of .95 joint probability in the first design. Only the Gaussian, Student and two-piece normal laws exceed .95 in the second. In the third both extreme averages at .99 qualify for all twelve laws. These results depend on the laws and the chosen budget. For the first design, refining the studentization alone cannot change the performance of any procedure still forced to return that same range.
