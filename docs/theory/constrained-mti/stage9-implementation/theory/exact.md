# Empirical allowances induced by midpoint regularization

The direct rule uses the two displacement boundaries of the centered problem. It visits a **consecutive part of the original empirical path** as the nominal allowance varies. At high retained fractions, an expansion can admit at most one whole window on each side. A contraction can remove many.

## 1. From a midpoint penalty to a signed displacement graph

Let $x_1\le\cdots\le x_n$ have mean $\bar x$ and largest multiplicity less than an integer $2\le k<n$. The count upper bounds below use distinct observations. Write $I=[L,U]$, $s=L+U$ and $|I|=U-L$. Use the penalty
$$
 A(s-2a)^2/2+B(U-L)^2/2,\qquad
 h=A+B,\quad t=2B,\quad \ell=k+t<n .
$$
Here $h$ is the plan's constant $H$, leaving $H(r)$ for the empirical interval. Assume $A,B>0$. The experiments take $A=1/2$, $B=1/8$, $h=5/8$, $t=1/4$.

In $(s,LU)$ the penalty is $hs^2/2-2Aa s-tLU$ up to constants. The [Stage 8 global mode equations](../../stage8-implementation/theory/exact.md) at nominal input content $\ell/n$ and tilt $d$ require fractional mass $k$ and retained sum $\ell(\bar x+d)-hs+2Aa$. Thus a minimizing pair at empirical displacement $\delta$ is a mode at those nominal inputs exactly when
$$
 \ell d=k\delta+h(s-2\bar x)+2A(\bar x-a). \tag{1}
$$
This uses the mode in ordered endpoint measure. A translation by $z$ of both data and roots at fixed $a$ adds $2Az$ to the right side. Fitting the translated sample and undoing the translation is therefore equivalent to shifting the original input band by $-2Az/\ell$. Co-translating $a$ eliminates the effect. Under $y=c x+z$ for $c\ne0$, transform $a$ the same way, signed displacements by $c$, and widths and budgets by $|c|$. Keep $A,B$ fixed in loss units by dividing both precision parameters and learning rate by $c^2$. Equation (1) then transforms exactly. Reflection exchanges left and right tie conventions.

Hereafter $a=\bar x$. The resulting empirical constraint uses the data to choose the center. It requires no interpretation as independent prior information.

### Graph construction

A sorted window covers $[u,u+k]$ with observation $i$ occupying $[i-1,i]$. Write $J=n-k$. Its displacement at integer start $j$ and the increments are
$$
 \delta_j=k^{-1}\sum_{i=j+1}^{j+k}x_i-\bar x,\qquad
 k(\delta_{j+1}-\delta_j)=x_{j+k+1}-x_{j+1}>0 .
$$
Displacement interpolates linearly between knots, with $\delta_0<0<\delta_J$. Each empirical minimizing pair has these contiguous weights after grouping equal observations, since interior observations have full weight and only boundary values can split. Strict increase identifies the start. Denote the tight hull of the positive weights by $I_\delta$. At $\delta_j$ it is $[x_{j+1},x_{j+k}]$. The set of minimizing sums is
$$
 S(\delta_j)=[x_j+x_{j+k},x_{j+1}+x_{j+k+1}]
$$
using $x_0=-\infty,x_{n+1}=\infty$ for open unbounded ends. Each root can extend through its adjacent gap. A cut through an atom has zero extension on that side. For $\delta_j<\delta<\delta_{j+1}$ both roots are pinned at $x_{j+1},x_{j+k+1}$ and $S(\delta)$ contains just their sum.

The possible nominal inputs at displacement $\delta$ form
$$
 \mathcal D(\delta)=\{[k\delta+h(s-2\bar x)]/\ell:s\in S(\delta)\}.
$$
These intervals are strictly ordered and fill the line. The sum on each open segment connects the limiting sums of the adjacent knots. Thus each $d$ determines a single displacement $g(d)$. On a knot interval $g$ is constant. On a segment with sum $s$,
$$
 g(d)=[\ell d-h(s-2\bar x)]/k .
$$
The function is continuous, nondecreasing and piecewise affine. A binary search among the upper ends of $\mathcal D(\delta_j)$ followed by one interval test evaluates $g$. When a nominal band cuts a knot, only part of its sum interval may survive.

## 2. Attainable actions and allowance increments

