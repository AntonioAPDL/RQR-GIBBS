# Stage 3 focused diagnostic

## What repeated

We evaluated seven rules on the same 2,000 new samples per cell. All eight cells use content 90%, confidence 95% and a prespecified absolute allowance equal to one tenth of the **population** SD in that cell. The algorithm receives that absolute number. The exact count is 467 at n=500 and 4,555 at n=5,000. The same-sample common adjustment uses the pilot influence SD with divisor n and multiplier 1.69133746. See [all estimates](focused.csv) for exact pointwise 95% binomial Monte Carlo intervals and paired standard errors. These are development results.

| Law | n | Content % | Mean % | Joint % (95% interval) | Ordinary joint % | Oracle joint % |
|---|---:|---:|---:|---:|---:|---:|
| Lognormal | 500 | 99.25 | 89.25 | 88.70 (87.23–90.06) | 88.70 | 96.95 |
| | 5,000 | 99.50 | 93.10 | 92.60 (91.36–93.71) | 92.60 | 95.85 |
| Bounded skewness match | 500 | 99.15 | 86.90 | 86.50 (84.92–87.97) | 86.60 | 97.55 |
| | 5,000 | 99.35 | 93.35 | 92.75 (91.52–93.85) | 92.75 | 96.00 |
| Lighter lognormal | 500 | 98.75 | 93.60 | 92.55 (91.31–93.66) | 92.55 | 96.55 |
| | 5,000 | 99.50 | 94.85 | 94.40 (93.30–95.37) | 94.40 | 95.25 |
| Exponential | 500 | 98.90 | 95.10 | 94.20 (93.08–95.18) | 94.20 | 96.65 |
| | 5,000 | 99.30 | 94.75 | 94.35 (93.25–95.32) | 94.35 | 95.40 |

The first three probabilities are for the common fractional rule. Ordinary uses an ordinary mean filter in both passes. Oracle supplies the population influence SD at the constrained target, which is unavailable to an analyst. Each law has an active negative tilt. The lognormal laws use log mean zero and log SD 1.25 and .65. The bounded law conditions a lognormal on its standardized log response below 3.5 and chooses log SD by matching population skewness to the severe case. The exponential has unit rate. No law parameter or multiplier was refit from these results.

**Inference.** On the severe lognormal at n=500, all 215 mean failures were below the lower bound. Of 2,000 fractional refits, 138 required interpolation and 137 violated the tightened budget when measured on the observations actually retained. No closed empirical mean violated the original allowance. Enforcing ordinary balance increased average width by .00179 population SDs (paired SE .00015) and left joint success at 88.70%. The correlation-adjusted result was 88.50%. Replacing just the learned scale by its population value raised joint success by 8.25 percentage points (paired SE .635) and reduced average width by .535 SDs (SE .083). Heavy upper tails also affected width, with mean 6.402, median 4.021 and 99th percentile 38.354 SDs for the common fit.

The unrestricted shortest scan recorded zero joint successes in each of these eight active designs. This comparison isolates the price of ignoring the mean requirement. Zero observed successes do not imply zero population probability. The common adjustment reduced the observed frequency of mean violations relative to the raw constrained fits. Its remaining failures on both high-skew laws at both sizes warrant a separate study of studentization. A small paired SE measures simulation precision, not approximation bias. No simultaneous or uniform validity conclusion follows.

## Design and checks

