# Why equal first-order limits leave distinct decisions

On a regular active side, a displacement correction of order $1/n$ changes the available rank range by order one. Each newly available rank may or may not reduce the minimum width. Both effects enter the probability of obtaining identical endpoints. At a zero budget the empirical start is a fractional hull and this reasoning changes.

This note addresses deterministic budgets. Throughout, C means the **centered** rule with $a=\bar X$. E is the empirical rule at $b$. T and $T_1$ are the two direct empirical proposals. We compare complete endpoint pairs at one budget. These are sampling probabilities of agreement and differences in width. They give no guarantee on the probability of meeting the two population requirements. The fixed-budget calculations cannot be assigned automatically to an allowance selected using the sample.

## 1. A strict active side

Use iid data with an absolutely continuous distribution, finite variance, quantile $Q$, mean $\mu$, and deterministic integers $k/n\to c\in(0,1)$. Write $[L(d),U(d)]$ for the quantile window of probability $c$ with conditional mean $\mu+d$ and put $s(d)=L(d)+U(d)$. Assume the windows exist with interior ranks for $-b\le d\le b$, with $b>0$ fixed. Assume positive continuous density on neighborhoods of the full ranges of both endpoints and on some compact subinterval strictly inside the optimal window. Assume a unique shortest population window in this band, at $\sigma b$, $\sigma\in\{-1,1\}$, with width strictly decreasing in the outward direction there (nonzero derivative).

Write $L=L(\sigma b)$, $U=U(\sigma b)$, $W=U-L$, and $f_d=\max(f(L),f(U))$, $f_s=\min(f(L),f(U))$. The strict slope implies $f_d>f_s>0$. For the common cap take $e_n\ge b$ deterministic, with $k(e_n-b)\to z\in[0,\infty]$. In particular a fixed $e>b$ gives $z=\infty$, and $e=b$ gives $z=0$.

Use $h=.625,\ t=.25$ and define
$$
\begin{aligned}
\Delta_j&=tb-jh\{s(jb)-2\mu\},\quad j\in\{-1,1\},\\
\alpha_E&=0,\qquad \alpha_C=\Delta_\sigma,\\
\alpha_T&=\min(z,\max(\Delta_-,\Delta_+)),\\
\alpha_1&=\min(z,tb+h|s(\sigma b)-2\mu|).
\end{aligned}
$$

**Theorem.** For any two methods $i,j$ above, let $I_i,I_j$ be their winning intervals, with widths $W_i,W_j$, and $r_{ij}=|\alpha_i-\alpha_j|/W$. If $r_{ij}\le1$,
$$
 \lim P(I_i=I_j)=1-(1-f_s/f_d)r_{ij}. \tag{1}
$$
For arbitrary finite coefficients the scaled width difference $n(W_i-W_j)$ converges in law, and the mean of its limiting distribution is
$$
 (1/f_d-1/f_s)(\alpha_i-\alpha_j)/W. \tag{2}
$$
With a finite eighth moment, the means also converge. The proof supplies the law and agreement probability for larger $r_{ij}$.

If the active side is the negative one and $s(-b)\ge 2\mu$, then $s(b)>s(-b)$, so $\Delta_-=\max_j\Delta_j=tb+h|s(-b)-2\mu|$. With $e>b$, all of T, $T_1$ and C therefore agree with probability tending to one. Reflection gives the positive-side result. If the cap prevents the outward move or the opposite side determines the larger radius, the answer can be different. Even when T and C agree, the order-$1/n$ gain relative to E can be substantial at moderate $n$ for small $f_s$. Equation (2) does not compare at equal reliability.

**One interior edge.** Suppose the active target $\sigma b$ has interior ranks, while the opposite target lies outside the attainable mass-$c$ range by a fixed positive margin. Require the same local density, mixture and strict slope hypotheses at the active window and uniqueness among *all* finite mass-$c$ intervals with $|D|\le b$. Then use $\alpha_T=\min(z,\Delta_\sigma)$, dropping the absent term. The empirical extreme block means converge by integrated quantile consistency. The opposite extreme therefore stays strictly inside the radius of the active edge, including when the nominal mode uses an exterior extension. A bounded competitor approaching the active window exists by moving slightly inward. Every winning interval is consequently bounded in probability, since it has bounded width and contains at least $k$ observations. On compact sets the centered correction tends uniformly to zero. Uniform convergence of interval masses and first moments there, together with uniqueness, localizes each optimum at the active edge. These arguments also work on the fixed-accuracy events of Section 5 by its subsequence argument. Sections 2 and 3 now use only the active neighborhood.

