# Why does the inward adjustment miss the joint target?

The heavy-skew experiments point to studentization. When the sample misses an influential upper tail, it tends to underestimate the uncertainty in the retained mean precisely when a larger allowance for error is needed. The width optimizer and the estimate of the correlation explain little of the shortfall here. These experiments use the absolute-budget theorem and its original empirical scale throughout unless a comparison explicitly replaces one ingredient.

## Design

Each of 12 cells has 10,000 independent fitting samples. The rules share each fitting sample. The four laws use common uniforms at a given sample size. We set the population content to $c=0.90$, nominal confidence to $0.95$ and **fixed absolute** tolerance to $e=0.1\sigma_Y$ using the known law once per cell. The main estimator receives that absolute number. It estimates the displacement influence scale on the same observations used for fitting. The target does not change with the sample SD. All final intervals use the exact simultaneous count $k=467,1835,4555$ for $n=500,2000,5000$ respectively. A fractional fit is scored on its actual closed hull.

We use the unit-rate exponential and three laws $Y=\exp(hZ)$ with $Z$ standard normal, conditioning on $Z<T$ for the bounded case.

| Law | $h$ | $T$ | Skewness | Kurtosis | Displacement score skewness |
|---|---:|---:|---:|---:|---:|
| LN | 1.25 | ∞ | 13.15 | 800.46 | −17.32 |
| Matched | 1.850212 | 3.5 | 13.15 | 262.28 | −14.76 |
| LNlight | .65 | ∞ | 2.56 | 16.51 | −5.08 |
| EXP | — | — | 2.00 | 9.00 | −4.45 |

Kurtosis includes the Gaussian value of three. We choose the bounded lognormal parameter by matching population skewness to LN. Its fourth moment is smaller and its support is bounded, but its bulk and optimum also change. It tests whether skewness or a simple tail classification is sufficient to predict performance. This comparison cannot identify an isolated causal effect of tail truncation.

For the lognormal calculations, the partial raw moment at a positive argument below the upper support endpoint is

$$
M_r(y)=\exp(r^2 h^2/2)\frac{\Phi(\log(y)/h-rh)}{\Phi(T)}.
$$

For the exponential, $M_1(y)=1-(1+y)\exp(-y)$. Every fitted interval $[A,B]$ is evaluated analytically with $p=F(B)-F(A)$ and $D=(M_1(B)-M_1(A))/p-\mu$. Joint success means $p\ge c$ and $|D|\le e$. There is no secondary test-set error.

For each probability $p=c$ and $p=k/n$, solve the population equation $D=-e$ over start probabilities $u$ with $a=Q(u), b=Q(u+p)$. The code checks interiority by bracketing and verifies that the width derivative is positive at this root. For the lognormal this follows from $\log a+\log b+2h^2>0$, which implies $f(a)>f(b)$ and persists at every higher start. For the exponential it follows from decreasing density. Because retained means increase with the start, this identifies a unique strictly active optimum throughout the experiment. The population influence scale at this optimum is

$$
s_p^2=\sigma_Y^2+(1/p-2)\operatorname{Var}(Y\mid a\le Y\le b).
$$

## What changed when we replaced one ingredient?

The common correction uses $b_n=\max(0,e-t\widehat s/\sqrt n)$ with $t=1.69133746$ from the limiting content scan. Its pilot is the unadjusted constrained fit at $q=k/n$. Empirical SDs use denominator $n$. The first table gives actual joint success in percent. Intervals are pointwise 95% Clopper–Pearson Monte Carlo intervals for the common rule. There is no multiple-comparison claim.