- [model.py](model.py) implements independent Python integer comparisons for distinct observations at integer k. Exact binary values are aligned at the largest denominator, residuals use arbitrary-precision integers and feasibility compares the integer residual with the floor of an exact rational bound. A zero-straddling hull is used if no k-block qualifies. The ordinary search in that case enumerates containing blocks by the [containment theorem](../../stage2/empirical.md). Pilot moments, Gaussian roots and adjusted budgets use floating point. Fitted-correlation multipliers use Owen's T and a scalar root. The lengths and conditional shifts refer to the inclusive endpoint hull in the population.
- [run.py](run.py) first replays the first complete 100-draw batch per law and sample size from Stage 2, including its auxiliary generator. The [replay](replay.csv) checks both endpoints, width, content test, each directional mean test and clipping for five interventions. All 4,000 comparisons passed. For parity with the original study the plug-in uses the historical grid here. Switching to the direct root changed zero selected intervals in the subset. This check does not establish equality elsewhere.
- New inputs use NumPy PCG64 seeded by [31071963, 302, law ID, n, replicate], with replicate from 0 through 1,999 and IDs 1 to 4 in table order. Method, worker and batch do not enter. All 112,000 primary fits returned, with no numerical failures. Every mass was checked against its generating uniform ranks. A subset of 448 population means was checked by independent quadrature. Negating the first 32 severe samples per size recovered reflected endpoints and opposite empirical displacements across all seven rules. In the first 32 samples per cell the width was nonincreasing on the descriptive grid 0, .05, .10, .20, .30 and unrestricted in population SD units.
- A separate [contact smoke test](contact.csv) uses 32 samples per size at law ID 5 and the [Stage 2 polynomial quantile](../../stage2/local.py). Here c=.50 and the count comes from the scan. Gaps below the .204 contact allowance are 0, .30 times the negative quarter power of n and .10. The same sample supplies each gap. These small checks exercise the code near contact and cannot assess asymptotic rates.
- The [record hashes](records.csv) combine the 20 ordered chunk hashes within each law and size. The two-worker run took 17.78 seconds for sample generation, seven fits, population evaluation and writing 160 chunks on the preparation host. This excludes initialization, original-stream replay, contact checks and aggregation. In table order, summed worker seconds at n=500 and 5,000 were (1.688, 7.969), (1.515, 6.830), (1.411, 7.405), (1.639, 6.889). These are Python timings. Do not extrapolate them to the R API.

## Reading the results

The method codes scan, A, B, common_A, common_B, plugin_A and oracle_A denote the shortest k-span, unadjusted fractional and ordinary fits, common-adjustment refits, the fitted-correlation fractional refit and the population-scale fractional diagnostic. All use the exact design count. Columns adjusted_miss and empirical_miss count failures of the ordinary observed mean on the effective and original budget. The scan has no fitted constraint. The low and high fields are population mean failure counts. Width, shifts, effective budget and influence SD are in population SD units. Left and right are omitted population fractions. Differences and gain/loss counts are paired against common_A. All interval estimates for individual probabilities are equal-tailed Clopper–Pearson intervals without multiplicity adjustment. A failed numerical check aborts the run and precludes releasing partial tables.

## Reproduction

Run from stage3 with the Stage 2 Python dependencies and a writable scratch cache directory. No raw samples are committed. A resumable run verifies chunk hashes before reuse. With --restart-check the first and last chunks are recomputed serially, then deliberately truncated in a separate test location to exercise recovery. Use a separate --out directory for read-only comparisons.

    python pilot/run.py --cache /tmp/mti-pilot --jobs 2 --restart-check
    bash engine/build.sh
    python pilot/parity.py --engine ../stage2/mti.R
    python pilot/parity.py
    python pilot/parity.py --full

[parity.py](parity.py) and [parity.R](parity.R) transfer lossless little-endian binary64 inputs and compare exact observed endpoints and counts, clipping, pilot endpoints, closed membership and joint decisions. Continuous outputs are checked within 1e-9 in normalized units. The short run includes two replicates per law and size plus the first clipped case within the first 101 samples for each high-skew law at 500 if not already represented. It passed 126 fits with Stage 2 and Stage 3, including six clipped refits. The full option reruns all seven estimators independently from the fresh seed map in both languages. For parallel use, run once per --key LN, Matched, LNlight and EXP with --full. No samples are retained by this comparison.

**Validation record.** Independent one-worker and two-worker runs produced byte-identical output tables, including the chunk hash ledger. The first and last chunks reproduced serially and recovered after deliberate test corruption. All four full-run shards reported 28,000 matched R decisions each. Across 112,000 method fits the count of clipped adjusted A and B refits was 833. The largest reported discrepancy across the floating quantities checked was below 8e-15. The parity scripts also expose a separate frozen-budget comparison for common A/B, plug-in A and oracle A to isolate any future rounding disagreement. Agreement over the tested draws gives no guarantee for ties, threshold equalities, extreme scales, other allowance rules or new laws.