For the two primary laws $Q(v)=\exp(h_0\Phi^{-1}(p v))$ with $p=1$ or $\Phi(3.5)$ and log scale $h_0$. The sign of the width derivative is the sign of $\Phi^{-1}(p(v+c))+\Phi^{-1}(pv)+2h_0$, by comparing the quantile derivatives. It is strictly ordered in $v$. At a *fixed* $b=.10$ population SD, [numerical inversion](../transfer/geometry.py) puts the negative edge at lower rank .07531 for Matched and .06840 for LN. Both are above the unconstrained minima, whose ranks are below .001. The positive target is absent. Thus the single-edge case is relevant to these distributions. A trained selector uses random budgets.

## 2. Phase and local spacings

Order the sample, write $S_j=\sum_{i=j+1}^{j+k}x_i$ for $0\le j\le n-k$ and let $J$ be the start with
$$
 S_J<k(\bar X+d)<S_{J+1},\qquad
 Z_n=\frac{k(\bar X+d)-S_J}{x_{J+k+1}-x_{J+1}}.
$$
Here $d$ is a fixed active signed edge or zero. Integer equalities have probability zero by absolute continuity. A crossing exists with probability tending to one. Use arbitrary finite values on failure. Take $p_n$ to be the population lower rank solving the same problem with content $k/n$ and displacement $d$. This exists eventually by interiority, strict monotonicity and continuity of the sliding quantile integral.

**Local lemma.** $Z_n$ and any fixed number of successive gaps around each of $x_{J+1}$ and $x_{J+k+1}$, multiplied by $n$ for the gaps, converge jointly to a uniform phase and independent exponential gaps, all independent. The respective rates are $f(L(d))$ and $f(U(d))$.

*Localization.* Write $j_*=\lfloor np_n\rfloor$ and $D_n=\sup|F_n-F|$. Near the two endpoint ranks the quantiles have a uniformly bounded derivative. Apart from an exponentially small event, in replacing the population window of mass $k/n$ by the block at $j_*$, at most $2nD_n+4$ observations change, all in bounded endpoint neighborhoods. Thus $S_{j_*}-k(\bar X+d)=O_p(\sqrt n)$ by the empirical CDF bound and the ordinary variance bounds for the truncated and overall means. Uniformly near $j_*$ the consecutive differences of $S_j$ are bounded above and below by positive constants except on an exponentially small event. Consequently $J-j_*=O_p(\sqrt n)$. With a finite eighth moment, the same argument using the eighth moments of centered sums gives a tail bound $C u^{-8}$ for $|J-j_*|>u\sqrt n$ on the good quantile event, treating a missing crossing as a deviation of order $n$. Indeed the normalized sums have bounded eighth moments by expansion into products with no singleton indices. The empirical CDF error has a sub-Gaussian bound on the root-$n$ scale.

*Random rank.* Extend the [Stage 8 fractional-weight proof](../../stage8-implementation/rates/agreement.md). Extract a fixed positive uniform mixture component on an interior subinterval and condition on its membership indicators and all remaining observations. With exponentially high probability the number $m$ of uniform observations is at least a fixed positive fraction of $n$. All the blocks and neighboring endpoints within a fixed small rank neighborhood contain these observations strictly inside. This follows by testing counts at fixed points on either side of the component. Those bracketing conditions are observable given the conditioning variables.

