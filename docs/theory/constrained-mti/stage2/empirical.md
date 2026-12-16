# Exact empirical MTI and the ordinary retained mean

This note audits the unpenalized intercept-only loss in [Stage 1](../stage1/MTI_Stage1.tex). It establishes when requiring the ordinary retained mean makes any difference. The answer depends on the scale of the allowance. Theorem 3 treats a narrow band of order $1/n$. It concerns the observed mean only. Population protection poses a separate problem at the larger $1/\sqrt n$ scale.

## 1. All fixed-tilt solutions, including atomic data

Let $x_1<\cdots<x_H$ denote the distinct values with positive capacities $a_i$. Their sum of capacities is $n$ and $\bar x=\sum a_ix_i/n$. Counts are the main example. Real weights also work. Set $0<m<n$, $q=m/n$, $y=\bar x+\delta$, $s=L+U$ and $v=LU$ for $L<U$. Write $r_i=(x_i-L)(x_i-U)$ and $\rho_q(r)=qr+(-r)_+$. The loss is

$$
\mathcal L_\delta(s,v)=\sum_i a_i\rho_q(r_i)-m\delta(s-2\bar x).
$$

On the cumulative capacity axis $[0,n]$ let $X$ be the step function taking value $x_i$ on cell $i$. Define $w_i(t)$ as the length of overlap of that cell with $[t,t+m]$, $0\le t\le n-m$, and $d(t)=m^{-1}\int_t^{t+m}X(z)\,dz-\bar x$.

**Theorem 1.** A minimum exists precisely for $d(0)\le\delta\le d(n-m)$. For such $\delta$ choose any $t$ with $d(t)=\delta$. The aggregate allocations $w_i=w_i(t)$ are unique. All distinct-root minimizers are given by

* $[L,U]$ contains every atom with positive allocation.
* Every atom strictly inside $[L,U]$ has its full capacity allocated.

Consequently, the minimum-width solution is the positive support hull when that hull has two different endpoints. A partially allocated extreme must be a root. A fully allocated extreme may be extended outward as far as the next unused atom, including that atom, or arbitrarily far if there is none. If the positive support is a singleton, minimizers exist but the infimum of their widths is zero and unattained. When coincident roots are permitted the singleton itself attains zero. A program returning this hull should identify that convention.

**Proof.** The image of the distinct-root coordinates is the open set $s^2>4v$. In $(s,v)$ the criterion is convex on the full plane. Every distinct-root minimum is therefore stationary, and the subgradient equations are sufficient as well as necessary. Since $a_i\rho_q(r_i)=\max_{0\le w_i\le a_i}(q a_i-w_i)r_i$, these equations require

$$
\sum w_i=m,\qquad \sum w_ix_i=my,\qquad
w_i=a_i\ \text{inside},\qquad w_i=0\ \text{outside},
$$

with either endpoint allocation allowed throughout its box. All feasible allocations of the first two moments give the affine lower bound

$$
\mathcal L_\delta(s,v)\ \ge\
q\sum a_ix_i^2+2m\delta\bar x-\sum w_ix_i^2 .
$$

The smallest and largest feasible means follow by filling capacities from the left and right. The slice mean is continuous and nondecreasing, attaining both bounds. For any prescribed feasible mean its slice attains equality in the display at the hull. For a singleton take the atom as the left root and a second root immediately to the right, with no other atom in between. This also gives equality. Thus the slice minimizes the allocated second moment. Every optimal allocation must attain equality at the constructed roots. This fixes all allocations except possibly at those two endpoints. The two moment equations fix the remaining values uniquely. Equal-valued observations may share their aggregate allocation in many ways. Applying the equality conditions to any pair of roots gives the asserted characterization.

For a target $y$ above the maximum take $s=T,v=Tz$ with $T\to\infty$ and $z$ the upper filling cutoff. Then

