# Studentization when rare observations can be resampled

This supplement completes the [conditional mixture theorem](mixtures.md) for the floored score bootstrap. It also bounds how much bootstrap calibration can improve the common rule in the high-bump sequence. The key distinction is between the number of rare observations in the original sample and how often the resampler draws from them.

## Conditional root law

Use the two variance-one sequences, X units and notation of [mixtures.md](mixtures.md). Conditional on $J_n=j$ rare observations for any fixed $j\ge0$, the central optimum has negative displacement, the pilot is consistent for it and the pilot excludes every rare observation with probability tending to one. Write $v$ for the central displacement SD. Given the primary sample, draw n centered oriented pilot scores with replacement and form the studentized mean as in [Theorem 2](README.md). All statements in this section condition on $J_n=j$.

**Proposition.** The conditional CDF of a bootstrap root converges uniformly in probability to the CDF $F_j$ of

$$
R_j=\frac{vZ+\varepsilon M(j-K)}{\sqrt{v^2+K M^2}},
\qquad K\sim\operatorname{Poisson}(j),\qquad Z\sim N(0,1)
$$

with independent K and Z. In particular, $F_0=\Phi$. For positive j the rare observations have nonvanishing leverage and resampling them contributes to both the numerator and denominator.

**Proof.** The estimated orientation equals $+1$ with probability tending to one, since the limiting pilot displacement is $-he<0$. The pilot score is centered exactly over all n observations. At each of the j rare observations it is
$-\varepsilon M\sqrt n+O_p(1)$,
since its membership indicator vanishes and the empirical full mean stays bounded in probability. Thus the empirical average of the $n-j$ central scores is
$\varepsilon j M/\sqrt n+O_p(n^{-1})$.
Their empirical variance tends to $v^2$ and their largest centered magnitude divided by $\sqrt n$ tends to zero in probability. Indeed, on the central sample the same endpoint-neighborhood argument as in [Section 2](README.md) applies. The full pilot fraction converges to c, the central retained mean converges to m and the change in centering by the full sample mean is $O_p(n^{-1/2})$.

Given the sample, the count $K_n$ of resampled rare scores is binomial with parameters n and $j/n$. Given $K_n=k$ for a fixed k with positive limiting probability, the $n-k$ central draws are iid from the central empirical score law, and the other k are from the rare empirical law, up to irrelevant reordering. The central Lindeberg and second-moment argument in [Section 2](README.md) applies after subtracting the central score average. Hence the central sum divided by $\sqrt n$ has conditional limit $vZ+\varepsilon jM$ and its sum of squares divided by n tends conditionally to $v^2$. The k rare draws contribute $-\varepsilon kM+o_p(1)$ and $kM^2+o_p(1)$ respectively, uniformly over the possible rare indices for this fixed k. The squared mean subtracted in studentization tends to zero. Since $v>0$, the root convention for zero denominators does not affect this limit.

The binomial weights converge to the Poisson weights and $P^*(K_n>A)\le j/A$. Truncate the mixture, take the limit for each fixed k and send A to infinity. The resulting CDF is continuous and strictly increasing, since every component is a normal law with positive variance. This proves the claimed uniform convergence by monotonicity of CDFs.

## Fitting the interval

Let $q=\gamma/\Phi(z)$ as before. Write $T_{j,\infty}=\max\{t_0,F_j^{-1}(q)\}$. For fixed B with $r=\lceil(B+1)q\rceil\le B$ define
$T_{j,B}=\max\{t_0,F_j^{-1}(U)\}$,
$U\sim\operatorname{Beta}(r,B+1-r)$. The variable U is independent of the original limiting central Gaussian pair given j. This follows from the same conditional product argument as in [Theorem 2](README.md), because $F_j$ is deterministic given j. For $B_n\to\infty$, conditional binomial concentration gives the limit $T_{j,\infty}$.

The original score SD tends to $\sqrt{v^2+jM^2}$. Thus for either choice of B the margin is tight conditional on each j. The [conditional localization and binding argument](mixtures.md) applies unchanged. With

$$
g_j(t)=\frac{t\sqrt{v^2+jM^2}+\varepsilon(j-\lambda)M}{v},
$$

the conditional joint success limit is $P_{j,B}=E\Phi_2(z,g_j(T_{j,B});\rho)$. The unconditional limit is the Poisson-weighted sum with mean $\lambda$. The mixing mean is $\lambda$ here and j in the resampled root law, because the resampler has access only to observed rare scores.

## A bound on the gain from resampling

For the high-bump sequence $\varepsilon=1$, $\lambda=1$ and $M=2$. On samples with no rare observations the growing-B multiplier has exactly the same limit as common calibration. For every $j\ge1$, monotonicity of $g_j(t_0)$ in j gives

$$
\Phi(z)-\Phi(-g_1(t_0))\le
\Phi_2(z,g_j(t_0);\rho)\le P_{j,B}\le\Phi(z).
$$

The first inequality subtracts an upper bound on mean failures from the probability of content success. In this example $g_1(t_0)=t_0\sqrt{v^2+4}/v$, about 4.4696. Hence for growing B the limiting gain in joint success over the common procedure is at most $(1-\exp(-1))\Phi(-g_1(t_0))$, about $2.48\times10^{-6}$. The bootstrap can react strongly when a rare draw is observed. Those are already the samples on which the common adjustment almost always succeeds.

For any of these B choices an upper bound on limiting success is $\exp(-1)P_{0,B}+(1-\exp(-1))\Phi(z)$, and subtracting that same small quantity gives a lower bound. Substitution from [the no-bump calculation](rare.csv) places the limiting joint probability near .712 for growing B and .718 for B equal to 399. This is a varying-law obstruction, with fixed variance one and fixed absolute allowance .10. It does not quantify the error at a particular sample size or at a single fixed law.
