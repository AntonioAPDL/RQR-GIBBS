# Exact correspondence and the limits of prior matching

The target here is a **mode in ordered endpoint coordinates**. The loss, subgradient equations and slice construction build on [Stage 1, Theorems 3 and 11](../../stage1/MTI_Stage1.tex) and the [manuscript supplement](../../../../../rqr-gibbs-supplement.tex). All claims in Sections 1–5 are deterministic. For a probabilistic interpretation keep the conditioning inputs, the prior and the measure defining the density explicit.

## 1. The criterion and existence

Write $L<U$, $s=L+U$, $v=LU$, $r_i=x_i^2-sx_i+v$, $l=nq$ with $0<l<n$, and $d$ for the input tilt. Apart from constants the total loss is

$$
 F(l,d)=\sum_i(-r_i)_+ + l v-l(\bar x+d)s.
$$

Use a fixed learning rate $\omega>0$. The generalized posterior density relative to $dL\,dU$ is proportional to $\exp[-\omega(F+P)]$, where $\exp(-\omega P)$ is the prior kernel. Computing the root mode in the chart $(s,v)$ leaves the original objective intact. The density **relative to** $ds\,dv$ includes an extra $1/(U-L)$, so its mode would be a different question.

Assume $P=h(s)-tv$ for a finite differentiable convex $h$. With $w=U-L$, the penalty separates as $h(s)-ts^2/4+tw^2/4$. The prior is proper exactly when $t>0$ and $\exp[-\omega(h(s)-ts^2/4)]$ is integrable on the line. Independent Gaussian roots of common mean $a$ and precision $\lambda$, ordered after drawing, give $t=\lambda/\omega$ and $h(s)=ts^2/2-ta s$. More generally the penalty $A(s-2a)^2/2+B w^2/2$, $A,B>0$, gives $t=2B$ and $h(s)=A(s-2a)^2/2+Bs^2/2$.

**Lemma 1.** Suppose this prior is proper and $0<m=l-t<n$. Then the posterior is proper for every finite $d$. If $m$ exceeds the largest atom count in the sample, a mode exists. A distinct-root pair is a global mode exactly when weights $p_i$ exist with

$$
 p_i=1\text{ inside},\quad p_i=0\text{ outside},\quad
 0\le p_i\le1\text{ at either endpoint},\qquad
 \sum p_i=m,\quad \sum p_i x_i=l(\bar x+d)-h'(s). \tag{1}
$$

*Proof.* Properness and convexity imply $h'(s)\to\pm\infty$ at the corresponding ends of the line. Otherwise a linear upper bound on a tail contradicts integrability. Hence $h$ dominates every linear growth rate. In the entire chart the objective is convex. Using both $(-r_i)_+\ge0$ and $(-r_i)_+\ge-r_i$ gives

$$
 F+P\ge \min(m,n-m)|v|+h(s)-C(1+|s|)\ge c_0(|v|+|s|)-C'
$$

for suitable $c_0>0$. This gives attainment in the chart and integrability in the roots, since $|L|+|U|\le |s|+2\sqrt{|v|}$. At a chart minimum, subdifferentiation gives (1), using the signs of the residuals. If $s^2\le4v$, every residual is nonnegative with possible zeros only at $s/2$. Their count cannot supply the required mass under the multiplicity assumption. Thus the chart minimum is a real distinct-root pair. Conversely a distinct-root optimum lies in the open set $s^2>4v$, so it is a local minimum of a convex function on the unrestricted chart and satisfies (1). These weights certify global optimality. The same necessity and sufficiency at distinct roots hold for $P=0$ without any normalizability assumption. ∎

## 2. Matching the entire decision family

Take $m=k$, $2\le k<n$ an integer, with distinct observations and $0<t<n-k$. Thus $l=k+t$. Write $E(\delta)$ for the set of empirical minimizers of $F(k,\delta)$, and $G(d)$ for the set of root modes of $F(l,d)+P$. Let $b\ge0$ be the empirical allowance.