$$
\lim_{T\to\infty}\mathcal L_\delta(T,Tz)/T
=m(z-y)+\sum a_i(x_i-z)_+=m(\bar x+d(n-m)-y)<0 .
$$

The roots are distinct for large $T$. Reflection handles targets below the minimum. Thus an infeasible tilt yields an unbounded problem. At the boundary $m=n$, the only feasible tilt is zero and the minimum-width hull is the full range, again with the singleton qualification. $\square$

**Computing the entire band profile.** For $|\delta|\le e$ minimize the hull width over feasible slices. Break at the cumulative capacities, those capacities minus $m$, and the two domain endpoints. Between knots the hull stays fixed, $d$ is affine and a neighboring knot can only shorten the hull. If neither neighboring knot qualifies while an interior point does, monotonicity places a zero on this piece. Even if a knot qualifies, an interior zero can win a tie for least absolute tilt. Thus all knots plus one zero suffice for the minimum, with ties resolved by smallest lower endpoint, then smallest absolute tilt. A flat zero segment has the same allocation throughout by Theorem 1. Sort the absolute knot displacements by merging the two monotone lists away from zero, process equal thresholds together and update the incumbent. The resulting frontier is right-continuous, nonincreasing and takes linear work in $H$ after sorting, ignoring arithmetic bit costs. To recover *all* optimal tilts, intersect each piece's feasible subsegment with the set of winning hulls, checking endpoints separately. Flat stretches in $t$ need not identify a unique start.

**Rounding.** Let $N$ be the closed mass of the positive support hull and $W$ its width. The ordinary mean differs from the fractional mean by at most $(N-m)W/N$, by mixing in the unused portions. For distinct unit capacities $N-m<2$. With ties the correct upper bound uses the combined capacities of the extreme atoms, counted once for a singleton. A generic $2/n$ bound on the probability discrepancy fails when a boundary has substantial mass. The continuous-sampling theory requires a separate argument before it can be transferred to rounded observations.

**Interpretation.** Comparing the minimized loss across $\delta$ includes a tilt-dependent constant. The band procedure compares widths across the fixed-tilt fits. Neither a Gaussian penalty nor a regression design is covered by this unpenalized calculation. See the [prior work and duality audit](../stage1/empirical_prior.md) for the connection to atomic shadows and regression quantiles.

## 2. The strongest whole-block comparison

Return to row counts, with ties aggregated when present. Define three widths using closed intervals and displacement from the full sample mean.

| Width | Feasibility criterion |
|---|---|
| $W_A$ | The fractional slice has mass $m$ and absolute displacement at most $e$. Measure its positive support hull. |
| $W_B$ | The interval retains at least $\lceil m\rceil$ observations and its ordinary mean satisfies the band. |
| $W_C$ | As for B, but with exactly $\lceil m\rceil$ observations. Assign infinity to an empty feasible set. |

**Theorem 2.** Always $W_A\le W_B\le W_C$. For distinct observations and integer $2\le m=k<n$, let $M_n$ be the minimum excess count above $k$ among all feasible B intervals, irrespective of width.

1. If $M_n=0$, A, B and C have exactly the same minimizing hulls.
2. If $M_n\ge1$, A is a unique $(k+1)$-point hull contained in every feasible B interval. In particular $W_A=W_B$ if and only if $M_n\le1$.

**Proof.** Tighten each B interval to its retained points. Sliding a mass-$m$ slice within its capacity range yields a continuous range of means between the bottom and top fractional averages. These bracket its ordinary mean. This gives an A candidate inside the B interval. The second inequality holds by inclusion.

For distinct ordered rows $x_1<\cdots<x_n$ let $D_j$ be the displacement of rows $j,\ldots,j+k-1$. Then $D_{j+1}-D_j=(x_{j+k}-x_j)/k>0$. A noninteger slice start interpolates two adjacent $D_j$ and its hull contains both $k$-blocks. If one whole block anywhere qualifies, every admissible fractional slice must have at least one qualifying neighbor. Otherwise its neighbors would strictly straddle the entire band, precluding every admissible whole block. Hence every wider admissible hull contains a strictly shorter feasible $k$-block. The same holds for B by the sliding argument. This proves claim 1.

