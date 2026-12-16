# Where does the common adjustment lose joint success?

This diagnostic uses the exact minimum-width fractional hull from [Stage 3](../../stage3/pilot/model.py) and the same samples as the main experiment. Interventions change one input to the common adjustment, keeping the fitted fraction at $k/n$ and the multiplier fixed. Population quantities unavailable to the analyst are used only to diagnose errors. This analysis addresses the primary absolute allowance of $e=.10\sigma$ supplied in response units.

## What changes the decisions?

The full refit joint rates below are percentages over 2,000 independent training draws per row. All methods in a row use the same primary sample. True fixes the influence SD at the optimum. Frozen estimates the SD of that same score on the sample. Fit estimates the score on the selected pilot. Known supplies the population variance. Independent estimates that variance on another n observations while using the original pilot for the within-interval component.

| Law | n | True | Frozen | Fit | Known | Independent |
|---|---:|---:|---:|---:|---:|---:|
| Lognormal 1.25 | 500 | 97.80 | 89.00 | 89.90 | 98.35 | 95.70 |
| | 5,000 | 96.35 | 93.25 | 93.45 | 96.60 | 95.70 |
| Bounded match | 500 | 97.20 | 83.80 | 85.10 | 97.80 | 92.50 |
| | 5,000 | 95.80 | 92.60 | 92.70 | 96.10 | 95.55 |
| Lognormal .65 | 500 | 96.85 | 94.10 | 93.90 | 96.95 | 96.50 |
| | 5,000 | 96.00 | 94.75 | 94.60 | 96.10 | 96.00 |
| Exponential | 500 | 96.70 | 94.55 | 94.70 | 96.90 | 96.55 |
| | 5,000 | 96.25 | 94.95 | 95.10 | 96.30 | 96.40 |

**Most of the severe lognormal shortfall is present before estimating the pilot location.** At n=500, changing the moments from population to empirical at the fixed optimum lost 8.85 percentage points (4 gains, 181 losses, paired SE .65 points). Then changing to pilot membership recovered .95 points (19 gains, no losses). In reverse order, changing membership first gained .55 points and substituting empirical moments then lost 8.45 points. Freezing only the score instead of recomputing its nuisance parameters at the optimum gave 89.00% rather than 88.95%.

**Scale bias alone is insufficient to explain these failures.** The fitted scale averaged .903 of the true influence SD and its correlation with the frozen score statistic Z was −.719. Using an independent variance reduced the average ratio to .884, but the correlation rose to .231 and joint success rose by 5.80 points (129 gains, 13 losses). These correlations describe the joint distribution of errors. The intervention also changes dispersion and dependence on conditional variance. It makes no claim about the effect of correlation in isolation. The independent arm remained below 95% on the bounded match at n=500. The nonnegative variance truncation set the scale to zero in 24 of 16,000 known and 79 of 16,000 independent fits. This leaves the original positive allowance intact, a different event from clipping the allowance to zero.

**Small net changes can mask opposing transitions.** With the operational fitted scale, the linearized lognormal event at n=500 succeeded in 89.20% of draws. The refit changed 52 decisions, 33 gains and 19 losses, giving 89.90% (net change .70 points, SE .36). At the true scale the corresponding rates were 98.15% and 97.80% (12 gains and 19 losses). Changing the scale before accounting for the refit costs 8.95 points in the linearized event, compared with 7.90 points in the actual fits. For the fitted scale, the median standardized residual was −.056 overall and +.072 among the 181 near-boundary draws. The largest absolute discrepancy in the reconstructed lower slack across all laws, sizes and interventions was below $1.85\times10^{-14}$ in displacement SE units.

## Why these four cases have a common sign

For a probability interval $[u,u+c]$ write $W(u)=Q(u+c)-Q(u)$ and $d(u)=c^{-1}\int_u^{u+c}Q(t)\,dt-\mu$. The derivative $d'(u)=W(u)/c$ is positive. A longer interval can always be shortened to mass c without changing its conditional mean by sliding the mass-c window. For each of these laws at $c=.90$, solving $d(u_*)=-e$ gives an interior rank. The [population table](population.csv) reports the root, response endpoints, width, derivative and influence SD. The code checks both conditional moments by numerical integration of the quantile, separately from the analytic partial moments used to evaluate fits.

