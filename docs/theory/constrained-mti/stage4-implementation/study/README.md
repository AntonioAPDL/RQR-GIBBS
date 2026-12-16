# Paired development study

Read the [frozen protocol](protocol.md) first. [Results](cells.csv) · [Differences from raw](raw_cost.csv) · [Other paired contrasts](paired.csv) · [Empirical curve](profile.csv) · [Multiplier floor](floor.csv) · [Budget clips](clipping.csv) · [Run hashes](runs.csv).

## Sampling and interpretation

Draw iid univariate samples. For a fitted closed interval I the population quantities are $p=P(X\in I)$ and $D=E(X\mid X\in I)-EX$. A success requires both $p\ge .90$ and $|D|\le e$. We set the target confidence to .95. In the simulation design, $e=\eta\sigma$ is converted to response units before fitting. The primary choice is $\eta=.10$. The estimator receives the absolute e. It cannot use the simulation ratio to infer the population SD. Changing to a data-dependent standardized allowance would require [different theory](../../stage2/standardized.md).

[run.py](run.py) and the [Stage 3 definitions](../../stage3/pilot/model.py) specify the full generators. In law order, LN is $\exp(1.25Z)$ for standard normal Z, Matched is $\exp(h Z)$ conditional on $Z<3.5$ with h solving equality of population skewness with LN, LNlight is $\exp(.65Z)$ and EXP is unit exponential. Paired outcomes use identical primary observations. Keys are [31071963, stream, one-based law index, n, zero-based replication]. NumPy default_rng generates the primary uniforms, suffix 1 generates a bootstrap seed, suffix 2 generates an independent reference sample of size 4n. Reference sizes use nested prefixes. Sorted uniforms are used only for accurate evaluation against known population CDFs. Original rows hashed in runs.csv include the unsorted primary and the full auxiliary observations.

| Stream | Purpose | Samples per law and n | Extra evaluations |
|---|---|---:|---|
| 411 | Screen | 500 | First 100 also use 1,999 roots |
| 412 | Fresh development replication | 2,000 | First 100 also use 1,999 roots. First 500 also fit at .05 and .20 on the same draws |

Both sizes, 500 and 5,000, occur under every law. The main runs produced 84,800 and 496,800 method evaluations respectively. All returned finite intervals. An assertion or numerical failure stops the analysis with a recoverable key. These panels have no discarded attempts, no full-line returns and no failed cases. The counts include dependent evaluations. Only the primary samples are independent within a cell.

## Decisions

The exact scan count is 467 or 4,555. Integer comparisons determine the optimal endpoints at the supplied floating budget. Statistical calculations such as score moments and population integrals use floating point. See [main.py](main.py) and [the R interface](../parity/README.md).

| Method | What changes |
|---|---|
| raw, zero | Minimum-width fractional hull at e or at zero. Both are evaluated against e. |
| common, ordinary | Pilot at e and refit at $(e-t_0\widehat v/\sqrt n)_+$. The first uses fractional weights. The second checks the empirical mean of all closed members in both fits. |
| plugin, empirical | Plug in estimated Gaussian correlation, or substitute nominal c for empirical closed mass in the score variance identity. At empirical mass the same-sample identity is checked on every pilot. |
| boot, largeB | Replace the common multiplier by the larger of that multiplier and the centered pilot-score bootstrap quantile. Use 399 or 1,999 resamples. |
| scan, range | Shortest interval containing k observations regardless of tilt, or the full sample range. |
| oracle, upper | True influence SD at the population optimum (primary allowance only), or true response SD used as an upper scale. |
| anchor, low, high | Supply the global variance while estimating conditional variance in the pilot. Scale the supplied SD by 1, .9 or 1.1. |
| ref_half, ref_same, ref_four | Supply variance estimated with divisor m from m = n/2, n or 4n additional independent observations. |
| pool_half, pool_same, pool_four | Use the same extra observations in the whole common fit, including a new count for n+m. Requires exchangeable raw observations. |
| drift | As ref_same, with reference observations capped at the true 99th percentile. This deliberately changes the upper tail. |

For the variance substitution, truncate a negative radicand to zero before taking its square root. This leaves **all** the original allowance intact. By contrast, clipping a negative fitted budget to zero asks for fractional mean balance. None of these rules uses population moments in the data-only pilot. Population quantities for the diagnostic methods enter explicitly after that pilot.

The [C++ kernel](kernel.cpp) centers sorted oriented scores, rescales them for arithmetic stability, and samples by SplitMix64 with multiply-high and rejection. The seed uses two 31-bit words. It computes the studentized mean with divisor n, recomputing small sums of squares in extended precision. A zero resample SD gives a positive infinite root. An infinite chosen multiplier uses budget zero. The rank is $\lceil (B+1)\gamma/\Phi(z)\rceil$, equal to 382 at B=399. The 1,999 run reuses the entire 399 prefix. A positive pilot SD is required here. See the [wrapper](../parity/mti4.R) for input and fallback statuses.

## Reading the ledgers