In the other case there is a unique $j$ with $D_j<-e\le e<D_{j+1}$. Every feasible slice then has hull $[x_j,x_{j+k}]$. Every B candidate contains that hull, and any strict enlargement has greater width. A feasible $(k+1)$-block must therefore coincide with the hull. This proves claim 2. $\square$

**Consequences.** A simple sufficient condition for agreement of all three is $2ke\ge x_n-x_1$, because the two adjacent block means bracketing zero are separated by at most $(x_n-x_1)/k$. For deterministic $k,e$ and iid continuous observations,

$$
P(M_n>0)\le P(\max_i |X_i|>ke)\le nP(|X|>ke).
$$

For fixed $e>0$, $k/n\to c>0$ and $E|X|^p<\infty$, $p\ge1$, the bound is $o(n^{1-p})$ by truncation. With a finite first moment, $\max_{i\le n}|X_i|/n\to0$ almost surely by the tail sum criterion and Borel–Cantelli. The equality therefore holds eventually almost surely **simultaneously** over $k/n\ge c_0>0$ and $e\ge e_0>0$, including data-dependent choices in this region. This statement concerns equality at identical fitted counts and budgets. It gives no protection for population means or for an adaptively calibrated confidence statement.

**Computation of B.** For each left endpoint, start with the shortest right endpoint meeting the count bound. Increase the right endpoint if required to reach the lower mean limit. If that first qualifying endpoint exceeds the upper mean limit, this left endpoint cannot work. For a linear scan after sorting, initialize the right pointer at the last atom. At the next left endpoint raise it only as needed for the count, then decrease it as far as both count and lower mean permit. An endpoint that met the lower mean stays above it after removing smaller atoms and adding larger ones. If even the last endpoint falls short, leave the pointer there and move the left endpoint forward. The minimum right index required by the count is nondecreasing, so the sum of upward increments is at most $H$. The total downward movement is at most $2H$. Prefix sums give constant work per comparison. The complete search for B is thus also linear after sorting.

**Counterexamples.** All entries use closed membership. In the last row $T\ge10$.

| Sample | $m$ | $e$ | $W_A$ | $W_B$ | $W_C$ |
|---|---:|---:|---:|---:|---:|
| $0,0,1,4,5$ | 2 | $3/2$ | 1 | 3 | 3 |
| $0,1,3$ | $3/2$ | $2/3$ | 1 | 2 | 2 |
| $0,1,2,10$ | 2 | $1/10$ | 9 | 10 | $\infty$ |
| $-T,0,1,2,T+3/2$ | 2 | $1/20$ | 2 | $2T+3/2$ | $\infty$ |

In the first row the hull $[0,1]$ retains both zeros. In the second, a mass-$3/2$ slice over $[0,1]$ can average $2/3$. In the third, weights $(0,11/18,1,7/18)$ balance the full mean $13/4$ while the hull averages $13/3$. The final sample averages $9/10$. No interior whole block of length at least two qualifies, and retaining only one remote point drives the mean outside the band. The width ratio can be arbitrarily large, but the narrow interval violates the ordinary mean requirement. At $e=0$ an absolutely continuous sample almost surely has no proper nonempty subset with exactly the full mean, by the finite union of the corresponding hyperplanes.

## 3. When fractional fitting changes the result

The following derivation concerns the empirical mean filter in a band so small that the grid of possible whole-block means is visible. It does not rely on the random-walk result in Stage 1.