Conditional on this information the endpoint gaps are fixed in the neighborhood. Put $Y=(1-k/n)\sum_{\rm uniform} X_i$. For each possible crossing $j$ the values of $Y$ form a cell of length $w_j=x_{j+k+1}-x_{j+1}$, with phase running from one to zero linearly. The cells have disjoint interiors and are consecutive. The conditional density $g$ of $Y$ has supremum and total variation $O(n^{-1/2})$, by unimodality and the uniform convolution bound in Stage 8. Over any consecutive subcollection we may replace $g$ by its value $g_j$ at one end of each cell, with total absolute integral error at most $\max w_j\,\mathrm{TV}(g)$. This proves uniformity of the phase even with any bounded multiplier depending on these fixed gaps and the crossing index.

For the gap law, restrict to $|j-j_*|\le n^{3/4}$, which loses probability $o(1)$. There $w_j\to W$ uniformly in probability (use $U(d)-L(d)$ for $W$). For a bounded Lipschitz test $B$ on the local gap vector, we need the sum of $g_j w_j(B_j-\bar B)$ to vanish, where $\bar B$ is its expectation under the proposed limiting independent exponentials. The sum of weights is bounded by $1+o(1)$ and the sum of $g_j$ is bounded since $w_j$ is bounded below. We may therefore replace $w_j$ by $W$.

Use the uniform spacing representation by independent unit exponentials divided by their common total. This representation can be coupled to the ordered data by multiplying their uniform-scale spacings by an independent gamma total. Each response gap on the strip multiplied by $n$ is its exponential times the corresponding inverse density plus a multiplicative error tending uniformly to zero in probability. For the weighted sum the replacement costs $o_p(1)$, since the weighted sum of the exponentials is bounded in probability by the same partial-sum argument below. The centered tests of the independent exponential blocks have maximal partial sum $O_p(n^{3/8})$ over the strip. To see this, split indices by residue modulo a fixed integer larger than the block length. Within each class the pairs of blocks are disjoint for large $n$ because the two endpoint strips are separated. Apply the independent maximal inequality in each class and add. The same bound holds for centered individual exponentials. Summation by parts now bounds the centered weighted sum by that maximal partial sum times $\sup g+\mathrm{TV}(g)=O(n^{-1/2})$. Independence of gaps and weights was never assumed. Passing to expectations for the original bounded tests proves the lemma.

## 3. The width process at an active edge

At the signed boundary $d=\sigma b$ let rank zero denote the outermost whole block allowed by the corresponding empirical one-sided restriction. Its start is $J$ for $\sigma=1$ and $J+1$ for $\sigma=-1$. Count ranks $r$ outward in direction $\sigma$. Set $Z=Z_n$ on the positive side and $Z=1-Z_n$ on the negative side. At any fixed finite list of such ranks the signed excess of the retained sum over the original boundary is $(r-Z)W+o_p(1)$. This follows by adding the consecutive differences $S_{j+1}-S_j$. Signs are chosen so the excess increases outwards.

The allowable last rank for method $i$ therefore converges jointly with the gaps to
$$
 K_i=\lfloor Z+\alpha_i/W\rfloor
$$
with a common limiting uniform $Z$. For C the added moment at a tight pair follows by solving the centered restriction on this side. For T use both boundary equations with endpoint sums converging to $s(\pm b)$. For $T_1$ use consistency of the winning pair for E. These consistencies follow from uniform convergence of the empirical quantile integrals, continuity near the endpoints and uniqueness. At C's active boundary the chance of a cut within the allowable sums at a knot tends to zero. Indeed only a tight number of neighboring ranks need be checked, because the added moments are bounded in probability and the consecutive differences are bounded below. The moment range introduced by the neighboring gaps is $o_p(1)$ and the limiting phase avoids every fixed threshold. Thus with probability tending to one all relevant feasible knots are tight, and a fractional segment cannot improve on an adjacent feasible whole block. Both rules have many such blocks since $b>0$. A cut at a remote boundary cannot improve a localized optimum.

Write $X_0=0$ and index a two-sided walk by integers with independent increments
$$
 X_r-X_{r-1}\ \sim\ D=\operatorname{Exp}(f_d)-\operatorname{Exp}(f_s),
$$
the two terms independent. In an outward step the shorter expected gap is added to the width and the longer one subtracted. By the local lemma, this walk is the finite-dimensional limit of the block width differences from rank zero multiplied by $n$. It is independent of the limiting phase.