For a lognormal with log SD h and log mean zero, possibly truncated at a fixed upper log quantile, $W'(u)>0$ iff $\log Q(u)+\log Q(u+c)+2h^2>0$. This follows from comparing the densities at the endpoints, whose truncation constants cancel. The inequality holds at each computed root and its left side increases strictly in u. For the exponential, the density is strictly decreasing. Thus the four lower-bound solutions are the unique mass-c width optima with strictly active displacement. The Stage 2 orientation is $s=1$. These arguments do not assign a sign to an inactive, contact or nonunique optimum in another experiment.

## Interventions

With $I_*$ the population optimum, $J=1_{I_*}$, $m_*=\mu-e$, put $\psi=J(X-m_*)/c-(X-\mu)$, $v^2=P\psi^2$ and $Z=\sqrt n P_n\psi/v$. Here P and $P_n$ denote the population and empirical measures. All score SDs use divisor n in samples. Let $H_0$ denote the unadjusted pilot hull. Write $v(G,H)$ for the displacement score SD under G at a fixed interval H, using G's means and membership probability. Its square equals the marginal variance plus $(1/G(H)-2)$ times the conditional variance within H. Use closed membership throughout the scale calculations.

| CSV label | Scale used in the adjustment |
|---|---|
| true | $v(P,I_*)=v$ |
| frozen | Sample SD of the fixed, population-defined score $\psi$ |
| fixed | $v(P_n,I_*)$, so the interval stays fixed but its nuisance parameters are estimated |
| fit | $v(P_n,H_0)$, the operational common adjustment |
| atpilot | $v(P,H_0)$, recomputed from true partial moments at the random pilot |
| known | True marginal variance and empirical conditional variance at $H_0$, with coefficient $1/c-2$ |
| independent | As in known, with the marginal variance estimated from n more iid observations |

The last two scales use the square root of the nonnegative part of the variance formula. The [estimates](estimates.csv) report any resulting zeroes. The four corners true, fixed, fit and atpilot separate a change of law in the moment calculations from a change of interval. The frozen row further separates empirical variability of the fixed score from replacing nuisance parameters. Only fit is an operational use of the primary data alone. Known and independent require extra information. The independent arm uses a reference variance, with its own conditioning and sample cost.

## Exact lower-slack accounting

Let $t$ be the common multiplier, $w$ the trial scale, $b=(e-tw/\sqrt n)_+$ the fitted budget, H the refitted interval, $\delta$ its weighted shift, $\widehat D$ the ordinary empirical shift inside H and D the true population shift there. Put $p=P(H)$, $q=P_n(H)$, $m_H=\mu+D$, $A=\sqrt n/v$, and $J_H=1_H$. Define $L=tw/v-Z$. Each row checks the following identity by computing the two sides separately.

$$
\begin{aligned}
A(e+D)&=L+C+O+K+R+T,\\
C&=A(e-b)-tw/v,\\
O&=A(b+\delta),\\
K&=A(\widehat D-\delta),\\
R&=A P_n\{J(X-m_*)/c-J_H(X-m_H)/p\},\\
T&=A P_n[J_H(X-m_H)](1/p-1/q).
\end{aligned}
$$

Here C accounts for clipping the budget at zero. O is the unused empirical allowance on the lower side. K accounts for closing the fractional hull. R is the change in the centered, population-normalized score at the random interval, including its new conditional mean. T accounts for the empirical denominator. Indeed $R+T=Z+A(D-\widehat D)$. Empirical feasibility implies $O\ge0$ and the fractional slice bound gives $|K|\le A(N-k)|H|/N$ where $N=nq$ and $|H|$ is the width. The final residual is $A(e+D)-L$. It includes all five terms, even when the fitted budget is zero. A small average residual by itself would say little about the probability of a sign change.

For mass, with $s_p=\sqrt{c(1-c)}$, the exact identity is