Write $H(r)$ for the narrowest $I_\delta$ with $|\delta|\le r$, tied to the left, and $W(r)=|H(r)|$ for every $r\ge0$. Write $C(b)$ for the narrowest centered fit over $|d|\le b$ with the same tie rule and $V(b)=|C(b)|$. At scientific tolerance $e$ and nominal allowance $0\le b\le e$ set
$$
 p=g(-b),\quad q=g(b),\quad R(b)=\max(-p,q),\quad
 r(b)=\min(e,R(b)),\quad T(b)=H(r(b)).
$$
Here $p,q$ are displacements. The centered band need not contain zero displacement.

**Theorem 1 (attainable path).** The attainable displacements are $[p,q]$. The direct allowance is continuous, nondecreasing and $\ell/k$-Lipschitz. On each sample
$$
 \{T(b):0\le b\le e\}=\{H(u):r(0)\le u\le r(e)\}. \tag{2}
$$
A selector on one side can be implemented on the other with the same observations and randomization.

*Proof.* Invert the signed graph. Both $-g(-b)$ and $g(b)$ are nondecreasing and $\ell/k$-Lipschitz. Taking their maximum then capping preserves these properties. Continuity gives (2). The first budget attaining at least $u$ for $0\le u\le r(e)$ is
$$
 \beta(u)=\max\big(0,\min\{\inf\mathcal D(u),-\sup\mathcal D(-u)\}\big).
$$
An infeasible sign contributes $+\infty$. The formula tests whether $q\ge u$ or $p\le-u$. When $u\ge r(0)$ continuity gives $r(\beta(u))=u$. These finite ordered operations give measurable selectors. $\square$

All records entering the empirical path at allowances up to $r(0)$ compete immediately at zero. Some can disappear. At the other end $r(e)$ can fall below $e$. Adjusting a finite menu can help, but optimizing over the full direct path cannot improve on unrestricted empirical selection given the same information. A projection restricted to the empirical path is also an empirical selector.

**Radius bounds.** Put $\Delta=\max(-\delta_0,\delta_J)$, $M=\max_{j\in\{0,J\}}|x_{j+1}+x_{j+k}-2\bar x|$ and $[z]_0^\Delta=\min(\Delta,\max(0,z))$. Then
$$
 \left[\frac{\ell b-hM}{k}\right]_0^\Delta
 \le R(b)\le
 \left[\frac{\ell b+hM}{k}\right]_0^\Delta. \tag{3}
$$
Every tight sum has centered magnitude at most $M$. If $\ell b\ge hM$ every tight hull at $|\delta|\le(\ell b-hM)/k$ qualifies, proving the lower bound. For the upper bound the active sign $\sigma=\pm1$ gives displacement $\sigma R$ at input $\sigma b$. Unless $R=0$, exterior extensions there can only take the signed centered sum above its finite lower bound $-M$. Hence $kR=\ell b-\sigma h(s-2\bar x)\le\ell b+hM$. This proves (3), including exterior rays. Consequently $|r(b)-\min(b,\Delta)|\le(tb+hM)/k$ for $b\le e$. This bound can be loose for growing extremes.

Both signed sums enter the exact increment. In particular,
$$
 k(R-b)=\max_{\sigma=\pm1}\{tb-\sigma h(s_\sigma-2\bar x)\},
$$
where $s_\sigma\in S(g(\sigma b))$ solves (1) at $d=\sigma b$. At zero budget the sums agree and the increment is nonnegative. At positive $b$ it can be negative. In contrast, the single-evaluation surrogate
$$
 R_1=b+\{tb+h|s(H(b))-2\bar x|\}/k,\qquad T_1(b)=H(\min(e,R_1)),
$$
never decreases the allowance before clipping. Its use of a single winning sum can break reflection equivariance even in width under ties.

## 3. At most one new whole window on each side

**Theorem 2.** Suppose $h=5/8$, $t=1/4$, $11k\ge6n$ and $R>b$. Each of $(b,R]$ and $[-R,-b)$ contains at most one displacement knot. More precisely, for every such knot $\delta_j$ let $G$ be $k$ times the gap to its neighbor in the inward direction (the next larger knot for negative displacements, the next smaller for positive ones). Then
$$
 k(R-b)< h G. \tag{4}
$$
For the side realizing the maximum $R$, the bound needs no minimum mass fraction.

*Proof.* Reflect if necessary so $g(-b)=-R$. Let $[L,U]$ be a pair at the lower edge input $-b$. Then
$$
 k(R-b)=h(L+U-2\bar x)+tb .
$$
For a negative new knot $\delta_j$, monotonicity of sums implies $L+U\le x_{j+1}+x_{j+k+1}$. The block mean exceeds or equals $x_{j+1}$, so $L+U-2\bar x\le G+2\delta_j<G-2b$. Since $2h>t$, this proves (4).