*Localization of the winner.* Consistency confines the winner to a fixed neighborhood of the active side with probability tending to one. More explicitly, for a bounded width competitor the retained fraction $k/n+O(1/n)$ keeps both roots in a compact set with high probability by tightness. The moment correction there is bounded. Thus any limiting pair has admissible population displacement, and the active-edge candidate and uniqueness force the optimal pair. For the tightness of the inward rank distance, on the neighborhood choose two disjoint ranges of positive quantile derivatives ordered as at the active edge. For a deterministic starting index the probability that the block $m$ steps inward has smaller width is at most $C\exp(-a m)$ on the good rank event. The comparison requires the sum of $m$ independent exponentials multiplied by the larger lower derivative bound to be less than a second such sum multiplied by the smaller upper derivative bound. The common denominator cancels and the exponential moment bound holds for some $a>0$ by the strict separation. Make the neighborhood small enough that the two sets of spacings do not overlap.

On $|J-j_*|\le B\sqrt n$, the probability bound after taking the random start is at most $CB\exp(-a m)$ for each fixed integer offset of that start. Indeed the conditional chance of any individual crossing is bounded by $C/\sqrt n$ on the bracketing event and the candidate comparison is measurable under that conditioning. Sum over the possible starting indices. A bounded number of offsets covers all boundary ranks on the localized event. Compare with a feasible full block a fixed number of steps inside the nominal edge. Summing the resulting geometric tail and then letting $B$ increase proves tightness. This argument also handles boundary extensions, since extending one or both roots at a knot only increases its width.

Consequently for a finite collection of methods the joint limits of the winning ranks and scaled widths relative to rank zero are
$$
 B_i=\arg\min_{r\le K_i} X_r,\qquad M_i=\min_{r\le K_i}X_r .
$$
The minimum exists uniquely almost surely by negative mean increments and continuous gaps. Truncating to finitely many ranks and then enlarging the truncation establishes the assertion, including exact agreement events for the integer winners.