| Law | $n$ | Common | 95% interval | True $s_c$ | Independent pilot |
|---|---:|---:|---|---:|---:|
| LN | 500 | 89.45 | 88.83–90.05 | 97.76 | 94.17 |
| LN | 2,000 | 92.15 | 91.61–92.67 | 96.49 | 95.17 |
| LN | 5,000 | 93.13 | 92.62–93.62 | 96.06 | 95.35 |
| Matched | 500 | 86.01 | 85.31–86.68 | 97.89 | 93.16 |
| Matched | 2,000 | 91.07 | 90.49–91.62 | 96.23 | 94.90 |
| Matched | 5,000 | 92.61 | 92.08–93.12 | 95.94 | 95.13 |
| LNlight | 500 | 93.41 | 92.91–93.89 | 96.93 | 95.55 |
| LNlight | 2,000 | 94.76 | 94.31–95.19 | 96.24 | 95.21 |
| LNlight | 5,000 | 94.83 | 94.38–95.26 | 95.88 | 95.53 |
| EXP | 500 | 93.97 | 93.49–94.43 | 96.78 | 95.68 |
| EXP | 2,000 | 94.96 | 94.51–95.38 | 96.22 | 95.71 |
| EXP | 5,000 | 95.02 | 94.58–95.44 | 95.69 | 95.43 |

The independent pilot draws **another** $n$ observations from the same law solely for the scale estimate. It preserves the pilot scale's marginal distribution and breaks its dependence on the fitting data. The target fit still uses all original $n$ observations. It is a mechanism check with extra data. It cannot be compared as an equally resourced competitor or used as evidence for splitting the sample.

At $n=500$ under LN, content passed in 99.16% of common fits and displacement in 89.94%. All 1,006 displacement failures were below $-e$. Only 49 of the 1,055 joint misses passed displacement. Common fits had mean width $6.631\sigma_Y$, median $4.145\sigma_Y$ and 99th percentile $40.012\sigma_Y$. These widths, especially the mean, are sensitive to rare very large observations. The next table compares changes on these same 10,000 fitting samples. The difference and paired standard error are in percentage points relative to common.

| Intervention | Joint % | Difference | Paired SE | Mean width / SD |
|---|---:|---:|---:|---:|
| Unadjusted | 46.89 | −42.56 | .497 | 2.962 |
| Common | 89.45 | — | — | 6.631 |
| Fitted correlation | 89.20 | −.25 | .050 | 6.611 |
| First feasible whole block | 89.44 | −.01 | .010 | 6.631 |
| Pilot at $c$ | 89.90 | +.45 | .070 | 6.717 |
| Empirical SD of the population score | 88.43 | −1.02 | .101 | 6.795 |
| True $s_c$ | 97.76 | +8.31 | .281 | 6.101 |
| True $s_q$ | 97.52 | +8.07 | .277 | 6.005 |
| Sample SD of $Y$ | 92.52 | +3.07 | .179 | 7.233 |
| Independent pilot | 94.17 | +4.72 | .244 | 5.687 |

“First” replaces only the final minimum-width choice with the leftmost admissible whole $k$-block. The same fractional hull is used if no such block exists. The original optimizer moved beyond the first feasible block in just 28 out of 10,000 cases. The pilot at $c$ changes only the count for estimating the scale. The correlation adjustment reproduces the Stage 1 interpolation on 101 values of $\rho$ using the pilot's ordinary empirical displacement. The true scales and the population score require knowledge of the law.

The common correction clipped the budget at zero on 453 samples. Every one passed the mean criterion. The mean width on this subset was $33.22\sigma_Y$. Overall 678 common fits used a fractional hull. The clipped subset accounted for about 23% of total width. All observed displacement misses occurred with positive budgets. These conditional summaries do not measure the causal cost of clipping. At $n=5000$ there were no clipped fits in LN and joint success still fell short by 1.87 percentage points.

## A sign calculation for the undercoverage

Fix the population optimum at content $c$. Write $J=1_{[a,b]}$, $m=\mu-e$ and

$$
\psi=J(Y-m)/c-(Y-\mu),\qquad X=\psi/s_c,\qquad
Z_n=\sqrt n\,\bar X,\qquad V_n=n^{-1}\sum_{i=1}^n(X_i-\bar X)^2 .
$$

For fixed membership, if $E|X|^3<\infty$,

$$
\operatorname{Cov}(Z_n,V_n)=(1-1/n)\,E(X^3)/\sqrt n .
$$