For a positive new knot $\delta_j$, $G=x_{j+k}-x_j$. Translate by $-x_j$ and rescale by $1/G$, reusing the symbols in those units. The positive block is now in $[0,1]$ with mean $u=\bar x+\delta_j>0$. By the order of the windows $L\le0$ and $U\le1$. This includes a lower-edge start in the open segment immediately before this knot. At least $2k-n$ units of its weight lie inside the positive block, since the complement contains only $n-k$ observations. With $\rho=(2k-n)/k\ge1/6$, its mean is at least $(1-\rho)L$. It follows that
$$
 L\le\min\{0,(u-\delta_j-R)/(1-\rho)\}
    \le (6/5)(u-2\delta_j).
$$
For the last bound, use $R\ge\delta_j$ when $u-2\delta_j<0$ and use $L\le0$ otherwise. Thus
$$
 \frac{k(R-b)}h
 \le 1-2u+2\delta_j+(6/5)(u-2\delta_j)+(2/5)b
 < 1-(4/5)u\le1.
$$
Undo the scaling to obtain (4). Two new knots on one side would force the outer knot's inward gap to be smaller than $R-b$, a contradiction. $\square$

Consequently when $R>b$, the direct winner can be found by comparing $H(b)$ with at most two new blocks, skipping blocks beyond $e$. Indeed any qualifying fractional hull either spans zero displacement in its segment or contains a qualifying adjacent whole block. With ties the block can coincide with the fractional hull. This reduction does not require a unique width winner. It concerns the **number of new knots**. The width change itself can be large. A similar bound for a contraction need not hold.

## 4. Exact discrepancy and computable certificates

Write $R=R(b)$ and $S_*=\min_{\delta\in[p,q]}|I_\delta|$. This is the minimum over the signed displacement interval without the endpoint sum restriction. At a reachable displacement $\delta$ intersect $S(\delta)$ with
$$
 [2\bar x+(-\ell b-k\delta)/h,\ 2\bar x+(\ell b-k\delta)/h]
$$
to obtain $Q_\delta$. Put $E_\delta=|I_\delta|+\mathrm{dist}(s(I_\delta),Q_\delta)$.

**Theorem 3 (two edge corrections).** With an empty minimum interpreted as $+\infty$,
$$
 \begin{aligned}
 F_* &=\min_{p<\delta_j<q}(x_{j+k}-x_{j+1}),\\
 S_* &=\min(F_*,|I_p|,|I_q|),\\
 V(b)&=\min(F_*,E_p,E_q).
 \end{aligned} \tag{5}
$$
In particular $W(R)\le S_*\le V(b)\le\min(E_p,E_q)$. If $r_0$ is any radius for which all tight hulls satisfying $|\delta|\le r_0$ meet (1) for some $|d|\le b$, $W(r_0)$ is another upper bound. Equation (3) gives such a radius when $\ell b\ge hM$. A reachable zero displacement alone does not imply that its tight sum is feasible.

*Proof.* Every strictly interior knot can use its tight sum by ordering of the graph. At an edge the tight sum can be projected onto $Q_\delta$. The minimum width increase is the distance moved in the sum coordinate. Extending only the upper or only the lower endpoint attains this distance, whereas extending both cannot do better. The required movement stays within the appropriate gap since the sum belongs to $S(\delta)$. An open segment without an edge in it has an adjacent reachable knot. The pinned pair from that segment is admissible at the adjacent knot by taking the corresponding limiting input, since the band is closed. The projected knot width is no larger. This also covers a band consisting of one displacement via the two identical edge entries. Finally every tight hull from the signed range is allowed at radius $R$. $\square$

For repeated queries, a range-minimum index on the whole-block widths and the two edge searches suffice to evaluate (5). The following identity separates loss due to symmetric completion, loss due to the allowable sums and the effect of scientific clipping. The three contributions satisfy
$$
 V(b)-|T(b)|
  =\underbrace{S_*-W(R)}_{\text{symmetry}}
   +\underbrace{V(b)-S_*}_{\text{edge sum}}
   -\underbrace{[W(r(b))-W(R)]}_{\text{clipping}}. \tag{6}
$$
Each bracketed term is nonnegative. If only an upper bound $B_*$ from the edge or inner certificates is computed, then
$$
 \big|V(b)-|T(b)|\big|
 \le\max\{|T(b)|-W(R),\ B_*-|T(b)|\}.
$$
Without clipping the error has known sign, $|T(b)|\le V(b)$.