**Theorem 3.** Let the data be iid with finite first moment and a positive continuous density on the interior of an interval support, with no other mass. Let $k/n\to c\in(0,1)$ for deterministic integer counts. Write $[a,b]$ for the mass-$c$ population mean-preserving interval, $w=b-a$, $\mu=EX$ and $\theta=(b-\mu)/w\in(0,1)$. Suppose $e_n\ge0$ and $ne_n\to_p h\in[0,\infty)$, with $h$ constant. Set $t=ch/w$. For fixed integer $d\ge0$,

$$
\lim_n P(M_n\le d)
=\left|\bigcup_{l=0}^d\{z\in[0,1)\,:\,\operatorname{dist}(z-l\theta,\mathbb Z)\le t\}\right|,
$$

where the right side denotes length. In particular,

$$
\begin{aligned}
P(W_C<\infty)&\longrightarrow \min(1,2t),\\
P(W_A<W_B)&\longrightarrow(\theta-2t)_+ +(1-\theta-2t)_+ .
\end{aligned}
$$

If $ne_n\to_p\infty$, all three widths coincide with probability tending to one. In this last case only $k/n\to_p c$ is required, and the count can be random.

### Proof

**Localize the zero.** There is almost surely a unique adjacent pair $D_J<0<D_{J+1}$ for any fixed $k<n$. Let $u$ be the population starting rank of the MPI. The moving quantile average at mass $c$ increases strictly from below $\mu$ to above it, hence $0<u<1-c$. The sample quantile converges in $L^1(0,1)$ almost surely. Indeed clipping at $\pm K$ gives bounded convergence and the strong law controls the discarded mean absolute tails, which vanish as $K$ increases. This yields uniform convergence of moving averages at mass $k/n$ by absolute continuity of the population integral. Consequently $J/n\to_p u$, and $x_J\to_p a$, $x_{J+k}\to_p b$ by continuity at both interior ranks. The zero-crossing gap obeys

$$
n(D_{J+1}-D_J)=\frac nk (x_{J+k}-x_J)\ \longrightarrow_p\ w/c.
$$

This proves the case $ne_n\to_p\infty$, even with random counts, since some neighboring block must then qualify.

**A uniform interpolation fraction.** Define $\lambda_n=-D_J/(D_{J+1}-D_J)$. We show $\lambda_n\Rightarrow U[0,1]$ for deterministic $k$. There is a compact nondegenerate interval $[z,z+L]$ in the support strictly above $b$. The density is bounded below there by a positive constant. Write the law as a mixture with fixed weight $\pi>0$ on a uniform component over this interval and the remaining weight on a residual law. This is a proof device. Condition on all component labels and the observations from the residual law. The missing sum $S$ is a sum of $N$ iid uniforms of length $L$, with $N/n\to_p\pi$.

Take a small fixed neighborhood of $u$ in which every proposed upper endpoint rank stays strictly below $F(z)$. With probability tending to one, all $k$-blocks there and their immediate neighbors end below $z$ and the consecutive gaps $n(D_{j+1}-D_j)$ are bounded by a constant. This event is determined by the conditioning variables. Indeed, the number below $z$ is known and all those order statistics are observed. Uniform consistency on compact interior rank sets gives the gap bound. On this event let $R$ denote the sum of the observed residual values and let $T_j$ be $n$ times the $j$th block mean minus $R$. Then $D_j=(T_j-S)/n$. The consecutive crossing cells $[T_j,T_{j+1})$ are fixed given the conditioning information and have bounded lengths. Inside each cell $\lambda_n=(S-T_j)/(T_{j+1}-T_j)$ up to null endpoints.

The conditional density $f_N$ of $S$ has total variation on the line $O(N^{-1/2})$. After centering, repeated convolution with a symmetric uniform density preserves symmetry and unimodality. Indeed the derivative of a moving integral at a positive point compares two values of the preceding density, the right one at a weakly greater absolute distance. Hence the total variation equals twice the maximum. Fourier inversion bounds the maximum by a constant times $L^{-1}\int_{\mathbb R}|\sin v/v|^N\,dv$. This is $O(N^{-1/2})$ for large $N$ by a Gaussian bound near zero, a geometric bound on a compact set away from zero, and integration of $|v|^{-N}$ beyond 2.