$$
\frac{\sqrt n(p-c)}{s_p}
=\frac{k-\sum_i J_i}{\sqrt n s_p}
 +\frac{N-k}{\sqrt n s_p}
 +\frac{\sqrt n}{s_p}(P_n-P)(J-J_H).
$$

The linearized event retains the first mass term and L, requiring both to be nonnegative. Equality for the integer numerator counts as success in this approximation. The actual event uses the population values of mass and displacement, including the opposite displacement limit. All interval endpoints remain subject to the actual exact scan count. The law-informed counterfactuals still refit the empirical hull.

## Reading the evidence

The [transition ledger](transitions.csv) uses the same draw in each comparison. The gain and loss columns count both directions. Delta equals (gain − loss) divided by the replicate count and SE is the sample SD of the indicator differences divided by the square root of this count.

- For factor linear or full, the before and after fields specify the two scale interventions. The direct and reversed paths through the four corners recover the same total change.
- For a named scale, the before and after fields specify steps in the slack calculation. For fit and true, add clip, opt, hull, local and ratio (C, O, K, R and T) in sequence, keeping linearized mass. Then include the upper mean check and finally replace mass by its exact value. The mass_first path substitutes actual mass before both displacement changes. These comparisons describe an order-dependent path through counterfactual decisions.
- Each scale also has a direct linear-to-full comparison. Changing scale before refitting and refitting before changing scale provide a further check on order dependence.
- The [error summaries](errors.csv) and [TikZ plot](residuals.tex) report the common fit overall and for $|L|\le .25$. This subset is defined in displacement SE units using population information. It localizes draws near the linearized lower boundary without conditioning on the actual success outcome. Dots mark medians, thick bars span the middle half and thin bars the 5th to 95th percentiles. The table also reports the true-scale comparator.
- Intervals lo and hi are pointwise two-sided 95% Clopper–Pearson intervals for joint success only. Widths in the estimates table are means divided by the population SD. Comparisons are exploratory and share draws with the main study.

## Reproduction

From the implementation directory, run the following commands using the Stage 3 Python environment and without optimization.

    out=$(mktemp -d)
    python audit/run.py --stream 412 --jobs 2 --out "$out"
    python audit/plot.py "$out"
    for f in estimates.csv transitions.csv errors.csv population.csv residuals.tex
    do
        cmp "audit/$f" "$out/$f"
    done

The script accepts an optional --keep directory for the large per-sample CSVs. It keeps no primary observations and stops on an invalid draw with its seed. The individual diagnostics include pilot and refit endpoints in response units, closed count, omitted probabilities, standardized width, fitted budget, tilt, closed shift, true displacement, mass and signed failures, linearized and actual lower slack and each component of the identities. The true optimum is fixed within each law and is stored once in population.csv. SHA-256 values in estimates.csv concatenate the primary and reference **uniforms** in generation order per draw, encoded as little-endian binary64, then concatenate across draws within a cell before hashing. They intentionally differ from digests based on generated responses or the full four-n reference sequence.

Stream 411 was the 500-draw software screen. The reported independent replication uses 2,000 draws per cell with seeds [31071963,412,h,n,i] in NumPy default_rng, h from 1 to 4 in order LN, Matched, LNlight, EXP and i from 0 to 1,999. The reference uniforms use the same vector with 2 appended. We use the first n reference draws for that intervention. Numerical population moments use the Stage 2 [distribution formulas](../../stage2/diagnostic.md). The exact hull optimizer uses arbitrary-precision integer comparisons at each supplied budget. Population comparisons and scale computations use binary64. Comparisons require the original numerical environment for bitwise replication.

For an optional record-level check, run the audit with --keep and create the corresponding main-study cache locally. Then run the following using only trusted, locally generated cache files. This check deserializes Python pickles.

    python audit/crosscheck.py "$study_cache" "$audit_keep_dir" --stream 412

Across the four overlapping methods (true, fit, known and independent), all 64,000 replication fits and 16,000 screening fits matched in endpoint values, recovered ranks, closed counts, content decisions, both signed mean failures and joint decisions. The largest paired difference in fitted budgets was under $3.5\times10^{-17}$ population SD. The two calculations share the law definitions and exact optimizer. This is a consistency check on the pipelines over the same draws.