Indeed $E[\bar X\,n^{-1}\sum X_i^2]=E(X^3)/n$ and $E\bar X^3=E(X^3)/n^2$ by centering and independence. The code integrates the third moment by expanding the two affine pieces of $\psi$ against the partial moments. For LN the result is $E(X^3)=-17.324$. Large observations outside the retained interval give large negative scores.

Since the lower mean slack to first order is $t\widehat s-s_c Z_n$ in root-$n$ units, a large positive $Z_n$ makes failure more likely. The negative covariance is adverse because a small estimated scale reduces the inward adjustment. The identity applies exactly to the fixed score. For the actual random pilot the measured correlation of $Z_n$ with $\widehat s/s_c$ was $-0.709$ in LN at $n=500$. The mean and median scale ratios were .906 and .844. Among the 1,006 lower-side misses the median was .615. This conditional association does not, by itself, demonstrate a causal mechanism. The independent pilot experiment above removes the dependence directly.

For a second check, evaluate the linearized joint event using the observed sums at the fixed population optimum,

$$
\frac{\sum_i(J_i-c)}{\sqrt{nc(1-c)}}\le
\frac{k-nc}{\sqrt{nc(1-c)}},\qquad
Z_n\le t\,\widetilde s/s_c .
$$

We deliberately omit the opposite slack and higher-order terms to check the adequacy of the approximation. The empirical probability under LN at $n=500$ was .9763 using $s_c$, .8809 using the sample SD of the fixed population score, and .8923 using the fitted pilot scale. The corresponding full refits gave .9776, .8843 and .8945. The empirical .95 quantile of $Z_n$ was 1.439, compared with 2.476 for $Z_n/\sqrt{V_n}$. These quantiles diagnose the discrepancy. They are law-specific and cannot serve as distribution-free critical values.

Finally, $U=F(Y_{(n)})^n$ is uniform. It permits a comparison across samples using the true distribution of the maximum. For LN at 500 observations the common correction behaved as follows.

| Maximum percentile | Samples | Mean scale / true scale | Joint % | Mean width / SD |
|---|---:|---:|---:|---:|
| Bottom tenth | 987 | .620 | 49.14 | 2.63 |
| Middle 80% | 8,022 | .867 | 93.12 | 4.91 |
| Top tenth | 991 | 1.508 | 99.90 | 24.57 |

The scale is least informative about unseen tail contributions when the observed maximum is small relative to its population sampling distribution. This stratification requires knowing $F$ and cannot screen a real data set.

## Decision and reproduction

Keep the simultaneous content floor. Treat the mean adjustment as pointwise asymptotic and record finite-sample failures explicitly. A change in the dependence multiplier or rank rule appears unlikely to resolve this example. Investigate corrections for self-normalization using the joint score and variance expansion under explicit moment conditions. A proof for frozen scores would still have to control the random endpoints and the discrete refit. Another path is external tail information, with a sensitivity analysis for its misspecification. Neither direction has a small-sample validation here. In particular, substituting the ordinary sample SD as a conservative proxy for $s_c$ missed the target at $n=500$ for both high-skew laws.

Run [diagnostic.py](diagnostic.py) from this checkout with Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0 and pandas 2.2.3. The script imports the Stage 1 calibration and the earlier fractional solver. It uses the first 100 fitting samples in each cell for endpoint parity checks against that solver for every minimum-width rule. Both paths use floating point on continuous samples. Exact boundary arithmetic is covered separately. The primary seed is $29183740+n$ and the independent pilot seed adds one million. The independent pilot and score moment checks were added after inspecting initial results. All comparisons are exploratory.

- [Refits and paired contrasts](diagnostic_results.csv) include return-independent success over all replications, pointwise intervals, width summaries, clipping and fractional-hull rates. All fits returned. The gap is the increase in the start rank relative to the first feasible whole block, set to zero on fractional cases. Gains and losses are the proportions switching from failure to success and from success to failure relative to common.
- [Fixed-score check](diagnostic_linear.csv) contains population quantities, SD ratios, empirical linearized probabilities, quantiles and correlations. Here z95 and studentized95 refer to the fixed displacement score.
- [Subsets](diagnostic_groups.csv) use the common rule for conditioning and list the oracle success in the same groups. Blank entries mean the subgroup was empty.