**Theorem 2.** For any $I=[L,U]$ with sum $s$ define

$$
 d(\delta,s)=\frac{k\delta+h'(s)-t\bar x}{k+t},\qquad
 \delta(d,s)=\frac{(k+t)d+t\bar x-h'(s)}{k}.
$$

Then $I\in E(\delta)$ if and only if $I\in G(d(\delta,s))$. Equivalently,

$$
 \bigcup_{|\delta|\le b}E(\delta)
 =
 \bigcup_{d\in\mathbb R}\{I\in G(d)\ \text{with}\ |\delta(d,s(I))|\le b\}. \tag{2}
$$

*Proof.* Equation (1) is identical on the two sides. For a direct forward certificate, fix $I_*\in E(\delta)$, $s_*=s(I_*)$ and $d_*=d(\delta,s_*)$. As a function of the candidate pair,

$$
 F(l,d_*)+P=F(k,\delta)+h(s)-h(s_*)-h'(s_*)(s-s_*)+\text{constant}.
$$

The extra loss is nonnegative and vanishes at $I_*$. For iid Gaussian roots it equals $t(s-s_*)^2/2$. For fixed $d_*$ every mode minimizes the empirical loss at the indicated $\delta$ and lies on the same supporting line of $h$, so all such modes have the same $h'$ and the same effective tilt. Strict convexity further forces equal sums. ∎

**A two-boundary construction.** One can compute the input band without knowing the selected answer. Sort $x_1<\dots<x_n$. At start $u\in[0,n-k]$ in observation units use $p_i=|[i-1,i]\cap[u,u+k]|$, moment $M(u)=\sum p_ix_i$ and $\delta(u)=M(u)/k-\bar x$. The moment increases continuously and strictly, with slope $x_{j+k+1}-x_{j+1}$ for $j<u<j+1$. Equation (1) forces precisely these contiguous weights. Both fractional endpoints are pinned on an open segment, with sum $x_{j+1}+x_{j+k+1}$. At $u=j$ the whole block has

$$
 L\in[x_j,x_{j+1}],\qquad U\in[x_{j+k},x_{j+k+1}],
$$

where exterior infinities denote open unbounded ends. Every such pair works. Write $S(u)$ for the resulting sum interval. The input band corresponding to this single start is

$$
 D(u)=\{[M(u)+h'(s)]/l-\bar x\ \text{for}\ s\in S(u)\}.
$$

These intervals are strictly ordered as $u$ increases, because $M$ strictly increases and the possible sums are nondecreasing. They fill the line. At knots the sum ranges connect adjacent segment values, and $h'$ is continuous and unbounded in both directions. Solve for the first and last starts $u_-,u_+$ satisfying $|\delta(u)|\le b$, clipping at the extreme starts. The right side of (2) is exactly the union of **all** modes for

$$
 \inf D(u_-)\le d\le\sup D(u_+),\quad d\in\mathbb R.
$$

Conversely, an unadjusted nominal band $|d|\le b$ equals the empirical search over all minimizing pairs with $|k\delta+h'(s)-t\bar x|\le(k+t)b$. Merely changing the endpoints of an empirical tilt range can lose the partial sum restrictions at the two edges.

**Computing the minimum.** For the full match, use the tight hull of positive weights at each start. On a nominal band, intersect the allowable sums with $l(\bar x-b)-M\le h'(s)\le l(\bar x+b)-M$. For tight hull $[A_0,B_0]$, a feasible sum $s$ has minimum width $B_0-A_0+|s-A_0-B_0|$, attained by moving just one endpoint out. Project the tight sum onto the intersection. On open segments the sum is fixed and the moment is affine. This tests all possibilities after sorting. At noninteger $m$ the same algorithm uses both families of knots, where $u$ or $u+m$ is integral. Only an endpoint carrying full weight can move out to the adjacent observation.

The width minima and minimizing endpoint sets in (2) coincide. Taking only the narrowest mode at each $d$ preserves the final minimum and every winning interval, since $\delta(d,s)$ agrees across modes at that input. Choose the least lower endpoint among tied widths, then the smallest absolute **effective** tilt and earliest start if weights are needed. This reproduces [Stage 3](../../stage3/README.md). Reflection exchanges left and right tie rules, as in the [Stage 7 example](../../stage7-implementation/parity/README.md). The full equality holds simultaneously for all $b$, including random allowances from common pilots. It concerns decisions. A data-dependent input reproducing a chosen solution supplies no posterior law for the tilt. The manuscript's finite grid, optimization tolerance, scan offsets and posterior screen can all break the equality.

## 3. The count actually needed for transfer

**Corollary 3.** For distinct observations, any mode in (1) has $\lceil m\rceil\le N\le\min(n,\lfloor m+2\rfloor)$ observations in the closed interval. If $m=k$ and the mode is narrowest at its input, **$N\le k+1$**.

*Proof.* $N-m$ is the sum of unused mass at the two endpoints. Equality to two requires both to be observations with zero weights. Move both inward by the same sufficiently small amount. The sum stays fixed, the zero weights are still valid, and (1) holds at strictly smaller width. ∎

Thus narrowest compensated modes, even at unchanged nominal tilt, and all modes with $l=k$, $0<t<1$, $m>1$, satisfy $k\le N\le k+1$. In fixed-count continuous designs their lower counts give the [scan content protection](../../stage2/scan.md), and their upper counts allow the [Stage 7 local impossibility bound](../../stage7-implementation/theory/minimax.md) and [specific seven-law bound](../../stage7-implementation/family/README.md) under the hypotheses of each result. Check every fallback separately. The sharper cap cannot be imposed on all modes. For $x=(0,1,2,3)$, $k=2$, $s=3$, both $[0,3]$ and $[1,2]$ are modes at the same corrected input. Only the latter is narrowest. At $t\ge1$ the unadjusted count floor need no longer reach $k$.

Only the matched decisions in (2), with the same pilots and tie rules, inherit the empirical profile's exact events, law-specific capacity and width distribution by identity. In particular they cannot improve its failures. The nominal alternatives can choose off-profile intervals, even when they obey the same count bounds.

## 4. Can one leave both inputs unchanged?

**Theorem 4.** Fix $2\le k<n$, $\omega>0$ and one positive finite version of a density on the full ordered plane. Require the tight empirical fit to remain a global root mode of the penalized criterion at the **same** $(k,\delta)$ for every distinct sample and every attainable tilt. The density is constant. Even restricting the requirement to $\delta=0$ rules out a proper density. No differentiability is needed.

*Proof for all tilts.* Fix $L<U'<U$. Choose $k-1$ observations strictly in $(L,U')$, observe both $L,U$, and place any remaining observations outside $[L,U]$. Give $L,U$ weights $\alpha,1-\alpha$ with $0<\alpha<1$, and choose $\delta$ to match that moment. The unique empirical fit is $[L,U]$. By the assumed dominance over $[L,U']$, letting $\alpha\uparrow1$ gives $\pi(L,U)\ge\pi(L,U')$. Indeed both candidates attain the same loss at the limiting tilt since the observation at $U$ now carries zero weight. The endpoints are fixed throughout the comparison. For the reverse comparison change the observed upper endpoint to $U'$ and take $\alpha\downarrow0$. This time the observed upper endpoint becomes interior in the competitor $[L,U]$, so its limiting weight must be one. Interchanging the two ends gives independence of $L$ as well. ∎

*Proof at zero tilt when $r=n-k-1\ge1$.* In the same construction let $S$ be the interior sum. Choose the $r$ exterior points below $L$ with total

$$
 \frac{n}{k}\{S+\alpha L+(1-\alpha)U\}-(S+L+U).
$$

This makes the empirical tilt zero. Such distinct points exist for $S$ sufficiently close to $(k-1)L$ and $\alpha$ sufficiently close to one, since the limiting total is $rL-(U-L)<rL$.
For the reverse comparison first restrict the step size to $r(U-U')<U'-L$. Observe $U'$ instead, choose the interior points close to $U'$ and let $\alpha\downarrow0$. The displayed exterior sum with $U'$ in place of $U$ approaches $rU'+(U'-L)>rU$, so choose all exterior points above $U$. The differences in loss converge to zero in each direction since the exterior points contribute zero to the hinge terms and the sample mean tends to the limiting weighted mean. The inward inequality holds without a step restriction. The outward inequality extends to arbitrary pairs by partitioning $[U',U]$ into steps of length less than $(U'-L)/r$. Reflect the construction to vary the lower endpoint. Thus the density is again constant. ∎

*Proof at zero tilt when $n=k+1$.* For any center $z$ and width $w>0$ take $n$ equally spaced points spanning the interval. Half weights at the ends give the unique zero-tilt fit. Write $g(z,w)$ for the log density at its roots. Comparing two widths $w,w'$ at the same center using each sample in turn yields

$$
 |g(z,w)-g(z,w')|\le \omega n |w^2-w'^2|/4,
$$

since the check loss is 1-Lipschitz and the product residual changes by that common magnitude. Similarly, comparing centers at the same width gives
$|g(z,w)-g(z',w)|\le\omega n(w|z-z'|+|z-z'|^2)$,
using $|x_i-z|\le w/2$ for the first sample and the analogous bound for the second. At each center $g$ has a finite limit as $w\downarrow0$. The limiting function changes by at most $\omega n |z-z'|^2$, hence is constant by partitioning a segment into arbitrarily many equal steps. The first inequality now gives a uniform positive density floor on the infinite strip $0<w\le1$, impossible for a proper prior. ∎

These are universal requirements. The proof permits neither a sample-dependent density nor a different prior for each input tilt in the all-tilts argument. It concerns ordinary pointwise modes of the specified density version. It imposes no obstruction to approximate matching, restricted supports or a distributional approximation.

## 5. Three default choices and an explicit example

**Flat ordered-root measure.** For $0<l<n$, let $K$ be the polygon of pairs $(\sum p_i,\sum p_i x_i)$ for $0\le p_i\le1$ and set $y=(l,l(\bar x+d))$. The flat posterior is proper exactly when $y$ belongs to the two-dimensional interior of $K$. For distinct samples this is strict feasibility of the retained mean. At a rank knot inside the feasible range propriety still holds.

*Proof.* Put $z=(-v,s)$. The hinge sum gives
$$
 F(l,d)=\sup_{0\le p_i\le1}
 \left[( (\sum p_i,\sum p_i x_i)-y)\cdot z-\sum p_i x_i^2\right].
$$
An interior ball gives $F\ge c_0\|z\|-\sum x_i^2$, sufficient by the root bound in Lemma 1. Otherwise take a separating unit vector $u$ with $\sup_{a\in K}(a-y)\cdot u\le0$. Its second component cannot vanish because $0<l<n$. On the strip $z=R u+\xi u^\perp$, $R$ large, $|\xi|\le1$, the loss is bounded above. The discriminant $s^2-4v$ is uniformly of order $R^2$ and positive there. Root area on the strip is $dR\,d\xi/\sqrt{s^2-4v}$. The integral diverges at least logarithmically. This also covers ties, noninteger mass and lower-dimensional polygons. ∎

**Proper plateau.** A prior attaining its maximum on a prespecified bounded region keeps every empirical minimum on the plateau. When there is one such minimum, its penalized minimizer set is the empirical minimizing set intersected with the prior maximum set. For support $[A,B]$, use the uniform prior on $A\le L<U\le B$. Alternatively use a full-support kernel $\exp[-c_1\{\operatorname{dist}(L,[A,B])^2+\operatorname{dist}(U,[A,B])^2\}]$, $c_1>0$. Its tails dominate the linear tilt. Every empirical tight hull on that support survives, even though some extended fits can disappear. A plateau fitted to the observed range uses the sample.

**Diffuse independent Gaussian priors.** At fixed attainable input let $Q=((L-a)^2+(U-a)^2)/2$. Every minimizer of $F+tQ$ has $Q\le Q_*$ and loss excess at most $t Q_*$, with $Q_*$ the least $Q$ among empirical minima. For distinct samples and integer $k\ge2$, the latter minima are either a single pair or the closed rectangle of Section 2. Their least-penalty pair is unique by Euclidean projection, even for an unbounded rectangle. For sufficiently small $t$ Lemma 1 applies. Compactness, continuity and the exclusion of collapsed chart minima give convergence to that projected pair. It can be wider than the tight hull. At fixed $\omega$ and a proper flat update, dominated convergence gives total variation convergence to the flat posterior as $\lambda\downarrow0$. At an improper flat update the unnormalized integral tends to infinity and the posterior mass of every compact set tends to zero. Sending $\omega$ to infinity at fixed $\lambda$ also shrinks $t$ but changes the temperature of the entire loss.

**Example.** Take $x=(10,11,12,13)$, $k=2$, $a=0$ and $d=0$. The empirical minimum set is $[10,11]\times[12,13]$ in root coordinates and its tight hull is $[11,12]$. The following are narrowest modes, with certificates in data order.

| $l$ | $t$ | input $d$ | roots | weights |
|---|---|---|---|---|
| $2$ | $1/4$ | $0$ | $[8,11]$ | $(1,3/4,0,0)$ |
| $9/4$ | $1/4$ | $0$ | $[8.5,11]$ | $(1,1,0,0)$ |
| $9/4$ | $1/4$ | $23/18$ | $[11,12]$ | $(0,1,1,0)$ |
| $2$ | $0<t<1/6$ | $0$ | $[10,12]$ | $(5t,1,1-6t,0)$ |

Strict convexity fixes the sum. In the first and last rows fractional weights pin at least one root. In each middle row the displayed sum and the tight block give the projection of Section 2. The corrected input $23/18$ exceeds the largest unpenalized empirical tilt $5/6$ at mass $9/4$. Restricting inputs to that latter tilt range would exclude **every** mode with the desired roots at that mass and penalty. Shifting both data and prior location by the same constant preserves the loss and penalty in translated roots and leaves the corrected input unchanged. Holding the prior center fixed while translating the data does not.

## 6. Scope at ties and boundaries

With repeated observations, aggregate equal values and their available weights. If the largest multiplicity is strictly below the effective mass, every slice spans different values and its moment remains strictly increasing off knots. At a cut through an atom a root must stay at that value. If adjoining ordered copies coincide, a nominal extension gap has length zero. Section 2 still holds with these conventions. The upper count bound in Section 3 uses distinct values. With ties the unused mass can be as large as the total multiplicity at the two boundaries.

If a single atom can carry the mass, the forced distinct-root problem can lose a narrowest fit. With all observations equal to $a$, zero tilt and $0<m<n$, flat empirical fits with one root at $a$ and the other arbitrarily close attain the minimum, but width zero is excluded. With iid Gaussian roots centered at $a$ and $0<l-t<n$, the objective infimum occurs only at the collapsed pair in the closure. This follows from nonnegativity of the untilted check loss and strict prior minimization at collapse. Distinct modes then fail to exist. The equation-based correspondence still holds pair by pair where modes exist. A closed-root convention changes the decision problem. Finally, $k=n$ or $k+t\ge n$ precludes the proposed positive compensation within $q<1$. No implicit clipping is justified.

### Proof checks

Run `python3 theory/exact_checks.py` from the implementation directory (Python 3.10 or newer). The [rational checks](exact_checks.py) exercise 20 Gaussian certificates, 468 nested zero-tilt comparisons and 378 knot bands for nonlinear $h$, including a derivative with a flat segment. The comparisons verify the necessity of changing the endpoint weight limit from zero to one when the direction reverses. These finite checks supplement the arguments above.
