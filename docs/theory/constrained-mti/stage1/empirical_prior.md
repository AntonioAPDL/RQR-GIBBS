# Exact empirical MTI fitting and prior results

Research note, 15 December 2026. Scope is the unpenalized intercept-only objective and its optimization over an admissible tilt band. The last section develops a separate nonelicitability result. The literature conclusions are conservative priority assessments from a targeted search, not a guarantee that no prior theorem exists.

## Bottom line

The interval of fixed mass and prescribed barycenter has a direct antecedent in the *shadow of an atom*. Juillet explicitly gives the entire zero-tilt family, including fractional endpoints, nesting and a uniform disintegration. A claim to have discovered that geometry, even in the empirical case, is unsafe. The sharper contribution to argue for is the connection between the product-residual MTI objective and that construction, followed by minimum **closed-hull width** selection over a band of barycenters and a statistical analysis of the selected estimator. The two-list algorithm below is an elementary consequence of this connection.

## 1. Dual formulation and identification

Let $x_1<\cdots<x_n$, $q=k/n$, $2\le k<n$, $s=a+b$, $v=ab$, $r_i=x_i^2-sx_i+v$ and $m=\bar x+\delta$. Write $\rho_q(r)=r(q-1\{r<0\})$. The empirical criterion is

$$
L_\delta(s,v)=\sum_i\rho_q(r_i)-k\delta(s-2\bar x).
$$

The dual follows from $\rho_q(r)=\max_{0\le w\le 1}(q-w)r$. Minimizing in $(s,v)$ in the unrestricted affine chart gives the constraints $\sum w_i=k$ and $\sum w_i x_i=km$. For feasible $m$, linear programming duality yields

$$
\inf_{s,v}L_\delta(s,v)
=q\sum_i x_i^2+2k\delta\bar x-
\min\left\{\sum_iw_ix_i^2:\ 0\le w_i\le1,\ \sum_iw_i=k,\ \sum_iw_ix_i=km\right\}.
$$

The weights select the smallest second moment for the prescribed barycenter. The constant depends on $\delta$. Comparing optimized losses across tilts is a different decision from minimizing width.

Let $P_n=n^{-1}\sum_i\delta_{x_i}$ and $\nu=n^{-1}\sum_iw_i\delta_{x_i}$. The feasible relations are $q\delta_m\preceq_{cx}\nu\le P_n$, where the first order compares integrals of convex functions and the second is domination of measures. Jensen's inequality proves sufficiency and testing both signs of affine functions proves necessity. The convex-order minimum among feasible $\nu$ is the shadow $S^{P_n}(q\delta_m)$. This is exactly the quantile slice of mass $q$ with barycenter $m$ in Beiglböck and Juillet [3]. For such a slice the hull $[a,b]$ of its positive support has full weights inside and zero weights outside. These weights attain the maximum in the check-loss representation at $s=a+b$, $v=ab$, and the two dual constraints zero out the subgradient. The slice contains at least two distinct observations, so the minimizing root pair exists in the ordered distinct-root chart. This argument also proves primal attainment directly.

A useful implication holds beyond the empirical setting. The shadow hull lies inside the closed hull of **every** feasible submeasure of this mass and mean. To see it, if a competitor lives on $[L,U]$, test convex order against $(L-x)_+$ and $(x-U)_+$. Both integrals vanish for the competitor, hence for the shadow. Consequently, minimizing the fixed-barycenter support diameter follows from prior convex-order minimality. A different question is how to select the barycenter itself.

### Direct precedents

