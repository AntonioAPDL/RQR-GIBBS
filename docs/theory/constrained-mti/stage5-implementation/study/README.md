# Learning and evaluating the allocation of width

[Return to the research record](../README.md) · [Selection protocol](protocol.md) · [Policy probabilities](rules.csv) · [Deployment in R](../parity/README.md)

## Design

Each record describes one entire iid dataset. LN uses exp(1.25 Z), with Z standard normal. Matched uses exp(h Z) conditional on Z < 3.5, with h solving the skewness equation in the [generators](../../stage3/pilot/model.py). These are two fixed experiments. A simulation label identifies which law's reliability and cost constraint to update. The selector never takes a law index. Allowing an arbitrary use of the supplied numerical e could disclose information about the generating scale. The three features instead use the fitted widths, a zero-budget flag and normalized scores. [Scale and reflection checks](../parity/README.md) exercise this restriction.

| Stream | Independent datasets per law | Role |
|---|---:|---|
| 501 | 1,000 | Timed screen, menu decision, forward precision calculation |
| 502 | 10,000 | Pooled feature thresholds and empirical policy optimization |
| 503 | 5,000 | Selection, fixed-comparison dual prices |
| 504 | 20,000 | Untouched at policy lock, used for evaluation and retrospective diagnostics |

Streams 505–507 are described separately in [stress](../stress/README.md), [overlap](../overlap/README.md) and [continuum](../continuum/README.md). No independent experiment is counted twice in an uncertainty calculation. All methods use the same observations within a replication. The random keys and pilot performance are in [the design record](protocol.md). For reference the three-worker loaders in a clean concurrent replay took 1.11, 9.50, 5.30 and 18.45 seconds, respectively. Peak child RSS on stream 504 was 87,628 KiB. These are generation times and a single-child memory measure, excluding imports and the other programs. There were no unresolved failed simulation keys.

## Actions and observable groups

The [menu code](menu.py) computes the bootstrap score and all actions before receiving any population labels. The [loader](loader.py) scores the resulting hulls by population CDF and partial moment differences. Closed counts drive the content event. Let U be the common allowance, L the lower allowance and B the unprojected bootstrap allowance. All are floored at zero. Bootstrap uses the maximum of the common multiplier and the empirical upper quantile, so B ≤ U. Let P = max(L,B).

| Code | Allowance or rule |
|---|---|
| common, midC, project, midL, lower | U, (U+P)/2, P, (P+L)/2, L |
| grid1 through grid7 | L + j(U−L)/8 for j = 1,…,7 |
| raw, boot, zero | e, B, 0 |

Every row is fitted on the same data at the original k. Each budget is a **constraint on the fitted fractional displacement**, not a target value for the displacement. Population success always uses the original e. On the primary draws L was zero on 99.99% of LN samples and all Matched samples. Projecting B up to L changed no endpoint. The common action was strictly wider than raw on 99.84% and 99.965%, respectively. Thus restricting the outer edge dominates the observed cost of the guard at this design.

Read group codes as three bits, keeping leading zeros. The first indicates a price (width at L minus width at U, divided by width at U) above .6228297023754852. The second indicates B = 0. The last indicates normalized maximum absolute centered score above .5993941985665675. Equalities go to the low side for price and leverage. A split with a child below 100 observations in either training law is suppressed. A prefix thus represents every descendant. The [deployment file](locked.json) expands each rule over all eight cells. The following probabilities are rounded.

| C group | Allocation |
|---|---|
| 00 | .621588 common, .378412 midL |
| 010, 011, 11 | common |
| 100 | .894595 lower, .105405 midL |
| 101 | midC |

Specifying all rows does not justify deployment at new sample sizes. Even when the two limiting widths coincide, the frequency of a group can change sharply at moderate n.

## Optimization and tests

For each law, group and action form the sample mean of the success indicator times the group indicator, and likewise for standardized width. These are **unconditional** contributions. Each row of the policy is a probability vector. Minimize a common upper bound on mean widths while requiring each law's mean success to reach the training target. [Proof and dual](../theory/README.md) · [Implementation](fit.py).

| Family | Grouping | Actions | Training cost at .97 | Frozen target |
|---|---|---|---:|---|
| A | One group | Five | 12.619 | .96 |
| B | Price | Five | 12.418 | Passed at .97, lost to C |
| C | Price, clipping and leverage | Five | 10.681 | .97 |
| D | One group | Twelve | 11.481 | .96 |
| E | Same groups as C | Twelve | 10.302 | .97 |
| U | One group | Raw, common, boot and zero | 12.863 | .96 |

At training target .97, adding price alone reduced the empirical objective by .201 SD. The other two variables together reduced it a further 1.737 SD. These are optimized training differences. They cannot identify which particular variable causes out-of-sample improvement. Across all 30 LPs, the largest printed primal-dual gap, feasibility residual and complementary slackness residual were below 3e−14. The fallback objective reported in the max rows is a probability. No fallback was used. The .96 variant of C narrowly missed validation because its LN lower limit was .949416. No validation exception was made.

Conditional on the fitted policies, the independent success contributions lie in [0,1] after integrating out the action draw. For any real t, convexity gives E exp(tY) ≤ 1−p+p exp(t) at mean p. Chernoff optimization yields an exponential bound with Bernoulli relative entropy. Invert it to obtain a one-sided simulation limit. For 48 validation tests the tail level was .05/48. Only eligible candidates competed on worst mean width. There are more adaptive candidates than fixed candidates. The best possible one-cell randomization on the same actions supplies a stronger benchmark than the selected A alone.