The mean of $M_i$ is $E K_i\, E D$ plus an additive constant independent of $i$. This follows by subtracting $X_{K_i}$ and using stationary increments and independence of the phase. Since $E K_i=\alpha_i/W$, subtraction gives (2). For arbitrary coefficients, sort the two cutoffs. The agreement probability conditional on them is
$$
 P\{\min_{1\le r\le K_{\rm large}-K_{\rm small}} S'_r\ge -M\},
$$
where $S'_r$ is a fresh sum of outward increments and $M$ an independent copy of the supremum of this negative-drift walk starting at zero. The empty comparison always succeeds. Indeed $M$ is the depth of the existing best width below the current width at the smaller cutoff.

For $x\ge0$, $P(M>x)=(f_s/f_d)\exp(-(f_d-f_s)x)$. The process $\exp((f_d-f_s)S'_r)$ is a martingale. Stop at the first strict crossing of $x$ or a deterministic horizon. At crossing the overshoot has rate $f_d$ by the exponential lack of memory. On paths without a crossing the stopped exponential is bounded by its level at $x$ and tends to zero as the horizon grows. Taking expectations yields the tail formula and verifies integrability. Thus one additional step improves the minimum with probability
$$
 P(D<-M)=\frac{f_d}{f_d+f_s}\,E\exp(-f_s M)=1-f_s/f_d .
$$
For $r_{ij}\le1$ the two cutoffs differ by one with probability $r_{ij}$ and otherwise coincide. This proves (1).

## 4. Zero nominal allowance

Keep the iid absolutely continuous sampling, finite variance and $k/n\to c$ of Section 1. At $b=0$ suppose instead that the MPI is interior with positive continuous endpoint densities and the interior mixture condition of Section 1. Take a fixed $e>0$ and denote its population MPI endpoints by $L,U$, $W=U-L$. Set
$$
 a=\frac{h|L+U-2\mu|}{W},\qquad
 l=1/f(L),\quad u=1/f(U),\quad
 g=\begin{cases}l&L+U\ge2\mu,\\u&L+U<2\mu.\end{cases}
$$
Mean preservation places $\mu$ strictly inside the interval, so $0\le a<h<1$. Then
$$
\begin{aligned}
 P(T=C),\,P(T=E)&\to(1-2a)_+,\\
 P(C=E)&\to 1-a,\qquad P(T=T_1)\to1 .
\end{aligned}
$$
The limiting distributions of $n(W_E-W_T)$ and $n(W_C-W_T)$ have respective means
$$
 a(l+u)-(2a-1)_+\frac{lu}{l+u},\qquad
 2ag-(2a-1)_+\frac{lu}{l+u}.
$$
Again a finite eighth moment suffices for convergence of the means.

*Proof.* The empirical zero fit is the crossing hull $[x_{J+1},x_{J+k+1}]$. Assume $L+U>2\mu$ and reflect for the opposite sign. The effective displacement for C, multiplied by $k$, tends to $-aW$. Hence by the local lemma its bridge shifts one rank left exactly when the phase $Z$ falls below $a$, up to events of vanishing probability. A vertical cut is negligible as in Section 3. T and $T_1$ use the same limiting two-sided radius $aW$ in these units. They can drop the upper endpoint for $Z<a$ or the lower endpoint for $1-Z<a$. Both neighboring blocks are available on the overlap, and no further block is available in the limit. On the overlap take the larger width reduction. If neither is available T retains the original hull. Thus T and C are equal only on the latter event in the limit. When $a=0$ all the original hulls are retained with probability tending to one.

The two available width reductions scaled by $n$ have independent exponential limits of means $u$ and $l$. If both are available, subtract the smaller one from the sum, giving the first mean formula. C changes the width relative to E on $Z<a$ by the new lower gap minus the old upper gap, of limiting mean $l-u$. Adding $a(l-u)$ yields the second formula and reflection interchanges $l,u$. The gap representation gives convergence in law.

**Consequences.** Exact T and C agreement can vanish even when their widths differ little. Including an extra observation across a dense boundary can have a negligible effect on width. A policy that needs the unmodified empirical zero fit should include it explicitly. There is no inference here for a random budget conditioned on the data forcing the budget to zero.

## 5. From limiting distributions to expected differences

Here are details of uniform integrability used in Sections 1 and 4. They are important because random-rank limits alone do not justify comparing expected widths.

With a finite eighth moment choose a good event whose complement has probability $O(n^{-4})$. Require uniform accuracy within small fixed constants for the empirical CDF, integrated quantile distance and mean, and the mixture count and rank brackets used above. For integrated quantile distance first clip at a fixed large $B$. The clipped error is at most $2B D_n$. The two tail contributions are bounded by the population and empirical averages of $(|X|-B)_+$. Choose $B$ large and use the eighth-moment centered sum bound for the empirical tail. These same conditions can make all localized endpoints lie within chosen fixed neighborhoods. To see this, apply the deterministic convergence and uniqueness arguments above along any hypothetical sequence with the tolerances tending to zero. In particular the active boundary ranks differ by a bounded number of steps on the good event, since their effective moments differ from the original targets by bounded constants and consecutive block sums differ by at least a fixed positive amount. For $b=0$ all winning endpoints are then within a fixed number of adjacent gaps of the original bridge, including any permitted knot extensions.

For positive $b$, intersect the good event with $|J-j_*|\le u\sqrt n$, $u\ge1$. The earlier geometric comparison with $B=u$ bounds the probability that a winner lies more than $u$ ranks from rank zero by $C u\exp(-a_0 u)$, allowing adjusted constants. For winners within that distance, their endpoints are bounded by the extreme spacings over at most $u+C$ steps in each direction, with knot extensions adding at most one step. The probability that the sum of those spacings multiplied by $n$ exceeds $C' u$ on the localized event is at most $C u\exp(-a_1 u)$ for sufficiently large $C'$. In detail, use the same conditional crossing bound and sum over $O(u\sqrt n)$ possible ranks. For each deterministic index restrict the spacing blocks to the fixed local rank neighborhood. Quantile derivatives there are bounded on the good event. The sum of at most $u+C$ unit exponentials has an exponential upper tail at a sufficiently large multiple of $u$, and the probability that their common uniform-spacing denominator falls below $n/2$ is exponentially small in $n$. The comparison can be made on a residual-measurable event by bracketing the entire local strip outside the interior mixture component and comparing the actual local spacings directly. Drop any additional restrictions of the good event before applying the conditional crossing bound. For $u$ above a fixed multiple of $n$ the localized scaled widths already obey the asserted bound.

Combining these bounds with the $C u^{-8}$ localization error gives uniform integrability on the good event. On its complement the widths are bounded by a constant times $1+\max_i|X_i|$. For E, T and $T_1$ this follows immediately. For C use the nominal zero comparator, whose endpoint sum lies in $[-2M,2M]$ with $M=\max_i|X_i|$. Indeed a sum above $2M$ would select the highest $k$ values and thus a nonnegative displacement, contradicting the centered zero equation. The other direction follows by reflection and at least one endpoint lies in the sample range. Cauchy–Schwarz bounds the exceptional contribution to the scaled absolute width difference by $O(n\sqrt n\,n^{-2})=o(1)$. This completes the expectation arguments.

## 6. Exploratory checks

[Code](phase.py) and [table](phase.csv) use independent stream 906. The experiments were designed to examine the formulas, with no reliability claims. Each law uses the same $k=.9n$ for both nominal fits and both direct proposals. This is **not** the scan count of the primary study. Each budget is fixed in response units. At each law and $n$, one sample feeds all paired diagnostics. The 28,000 samples use PCG64 key [31071963,906,law index,n] with 4,000 draws at 500, 2,000 at 5,000 and 1,000 at 50,000. Law indices in order are unit exponential, reverse, lognormal and bounded match. The latter two follow [Stage 7](../../stage7-implementation/theory/scales.py).

The reverse example has a piecewise linear quantile through $(0,0),(.1,.04),(.24,.9),(.9,.933),(1,1.033)$. For every lower rank in the open interval $(0,.1)$, its endpoint quantile derivatives are $.4,1$, so the negative side is strictly active. At $b=.01$ the negative and positive edge sums relative to $2\mu$ are approximately $-.591$ and $-.564$. The centered rule moves the negative edge inward. The direct rule also offers the larger radius suggested by the positive edge on the negative side. Their limiting agreement is only .540, even without clipping.

The following comparisons give observed T and C equality at 50,000 and the theoretical limits. Within each pair the first entry is observed. The interior diagnostic sets $e=2b$ for the stated positive $b$, and the clipped diagnostic sets $e=b$. At zero nominal budget the cap equals the positive $b$ in the table.

| Law | Positive $b$ | Zero | Interior | Clipped |
|:---|---:|---:|---:|---:|
| Exponential | .04 | .321 / .345 | 1 / 1 | .722 / .717 |
| Reverse | .01 | .236 / .238 | .526 / .540 | .752 / .766 |
| Lognormal | .10 | 0 / 0 | 1 / 1 | .521 / .509 |
| Bounded match | .20 | 0 / 0 | .995 / 1 | .423 / .412 |

Agreement can converge much faster than the expected width difference. At $n=500$ for the bounded match even $e=2b=.4$ clipped T in 38.7% of samples and the centered graph cut at least one knot in 44.0%. At $n=50{,}000$ these frequencies fell to 0% and 1.2%. At this larger size the observed mean of $n(W_T-W_C)$ was still $-203$ (Monte Carlo SE 112) versus a zero limit. At zero budget in this law even the estimated scaled mean and SE were $-354$ and 347, respectively, against a limit near $-1$. Rare knot events make plug-in SEs fragile. Avoid extrapolating the second-order coefficients to small samples.

In the CSV, E denotes the original empirical fit, C the centered mode, T the direct fit, and F denotes $T_1$. Pair codes give the subtraction order. The scaled width is $n$ times the paired width difference. The two columns following the agreement estimate are its estimated SE and limiting probability. The two columns after the width estimate are its estimated SE and limiting mean. The last three columns report the incidence of a knot cut on either edge, clipping $R>e$, and the supremum empirical CDF discrepancy of the zero-tilt phase from a uniform distribution. Diagnostics are repeated across pairs. Run from this directory with the Stage 8 Python environment.

~~~bash
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python phase.py
~~~