- [1] Koenker and Bassett (1978), [Regression Quantiles](https://doi.org/10.2307/1913643), Appendix pp. 48–49, programs (P), (D), (D′). Take response $x_i^2$ and design $(1,x_i)$. The MPI case is ordinary regression-quantile optimization. The linear MTI term shifts the moment equality in its box-constrained dual. The original paper does not address the present width selection.
- [2] Hallin, Paindaveine and Šiman (2010), [Multivariate quantiles and multiple-output regression quantiles](https://davy.paindaveine.web.ulb.be/stuff/Articles/Article29/AOS723.pdf), Definition 2.1 and Eq. (2.1), pp. 638–639. For $Z=(Y,Y^2)$ and vertical direction, the MPI objective is their directional criterion with intercept $-ab$ and slope $a+b$. Their absolute-continuity assumption on the joint law fails on the parabola. Prove identification separately. Their centering observation following Definition 2.1 also suggests using $\rho_q(Y^2-sY+v)-\rho_q(Y^2)$ to define finite risk contrasts for just $E|Y|<\infty$, by the check loss Lipschitz bound. This does not establish root-$n$ normality under a first moment alone.
- [3] Beiglböck and Juillet (2016), [On a problem of optimal transport under marginal martingale constraints](https://juillet.perso.math.cnrs.fr/papers/AOP_BJ.pdf), Lemma 4.6 and Example 4.7, especially p. 64. This is the direct antecedent for arbitrary feasible barycenters, including splitting endpoint atoms.
- [4] Juillet (2016), [Peacocks parametrised by a partially ordered set](https://juillet.perso.math.cnrs.fr/papers/pcoc_2d.pdf), §4.1, author PDF pp. 10–11, Eqs. (3)–(4). After translating to zero mean this gives the MPI quantile interval, possible fractional boundary atoms, nesting in mass, and a uniform disintegration into centered diatomic laws. For an atomless regular law the entry rank is uniform and conditionally mean preserving by this construction. With atoms a randomized rank may be needed. See also Beiglböck and Juillet, [Shadow couplings](https://irma.math.unistra.fr/~juillet/papers/shadow.pdf), Example 2.4 and §3.1.3, especially PDF p. 15, for the middle-curtain construction.
- [5] Koshevoy and Mosler (1997), [Zonoid trimming for multivariate distributions](https://wisostat.uni-koeln.de/sites/dep_econometrics/pdf_publikationen/1997_KoshevoyM97.pdf), Theorems 3.1 and 4.1, in particular p. 2004. The feasible barycenter set is their zonoid trimmed region at mass $q$. At $q=k/n$ it equals the convex hull of means of size-$k$ subsets. In one dimension its endpoints are the bottom and top $k$-means. This identifies feasibility without selecting the width-minimizing hull.

## 2. How much of the empirical algorithm follows?

Put $d_j=k^{-1}\sum_{i=j}^{j+k-1}x_i-\bar x$, $j=1,\ldots,n-k+1$. If the left quantile coordinate is $(j-1+t)/n$, $0\le t\le1$, then the quantile slice takes weights $1-t$ on $x_j$, one on $x_{j+1},\ldots,x_{j+k-1}$ and $t$ on $x_{j+k}$. Its displacement is $(1-t)d_j+td_{j+1}$. This follows immediately from [3] by intersecting a probability interval of length $k/n$ with the empirical cells of length $1/n$. The hull has $k+1$ observations when $0<t<1$, otherwise $k$. At the final whole block no interpolation is needed.

The positive weights differ from the ordinary closed membership in a precise way. If the hull contains $k+1$ observations its ordinary mean is $[km+t x_j+(1-t)x_{j+k}]/(k+1)$. Its distance from $m$ is at most $[x_{j+k}-x_j]/(k+1)$. Fitting fractional mass differs from enforcing an exact ordinary empirical retained mean.

### Shorter algorithm for a connected band

Let $C=[-e,e]$ or any closed interval of allowed displacements meeting $[d_1,d_{n-k+1}]$. Then $d_{j+1}-d_j=(x_{j+k}-x_j)/k>0$.

1. If at least one $d_i$ lies in $C$, minimize the whole-block widths over those $i$. A bracketing pair meeting $C$ and having neither endpoint in $C$ would contain all of $C$ strictly between two adjacent $d_j$. This contradicts the existence of $d_i$ in the band. Every admissible fractional hull therefore contains an admissible whole block of smaller width.
2. If no $d_i$ lies in $C$, the band, restricted to the feasible range, falls strictly inside one gap. Use that unique $k+1$ hull. For a desired $d$ in the band take $t=(d-d_j)/(d_{j+1}-d_j)$. The closed endpoints are unchanged as $d$ varies inside this gap.

Thus the second list is needed only if the first is empty. At fixed $k$ the full symmetric-allowance frontier is a nonincreasing right-continuous step function. Below the first threshold $\min_j |d_j|$ it takes the bracketing-hull width, when such an initial gap exists. At and above that threshold it is the running minimum of whole-block widths ordered by $|d_j|$. Sorting the original data costs $O(n\log n)$. The full frontier needs only $O(n)$ additional operations by merging the two monotone lists of absolute displacements on the two sides of zero, processing equal thresholds together. This computational consequence is a useful result even if it proves to have an earlier counterpart.

A variant for arbitrary mass is immediate by moving the left end $u$ of the probability slice along $[0,1-q]$. With positive atomic probabilities and cumulative masses $p_i$, split at the feasible knots $p_i$ and $p_i-q$ and the domain endpoints. The hull is constant on each open piece and the integrated quantile is affine there. Check each knot separately because zero-weight endpoints leave the hull. Merge the two sorted knot lists to scan in linear work. If every mass atom is smaller than $q$, hulls are nondegenerate. Otherwise a singleton shadow is possible, and a distinct-root minimizer of smallest width need not exist. Similarly, tied values can be aggregated as atoms for fitting, but ordinary-count discrepancy bounds based on distinct observations require revision.

### Older results and attribution boundaries

- [6] Di Bucchianico, Einmahl and Mushkudiani (2001), [Smallest nonparametric tolerance regions](https://pure.tue.nl/ws/files/2400572/623412.pdf), introduction and Theorems 1–2. The shortest block at a prespecified count is already central to the tolerance literature. Its content asymptotics should be distinguished from a simultaneous finite-sample scan event. [Kim and Pollard (1990), Example 6.1](https://www.stat.yale.edu/~pollard/Papers/KimPollard90AS.pdf) analyzes the shorth. An unrestricted empirical width search and its irregular location rate have clear precedents.
- [7] Fissler and Ziegel, [On the elicitability of range value at risk](https://research.wu.ac.at/files/17000614/10.1515_strm-2020-0037.pdf), Proposition 3.1 and Theorem 3.3. The mean of a quantile slice equals range VaR at its two probability endpoints. Their fixed quantile levels differ from solving for a location under a prescribed retained mean.
- [8] De Leon, Prado and Sansó, [Short Tolerance Intervals](https://arxiv.org/abs/2607.26098) and [Regression and Dynamic Models](https://arxiv.org/abs/2610.13960). The existing loss, MPI interpretation and fixed-target fit belong to the authors' earlier work. The repository manuscript at 150a7b7 and its [supplement, section on fractional empirical balance](https://github.com/AntonioAPDL/RQR-GIBBS/blob/150a7b7d8da2ebba61fed66674c8a044e550c33d/rqr-gibbs-supplement.tex) already contain the fractional necessary equations. Distinguish the present sufficiency and width profile from those necessary conditions.

## 3. A separate obstruction to eliciting the selected interval

The following derivation concerns a different issue from the shadow identity. It distinguishes the role of fixed-tilt losses from the subsequent constrained width selection.

**Proposition.** Fix $0<c<1$ and an absolute allowance $e>0$. For a law $F$ put $D_F(I)=E_F[Y\mid Y\in I]-E_F Y$. Let $T(F)$ be the shortest interval with $F(I)\ge c$ and $|D_F(I)|\le e$. Even on the class of everywhere-positive, smooth, strongly log-concave densities with all moments finite, no one-observation score with finite expectations can strictly elicit the endpoints of $T(F)$. The counterexample uses a mixture segment with common mean and variance. The same obstruction holds if the endpoint report is augmented by those two moments and the two endpoint probability ranks.

**Proof.** Write $\phi$ for the standard normal density and choose $b>0$ with $I=[-b,b]$ of normal probability $c$. Choose smooth nonnegative compactly supported functions on the positive half-line as follows.

- $g$ is supported inside $(3b/4,5b/4)$ with $g(b)>0$.
- $w_o,w_i$ have unit integrals, with support inside $(3b/2,2b)$ and $(b/4,b/2)$ respectively.

On $x>0$ set $h=-g+A w_o+K w_i$, where $A=\int_b^\infty g(x)\,dx$ and $K$ makes $\int_0^\infty xh(x)\,dx=0$. Extend $h$ oddly to the real line. This extension is smooth and compactly supported. The right-tail mass perturbation is zero. The right-tail first moment

$$
B=\int_b^\infty xh(x)\,dx
$$

is positive because the replacement mass lies strictly farther to the right than the removed mass. Thus $\int_0^b xh(x)\,dx=-B$.

Take $f_t=\phi+t h$ for $0\le t\le t_0$ with $t_0>0$ sufficiently small. Since $h/\phi$ is smooth and compactly supported, $1+t h/\phi>0$ and $[\log(1+t h/\phi)]''$ is uniformly smaller than $1/2$ in absolute value for small $t_0$. Hence $(\log f_t)''\le-1/2$. Oddness preserves total mass and second moment. The choice of $K$ preserves the mean zero. The interval and both tail probabilities are constant along the segment. The displacement is $-2tB/c$. Rescale the observations and the interval by the same positive factor $s=ec/(2t_0 B)$ for the entire family. Then $D_t(sI)=-e t/t_0$, and all laws still have common variance $s^2$ and mean zero.

For completeness, let $W_t(u)$ and $d_t(u)$ denote the width and displacement of the mass-$c$ window starting at probability $u$ for the rescaled law. Strict unimodality implies the width decreases to its unique minimum then increases. Indeed, $W_t'=1/f_{t,s}(Q_{t,s}(u+c))-1/f_{t,s}(Q_{t,s}(u))$, where $f_{t,s}$ is the rescaled density. Its sign is negative with both endpoints left of the mode, positive with both right, and strictly increasing through the straddling region. Also $d'_t=W_t/c>0$. A larger-mass finite interval can always be shortened at fixed retained mean by sliding a mass-$c$ subwindow, so these windows suffice.

At $t=0$, $sI$ is the unique unconstrained optimum. At $t=t_0$, its displacement is the lower allowed endpoint, and $f_{t_0}(-b)>f_{t_0}(b)$ makes $W'_{t_0}>0$ there. All feasible windows must start at least as far to the right, so $sI$ is again the unique constrained optimum. At each $0<t<t_0$ the derivative is still positive but there is now strict mean slack. Moving the window a little to the left makes it strictly shorter while remaining feasible. The intermediate laws are mixtures of the two endpoint laws. A report minimizing expected score at both ends must minimize it throughout the mixture segment by linearity of expectation. The strict scoring property is therefore impossible. Both moments and both endpoint probability ranks of the common optimal report agree at the two ends, so appending them cannot resolve the contradiction. $\square$

**Scope.** The construction also rules out any strict single-observation identification function whose expectation at the reported value is zero exactly at the true endpoints. It leaves open augmented reports including the retained mean or an active-constraint indicator, multi-observation scores and direct estimation by profiling. The scaling argument uses an absolute allowance. It does not prove the result for every fixed standardized allowance. With $e=0$ the argument fails, as it should for a fixed MPI loss.

**Literature boundary.** [Brehmer and Gneiting (2021), Scoring interval forecasts](https://arxiv.org/pdf/2007.05709), Proposition 2.4 and Theorem 3.8, discuss convexity of level sets and nonelicitability of the ordinary shortest interval on particular classes. That shortest-interval theorem does not directly imply the proposition above. The present construction depends on the switch from a binding mean constraint to strict slack. It makes no claim to resolve elicitability of the unrestricted shortest interval on everywhere-positive densities. A targeted search did not identify this exact constrained argument. Its priority should be treated as open.

## 4. Search and reporting limits

The search covered the authors' manuscript and companion preprint records, regression quantile duality, directional quantile hyperplanes, zonoid trimming, atomic shadows, middle-curtain decompositions, discrete martingale transport, the shorth, prediction interval elicitability, asymmetric trimming and range VaR. Representative queries included “shadow of an atom” with “barycenter”, “middle curtain” with “mean”, “zonoid trimmed” with “empirical distribution”, “shortest interval” with “trimmed mean”, “quantile regression” with “parabola”, and “elicitability” with “constrained” and “shortest interval”. Primary PDFs are linked above. The repository text supplied the earlier formulation. The public PDFs of both companion preprints were additionally checked for relevant passages, including the empirical-process discussion on page 6 of arXiv:2607.26098.

I found no direct statement combining all of the following in one method: the tilted residual-product objective, minimization of closed endpoint width across a band of empirical retained means, and the study of simultaneous population-content and mean-displacement performance. The intersection is the best candidate for a method claim. Each component must still be attributed. For example, a defensible sentence is “We relate empirical MTI fitting to a quantile slice of prescribed barycenter and use that representation to compute the entire displacement-constrained width profile after sorting.” Do not claim priority for the shadow or for the existence of fractional endpoints.

## 5. What changes under a Gaussian root prior

The stage 1 report, Theorem 11, treats the negative log density of the **original roots** with a common precision and zero prior mean. The original supplement, lines 1267–1278 at 150a7b7, gives the penalized subgradient equations, including the mass shift. Their use as a sufficient certificate and the segment-plus-knot construction for the narrowest global mode are the extensions here.

[Takeuchi et al. (2006), Nonparametric Quantile Estimation](https://jmlr.org/papers/volume7/takeuchi06a/takeuchi06a.pdf), section 2, supplies the classical quadratic-penalty quantile regression dual comparison. In the MTI chart, $t=\lambda/\omega$ changes the effective quantile to $q-t/n$, adds a ridge on the sum of roots, and shifts the linear term. It leaves one scalar score to match along a sorted slice. The feasible sum interval at a knot is essential. Selecting the tight fractional hull alone need not solve the penalized equation. A fixed target can admit several minimizers because the criterion is strictly convex only in the sum direction. At fixed sum the narrowest fit has largest product.

Searches for ridge quantile regression duals, regularized product residuals, RQR-W, and mean-tilted posterior modes did not locate a prior sorted global-mode algorithm for this specific root penalty and width criterion. Prior art in parametric quantile regression and computational geometry could subsume this observation. The generic dual or addition of ridge regularization would be weak novelty claims.

[Pouplin et al. (2024), Relaxed Quantile Regression](https://arxiv.org/pdf/2406.03258), the displayed Theorems 3.1 and 3.3 and Appendix B, should be cited for the residual-product formulation. The archived supplement already questions the fixed-endpoint step in their finite-sample reasoning. The exact three-uniform example on page 20 of the new report illustrates the issue without invoking differentiability at observations. For $q=2/3$ and $n=3$, both extreme weights are strictly between zero and one. Any minimizer must use these same weights by equality in the dual lower bound, hence both extreme residuals vanish. The ordered roots are unique and equal the sample extremes. The expected population content equals $1/2$. This explicitly separates the displayed preprint claim from the population score calculation and from the different penalized criterion.