The primary .05 evaluation error allocation used .01 for ten separate lower success bounds, .02 for the conservative calculation and .02 for [paired efficiency bounds](../dual/README.md). The conservative method encloses the inputs of the fixed-mixture problem with favorable bounds. Against twelve actions it gave −.412 SD at matched reliability, so that method alone is inconclusive. The preselected paired bound was positive (+.585 SD rounded to nearest). The [continuous comparison](../continuum/README.md) uses a new stream and its own error allocation. Its relaxed matched lower bound can exceed the finite-menu lower bound because sample sizes and precision differ. The true advantage cannot increase when competitors are added.

## Paired interpretation and sensitivity

C versus A on stream 504, with **approximate individual 95% Monte Carlo intervals** from independent paired sample differences. These intervals are descriptive and carry no familywise protection. Negative widths favor C. A and C differ in achieved reliability.

| Law | Joint change (percentage points) | Mean width change (SD) | Width change with each action capped at 20 SD |
|---|---:|---:|---:|
| LN | −.416 [−.597, −.235] | −1.021 [−1.060, −.981] | −.999 |
| Matched | +1.125 [+.888, +1.362] | −1.629 [−1.677, −1.581] | −1.629 |

The largest individual LN action exceeded 168 SD. Deleting any one draw changed either estimated width contrast by less than .001 SD. Capping each action at 10 SD shrank the differences to −.447 and −.559, so large widths contribute materially. This capped loss is a different objective. The main expected-width bounds use analytic tail control. See [full sensitivity table](sensitivity.csv).

A separate [reassignment diagnostic](mechanism.csv) pairs each dataset with every other dataset's row probabilities within law. If A is the matrix of realized outcomes, p the matrix of row probabilities and N the number of draws, the mean uses each row's dot product with (N times the mean probability vector minus its own vector)/(N−1). This is an off-diagonal U-statistic. Compared with reassignment, C gained 3.54 and 6.69 percentage points and reduced costs by .116 and .203 SD. The main effect was on success. The same diagnostic reports the empirical fixed optimum for each law separately.

## Data guide

- [Screen](screen.csv), [validation and dual diagnostics](validation.csv), [candidate policies](variants.json) and [achieved rates](achieved.csv) retain all variants, including the fallback and variants that missed validation. The column worst is validation cost. Fit columns and LP diagnostics use training data.
- [Results](results.csv) report unconditional means, Monte Carlo SEs, weighted deployment quantiles, clip (chosen allowance equals zero), mass (probability of passing the mass test), below and above (signed population displacement failures), empfail (closed empirical displacement violates the internal allowance), and a single independent policy draw per sample as a check. Mass and mean failures can overlap. The [scientific empirical check](mechanism.csv) uses e instead of the chosen b.
- [Contrasts](contrasts.csv) and [cell summaries](cells.csv) use the row difference first minus second, with common as reference in the cell table. Gain and loss are discordance probabilities under conditionally independent final action draws. SEs use the integrated differences. The dmass and dmean columns compare the two component pass rates separately.
- [Oracle results](profile.csv) include mean menu size, shortest cost, existence, optimal cost at .95, two limits for each and guard activity. The auxiliary .05 family spends .05/50 per item on ten law-menu combinations, each with two exact binomial tails on existence, one two-sided DKW band on extended increments and two bounded-mean limits on the shortest cost. The quantile integrals use the shifted band. No smooth approximation at feasibility or a tie is required.
- [Frontier points](frontier.csv) supply the individual-law plots. [Two-law envelopes](envelope.csv) give optimal fixed weights, cost, LP diagnostics, empirical gap and conservative lower limit. The additional [feasibility check](feasible.csv) uses ten one-sided limits in its own .05 family. L and zero separately exceeded the upper limits for both C and E in both laws. This supplementary check addresses whether matching is feasible. None of these families is pooled into a single 95% statement.
- [Fingerprints](seeds.csv) cover raw input and scored records. Exact action-level arrays are recreated by the commands below. No raw simulated datasets are committed.

## Retaining study arrays

The [main reproduction command](../reproduce.sh) creates temporary outputs. To retain paired action ledgers for inspection, run the following from the Stage 5 implementation directory in the specified environment. Use one BLAS thread. The loader checks each completed chunk, replaces damaged or incomplete chunks and rejects a stale version. The original locks remain the reference for evaluation.

~~~bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
bash ../stage3/engine/build.sh
bash ../stage4-implementation/study/build.sh
run=$(mktemp -d)
mkdir "$run/study"
for s in 501 502 503 504
do
  python study/loader.py "$s" "$run/cache" 3
done
python study/fit.py "$run/cache" "$run/study"
cmp study/locked.json "$run/study/locked.json"
python study/evaluate.py "$run/cache" "$run/study"
python study/diagnose.py "$run/cache" "$run/study"
python study/sensitivity.py "$run/cache" "$run/study"
python study/figure.py "$run/study"
printf '%s\n' "$run"
~~~

The arrays in each NPZ chunk follow [menu order](menu.py). I contains zero-based inclusive endpoint indices, B internal allowances in population SDs, F the three observables, P the mass-pass flag, D signed standardized population displacement, W standardized width, J joint success, V the empirical internal violation, U the independent deployment uniform, H the raw-input fingerprint and O each menu's shortest width, shortest successful width and distinct count. Lowercase labels in the CSVs distinguish a named action from its randomized policy.