For $s\in[0,1]$, on each cell the probability of its first fraction $s$ differs from $s$ times the cell probability by at most cell length times density oscillation there. Summing over disjoint cells bounds the error by the largest length times the total variation. It vanishes after removing the conditioning, with the error bounded by one on exceptional events. The crossing lies in the chosen neighborhood with probability tending to one. Thus $P(\lambda_n\le s)\to s$. The argument requires neither a density for a randomly selected order-statistic spacing nor independence between the crossing and the local grid.

**Count the eligible blocks.** The nearest $k$-block mean is within $e_n$ precisely when $\min(\lambda_n,1-\lambda_n)\le e_n/(D_{J+1}-D_J)$. This produces the circle arc centered at zero. If no such block qualifies, Theorem 2 forces every qualifying $(k+l)$-block, $l\ge1$, to contain $[x_J,x_{J+k}]$. Such a block is obtained by adding $r$ points on the left and $l-r$ on the right of the original $k$-block starting at $J$, for $0\le r\le l-1$. All of them exist with probability tending to one for each fixed $l$. Its displacement $D_{J-r,k+l}$ satisfies

$$
\begin{aligned}
(k+l)D_{J-r,k+l}
 &= k D_J + r(a-\mu)+(l-r)(b-\mu)+o_p(1)\\
 &= w(l\theta-r-\lambda_n)+o_p(1).
\end{aligned}
$$

The first equality uses convergence of the finitely many neighboring order statistics and of the full mean. For $0\le\lambda_n\le1$, possibilities $r<0$ or $r\ge l$ in the circle representation can only give points already covered by the arc at zero, since $0<l\theta<l$. Multiply the allowance by $(k+l)/w$ and take the union over $l=0,\ldots,d$. A uniform variable gives zero mass to all limiting boundaries, even for $t=0$. The union probability therefore converges to the stated length. The first two formulas use Theorem 2 with $d=0,1$. $\square$

### Implications and limits