**Width and endpoint equality.** Equality $W(R)=V(b)$ holds exactly when some width winner at $R$ has an attainable tight witness. This means that the pair equals $I_\delta$ for some $\delta\in[p,q]$ and $s(I_\delta)\in Q_\delta$. Sufficiency follows from (5). Necessity holds since a centered winner at equality can have no excess width over its tight hull. If the *leftmost* winner at $R$ has such a witness, it is also the leftmost centered winner, and conversely. The statement applies to $T$ when the cap does not change the winner. Test all witnesses for a pair, since a pinned pair can correspond to a whole open displacement segment. Testing only the canonical representative can incorrectly reject a match. Equality of widths alone need not imply coincident endpoints.

**Ordering relative to projection.** Let $P$ be any empirical action up to $e$ whose width is nearest to $V(b)$. Then
$$
 |T(b)|\le |P|,\qquad
 \big||P|-V(b)\big|\le\big||T(b)|-V(b)\big|.
$$
The second claim holds because $T$ is itself available. When $|T|\le V$ a strictly smaller width would be farther from $V$. Otherwise (6) forces clipping and $|T|=W(e)$ is already minimal. In the latter case $P$ has that same width. Neither ordering constrains the relative population reliability of the selected pairs. With the same sample and nominal action, averaging preserves this width ordering. Using different selection weights for the two procedures need not preserve it.

## 5. Small exact examples

Take $k=2$ with the experimental constants and ties to the left.

| Sample | $b$ | $e$ | $R$ | $T$ | $C$ |
|---|---:|---:|---:|---|---|
| $0,1,2$ | $1/2$ | $1$ | $1/2$ | $[0,1]$ | $[0,9/5]$ |
| $0,1,3$ | $1/2$ | $1$ | $2/3$ | $[1,3]$ | $[0,3]$ |
| $0,1,4$ | $1$ | $1$ | $7/6$ | $[1,4]$ | $[0,52/15]$ |
| $0,1,7$ | $2$ | $2$ | $13/6$ | $[1,7]$ | $[0,76/15]$ |
| $0,1,2,5$ | $2$ | $2$ | $3/2$ | $[0,1]$ | $[1,2]$ |

In the first row the sum restriction requires an extension. In the second the signed range is $[-2/3,11/24]$. Symmetrization admits the knot at $2/3$. The next two rows show both signs of the clipped discrepancy. The last shows how tied widths can hide distinct endpoints.

For $x=(0,1,9,10,11,13)$, $k=4$, $b=0$ and $e=1$, both signed edges give $5/12$. Here $H(0)=[0,11]$ but $T(0)=C(0)=[1,11]$. Thus even centering at the sample mean can remove the empirical zero fit. For $x=(0,1,2,5,6)$, $k=3$, $b=23/15$ and $e=3$, the baseline has tied winners. Reflecting and using the left choice again changes $R_1$ from $157/90$ to $389/180$ and the surrogate width from four to two. The exact radius stays $553/360$.

**Scope of the one-neighbor result.** For $x=(-200,-101,-100,-99,96,98,100,102,104)$, $k=3$, $b=95$, $e=120$, the signed range is $[-100,98]$. Expansion to $R=100$ adds both positive knots $98$ and $100$. The mass condition in Theorem 2 is sufficient. We make no sharpness claim for its constant.

**Unbounded width ratio.** Let $m>147/8$ and take
$$
 x=(0,1,2,3,4,5,7m-15),\qquad k=4,\qquad b=e=m.
$$
The sample mean is $m$. At the knot $j=2$, $\delta_2=7/2-m$, the tight sum is $7$. Its input numerator is $(21/4)(7/2-m)$, below $-\ell m$. The largest allowed sum $7m-13$ gives a numerator above $-\ell m$. Thus the negative edge cuts this knot. The largest displacement $(3m-3)/4$ is below $m-7/2$, giving $R=m-7/2$. Contraction removes both earlier knots. The tight block $[2,5]$ wins at radius $R$, but the centered fit must raise its upper endpoint by $(8m-147)/5$ to qualify. All later starts give widths at least $7m-18$, larger than this extended width. Hence
$$
 T=[2,5],\qquad C=[2,(8m-122)/5],\qquad V/|T|\longrightarrow\infty .
$$
Rescaling the entire example by $1/m$ fixes $e=1$ with the same ratio. No uniform relative width guarantee follows from retaining exactly the same positive-weight observations.

The [example script](exact_examples.py) verifies these calculations in rational arithmetic. The separate [validation suite](../validation/README.md) checks the optimization and signed boundaries on finite grids.