- **cells.csv.** Every row identifies stream, law, n, allowance ratio and method. total_n includes any reference records, with exact known parameters treated separately. k uses the fitted sample size. mass and meanpass are the two success probabilities. joint is the intersection. lo and hi are equal-tailed 95% Clopper–Pearson limits for joint, pointwise only. below and above count signed mean failures. Width, D, absolute D and absolute closed empirical displacement (emp) are in population SD units. left and right average omitted population probabilities. range counts full fitted samples. negative counts negative radicands. clip includes structural zeros. violations counts closed empirical displacements outside the internal fitted budget for methods with that budget. Fractional weighting can satisfy its own constraint with a closed violation.
- **Paired comparisons.** The direction is method minus common in cells.csv, method minus raw in raw_cost.csv and first minus second in paired.csv. Use the same prefix for both sides. For differences $d_i$ of joint indicators or widths report the average and sample SD divided by $\sqrt N$ as dJ, seJ or dW, seW. Gains and losses are opposite discordances. median_ratio is the median paired width ratio. switched compares rank indices and is meaningful only on the same fitted sample. Ranks across pooled and unpooled fits are incomparable. The p99 estimate at 500 draws depends on about five upper observations and at 100 on about one.
- **profile.csv.** The zero hull plus all changes at tied absolute thresholds through e are enumerated together. any gives the fraction of draws admitting a successful fitted choice somewhere on that curve. lost subtracts boot success. reverse detects at least one failure followed by a success as budget increases. best_if_exists is the average of the narrowest successful width conditional on existence. This diagnostic sees the population law. floor is the fraction hitting the minimum multiplier. inf counts infinite roots, including nested draws where used. tmedian and t90 summarize applied multipliers.
- **floor.csv and clipping.csv.** [cost.py](cost.py) reconstructs affected pilots and subtracts an unfloored bootstrap from the floored fit. The minimum multiplier bound applied on 927 of 16,000 primary stream-412 draws, changed 570 endpoint pairs and gained five successes with no losses. It never applied to the two most skewed laws at n=500. [clipping.py](clipping.py) partitions the boot minus common effect by zero budget under both, newly under boot, or neither. Contributions divide by all 2,000 draws. Conditional averages are blank for empty subsets. These explanations use the realized samples.
- **Nested simulation error.** In stream 412, changing B from 399 to 1,999 changed 416 of 800 endpoint pairs, with four gains and two losses in joint success. This is an endpoint sensitivity check. Eight small subsets cannot establish equivalence. The analytic fixed-B limits also differ.
- **switch.csv.** [Exploratory stream 416](switch.py) reverts to common when the bootstrap budget clips to zero. It uses 2,000 fresh samples of size 500 per primary law plus a .01 mixture of $N(12,1)$ with $N(0,1)$, reusing draws at three allowances. For the two most skewed primary laws another 1,000 samples each at 5,000 use .10 only. There are 12,000 primary samples and 32,000 sample–allowance pairs. Differences use modified minus bootstrap. Despite savings at .10, the .05 results rule out recommending this shortcut across budgets.
- **hidden.csv and one_bump.csv.** Stream 414 samples from conditional laws with zero remote draws in [two upper-tail sequences](hidden.py), or exactly one in the [lower-tail example](one_bump.py). Each case has 2,000 conditional samples per n. contribution multiplies the probability of that stratum by its conditional failure rate. The lower endpoint uses one minus the upper 97.5% binomial limit for conditional success. This estimates a component of the unconditional failure probability. See the [sequence theory](../theory/mixtures.md) for parameterizations and normalization.

## Reproduction and computational cost

From the parent directory use the [full script](../reproduce.sh) or run these commands for just the paired ledgers. Use only locally generated, trusted caches. Pickle is an executable format. To restart after interruption use the same cache and code.

    bash study/build.sh
    python study/run.py test
    tmp=$(mktemp -d)
    python study/run.py 411 --jobs 4 --cache "$tmp/cache"
    python study/run.py 412 --jobs 5 --cache "$tmp/cache"
    python study/summarize.py "$tmp/cache" --out "$tmp/study"
    python study/clipping.py "$tmp/cache" "$tmp/study"
    python study/cost.py "$tmp/cache" "$tmp/study"
    python study/benchmark.py

The run test compares serial and parallel hashes, recovers missing and corrupted chunks, ignores partial writes and refuses a stale manifest. The original paired engines took 21.31 and 74.29 wall seconds respectively, excluding imports and separate summaries. The private cache occupied about 150 MiB. The [serial benchmark](benchmark.py) rotates method order on 32 screen samples of the severe lognormal after warm-up. Median times in milliseconds include sorting, preparation, and fitting, with the count cached. They exclude population evaluation and data generation. Peak process RSS including the Python runtime was 118,060 KiB. Timings vary with load and hardware.

| n | Raw | Common | B=399 | B=1,999 | Anchor | Reference m=n/2, n, 4n | Pool m=n/2, n, 4n |
|---:|---:|---:|---:|---:|---:|---|---|
| 500 | .237 | .243 | .631 | 1.881 | .243 | .237, .243, .245 | .345, .451, 1.119 |
| 5,000 | 3.061 | 2.606 | 5.870 | 18.018 | 2.619 | 2.513, 2.494, 2.614 | 3.684, 5.028, 12.839 |

Small timing differences among the inexpensive fits can reverse with execution order. No performance ranking follows for those methods.