* At a fixed positive fitted allowance or one of order $1/\sqrt n$ with positive limiting coefficient, ordinary $k$-blocks suffice with probability tending to one. At $e_n=o_p(1/n)$, $M_n$ diverges in probability. Fractional fitting solves a genuine discreteness problem at this latter scale.
* For $t>0$ and irrational $\theta$, finitely many arcs cover the circle. Indeed the pigeonhole principle gives an integer multiple of $\theta$ within any prescribed positive distance of an integer, without equality. Its successive multiples traverse a full turn in steps of that size, so a finite prefix is a $t$-net. For rational $\theta=p/q$ in lowest terms the eventual covered length is $\min(1,2qt)$. When $2qt<1$, the sequence $M_n$ is not tight. For symmetric laws $\theta=1/2$ and $t<1/4$, the probability limit for every fixed $d\ge1$ is $4t$. This is a statement about fixed count increments followed by a limit in $d$. It gives no approximation uniform over nearly rational parameters or growing $d$.
* $M_n$ is the least additional count needed for feasibility. The narrowest feasible B interval need not have that count. The proof does not yield a limit for the width gap itself. At an empirical allowance of order $1/n$, sampling noise in the population displacement can dominate the entire band.
* The uniform phase is related to classical results for [sums modulo one](https://arxiv.org/abs/math/0607686), but the crossing grid here is random with unequal cells. The coverage lengths are elementary circle geometry related to the [three-gap theorem](https://doi.org/10.1017/S1446788700031062). Neither reference is needed to prove Theorem 3. The result is a research derivation awaiting review. No priority claim is made.

## 4. Reproducible checks

Run [empirical.py](empirical.py) with Python 3 and NumPy. The option --exact-only uses the standard library. Rational tests enumerate all nondecreasing samples of sizes 3 through 6 over integers 0 through 5, masses from $3/2$ through $n$ in half steps, and $4/3$. The checks compare the knots and zero to an independent endpoint allocation search, enumerate aggregate LP vertices using the two moment equations and all other coordinates at box bounds, and enumerate ordinary closed intervals. Tests include all threshold values and each intervening midpoint.

| Exact test | Cases passed |
|---|---:|
| Sample and mass combinations | 8,512 |
| Allocations with unique aggregate LP optimum and primal equality | 45,320 |
| Band comparisons, including tied samples | 74,932 |
| Distinct integer-mass band comparisons | 484 |
| Of those, cases with finite $W_C$ | 354 |

Four further regressions verify the preceding counterexamples, using $T=100$ in the last. The program tests the width and endpoint ordering and verifies mandatory containment of A when C fails. These tests concern finite input sets.

**Independent simulation of Theorem 3.** Each row uses 4,000 fresh samples with $c=.8$, $k=nc$ and $e_n=.12w/(cn)$. Each sample scans all whole blocks of counts $k$ through $k+4$. For Uniform$(0,1)$, $w=.8$ and $\theta=.5$. For unit exponential data, $w=2.9130$ and $\theta=.7141$, computed from $p\log p=(p-c)\log(p-c)$ for $p=1-u$. The final column is the Kolmogorov distance from the empirical interpolation fractions to uniformity.

| Law | $n$ | $P(W_C<\infty)$ | $P(W_A<W_B)$ | $P(M_n\le4)$ | Distance |
|---|---:|---:|---:|---:|---:|
| Uniform | 200 | .2390 | .5230 | .5810 | .0132 |
| | 2,000 | .2363 | .5218 | .5155 | .0149 |
| | 10,000 | .2323 | .5203 | .4953 | .0141 |
| | Limit | .2400 | .5200 | .4800 | 0 |
| Exponential | 200 | .2435 | .5203 | .8978 | .0107 |
| | 2,000 | .2428 | .5188 | .9078 | .0093 |
| | 10,000 | .2500 | .5105 | .9188 | .0105 |
| | Limit | .2400 | .5200 | .9083 | 0 |

The maximum binomial Monte Carlo standard error is .00791. At $n=200$ the uniform-law chance of finding a feasible block within four extra observations is about ten percentage points above its limit. The distribution of the interpolation fraction alone is a poor diagnostic of the multi-count approximation. The simulations do not test a population coverage guarantee.

## 5. Audit of the population and scoring arguments

Under the continuous interval-support assumptions of Theorem 3, every larger-mass finite interval contains a strictly shorter mass-$c$ interval of the same conditional mean by the sliding argument. The derivative of the mass-$c$ mean in starting rank is $W_c/c>0$ in the interior. Thus an attainable prescribed mean gives a unique starting rank. Positive density identifies the two tight endpoints. At a support boundary an outward extension through a zero-mass region leaves the first-order equations unchanged, so uniqueness requires the tight-hull convention. The first moment suffices for loss contrasts centered by $\rho_c(X^2)$, by Lipschitz continuity. An uncentered finite risk can require a second moment.

The [smooth nonelicitability argument](../stage1/empirical_prior.md) survives an independent sign and domain check. For its odd perturbation the right tail loses mass at smaller positive locations and gains the same mass farther out. Its positive first-moment change $B$ gives an interior mean change of $-2tB/c$. A common positive rescaling makes the lower band bind at the second endpoint law. At that window $f_t(-b)>f_t(b)$, so the width derivative with respect to the starting rank is positive. Strict log concavity puts the entire feasible set to the increasing side there. At intermediate mixtures the same window has slack, and shifting left lowers the width. The common interval is therefore the unique optimum at both endpoint laws and is suboptimal at their mixtures. Linearity of expected score precludes a strictly consistent one-observation score for these endpoints under the stated integrability assumptions. The construction uses a common absolute allowance, leaves the fixed-tilt loss intact and does not settle every standardized allowance or augmented report.
