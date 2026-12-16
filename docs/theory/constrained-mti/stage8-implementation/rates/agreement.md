# How often do the fitted endpoints agree exactly?

This refinement concerns a fixed nominal tilt and a single empirical window. It was motivated by the [first diagnostic](README.md) and then checked on separate draws. No assertion of priority is intended. The probability of equal fitted endpoints is distinct from the probability that both fits satisfy the scientific requirements.

## Result

Let the observations be iid with a continuous density, finite second moment, and a fixed mean $\mu$. Let $k/n\to c\in(0,1)$ for deterministic integer $k$. For fixed $d$, assume a unique interior population quantile window $[L,U]$ with probability $c$, conditional mean $\mu+d$, width $W=U-L>0$, and positive continuous density in neighborhoods of both endpoints. Assume positive density on some closed interval strictly inside the window. Let $E_n=[l,u]$ denote the narrowest empirical minimizer at mass $k$ and tilt $d$. Count failure to exist as disagreement.

Use Gaussian root priors centered at $a$ with ratio $t>0$ of precision to learning rate. Fit at the same nominal tilt $d$. Denote the narrowest global mode at nominal mass $k$ by $G_n$, and at $k+t$ by $M_n$. For fixed $t$,

$$
\begin{aligned}
\lim P(G_n=E_n)
 &=\left[1-\frac{t}{W}\{\max(0,U-a)-\min(0,L-a)\}\right]_+,\\
\lim P(M_n=E_n)
 &=\left[1-\frac{t}{W}|\mu+d+a-L-U|\right]_+.
\end{aligned}
$$

The original rule's maximum over fixed centers is $(1-t)_+$, attained throughout $[L,U]$. Mass compensation permits agreement tending to one when $a=L+U-\mu-d$. This center requires population information. The limits concern a given target, with the same prespecified center across repeated samples. They give no reference prior valid across all targets. Even when the limits are below one, the endpoint errors at fixed $t$ are negligible on the root-$n$ scale.

## Fractional endpoint weight

Write $x_1<\dots<x_n$ for the order statistics. At start rank $j\in\{0,\ldots,n-k\}$ put $S_j=\sum_{i=j+1}^{j+k}x_i$. The tight empirical hull at a strict crossing of $T=k(\bar X+d)$ between $S_j$ and $S_{j+1}$ is $[l,u]=[x_{j+1},x_{j+k+1}]$. Its endpoint weights are $1-Z_n,Z_n$ with

$$
Z_n=\frac{T-S_j}{S_{j+1}-S_j}=\frac{T-S_j}{u-l}.
$$

Integer knots have probability zero by absolute continuity on each order cone and $0<k<n$. With probability tending to one the crossing exists and $j/n$ converges to the population start rank $p=F(L)$. In fact, the partial sums $S_j/n$ are integrals of empirical quantiles over $[j/n,(j+k)/n]$. Empirical quantiles converge in integrated absolute difference by the strong law applied to bounded truncations and to the tails of $|X|$. The quantile integral over a sliding window increases strictly, so endpoints strictly bracketing the population start rank force the crossing between them. This gives $l\to L,u\to U$ in probability.

**Claim.** $Z_n$ tends to a uniform random variable on $[0,1]$. If
$H_n=\sqrt n(\bar X+d+a-l-u)$ has a weak limit, that limit is independent of the limiting uniform variable. Assign arbitrary finite values on exceptional events of vanishing probability.

**Proof.** Decompose the sampling density into a mixture of a uniform density on a closed interval $J$ strictly inside $(L,U)$ with fixed weight $\eta>0$ and a residual density. Such a decomposition follows by taking $\eta$ small relative to the density lower bound on $J$. Condition on all mixture indicators and all draws from the residual component. Let $m$ be the number of uniform draws and $V$ their sum.

Fix a small start-rank neighborhood of $p$. With probability tending to one, $m\ge n\eta/2$, and for every $j/n$ in that neighborhood, both end ranks of the bridge $[x_{j+1},x_{j+k+1}]$ lie outside $J$, one on each side, in bounded intervals separated by a positive distance. This follows by bracketing the ranks using fixed points near $L,U$ and applying the law of large numbers to their counts. These conditions are measurable given the conditioned data, because the uniform draws all lie between the bracketing points for the two ends. Thus every such $k$-block contains all uniform draws, and $S_j=V+C_j$ with $C_j$ known. The target subtracts the common shift $Y=(1-k/n)V$ when compared with those blocks. More explicitly, $T-S_j=D-C_j-Y$ with $D=(k/n)\sum_{\rm residual}X_i+kd$.

As $Y$ varies, the crossing cells $[D-C_{j+1},D-C_j]$ have disjoint interiors and uniformly bounded lengths. On each cell, $Z_n$ varies affinely from one to zero. The conditional density $g$ of $Y$ is symmetric unimodal about its center by repeated convolution of uniform densities. Its total variation as a function is twice its maximum, of order $O(m^{-1/2})$ uniformly on the good event. To see the bound, scale to a centered uniform summand, use Fourier inversion and bound $\int |\sin v/v|^m\,dv$. On $|v|\le1$ the integrand is at most $\exp(-bmv^2)$ for some $b>0$, on $1\le |v|\le 2$ it decays geometrically, and outside it is at most $|v|^{-m}$. The common rescaling $(1-k/n)|J|$ stays away from zero.

For any $z\in[0,1]$, the integral of $1\{Z_n\le z\}-z$ against Lebesgue measure is zero on each cell. Subtraction of a constant density value on each cell bounds the absolute sum of the corresponding integrals against $g$ by the largest cell length times the total variation of $g$. The same conclusion holds with a bounded Lipschitz multiplier $h(H_n)$, up to $O(n^{-1/2})$. Indeed $l,u$ are fixed within each cell and $H_n$ varies there by at most the cell length divided by $\sqrt n(1-k/n)$. Freeze the multiplier separately on each cell before applying the variation bound. Outside these cells or on the exceptional conditioning event, the unconditional error is $o(1)$ by localization. Taking expectations proves the claim.

## Evaluating agreement

An empirical bridge has $k-1$ strictly interior observations. Retaining these endpoints under the Gaussian criterion forces the two new weights by its mass and moment equations. In the original fit these must be

$$
1-Z_n+\frac{t(l-a)}{u-l},\qquad Z_n-\frac{t(u-a)}{u-l}.
$$

For compensation put $b_n=t(\bar X+d+a-l-u)/(u-l)$. The weights become $1-Z_n-b_n,Z_n+b_n$. If either weight lies outside $[0,1]$ the empirical pair cannot be a mode. When both are strictly inside, the pair is the unique global mode. Equality in the convex lower support forces zero residuals at both fractional observations. For fixed $t$ the boundary cases have vanishing probability by the uniform limit and convergence of the thresholds. Intersect the allowable ranges for $Z_n$ with $[0,1]$ and take lengths to obtain the displayed probabilities. The same proof applies for deterministic $t_n\to t$ including zero.

## Growing precision and the centered exception

Assume $k/n=c+o(n^{-1/2})$ and $a=L+U-\mu-d$. Write $I=[L,U]$, $A$ for the derivative matrix of population mass and uncentered retained moment, and $B$ for the score vector,

$$
 A=\begin{pmatrix}-f(L)&f(U)\\-Lf(L)&Uf(U)\end{pmatrix},
\qquad
 B(X)=\binom{1_I(X)-c}{X1_I(X)-c(\mu+d)-c(X-\mu)}.
$$

Then $H_n$ tends to a centered normal variable $H$ with variance
$\operatorname{Var}\{X-\mu+(1,1)A^{-1}B(X)\}$. Indeed the empirical equations evaluated on the closed hull differ from their weighted versions by $O_p(1/n)$ after normalization. Stochastic equicontinuity near the two endpoints follows from the interval empirical process with bounded local moment weights. Taylor expansion and invertibility of $A$ give the root influence vector $-A^{-1}B$. This variance is positive since the affine influence function cannot have zero slope both inside and outside the window. In detail, if $b$ is the second coefficient of $(1,1)A^{-1}$, these slopes are $1+b(1-c)$ and $1-bc$.

Consequently for $t_n/\sqrt n\to\tau<\infty$, the compensated exact agreement probability tends to
$E[(1-\tau|H|/W)_+]$. For standard normal data with $d=a=0$, $c=.9$ and $\tau=1/8$, put $b=\Phi^{-1}(.95)$ and $h=b\phi(b)$. Then
$\operatorname{Var}(H)=(1+.1/h)^2(.9-2h)+(1-.9/h)^2(.1+2h)$.
For $s=\tau\operatorname{sd}(H)/W$, the agreement limit is $2\Phi(1/s)-1-2s\{\phi(0)-\phi(1/s)\}=0.9062662$.

If $t_n/\sqrt n\to\infty$ and $t_n=o(n)$, exact agreement tends to zero because $|b_n|$ diverges in probability. Yet the centered compensated estimator still differs by $o_p(n^{-1/2})$ in both endpoints. To see this, compare the empirical crossing with the monotone graph of retained sum plus $t_n$ times endpoint sum, including vertical pieces at knots. At the empirical crossing the residual in this graph is $t_n H_n/\sqrt n=o_p(\sqrt n)$. On the local rank neighborhood the unpenalized sum increases by at least a fixed positive constant per unit start rank, and the added term is nondecreasing. Hence the new start differs by $o_p(\sqrt n)$ ranks, including possible knot landings. Local endpoint differences are $o_p(n^{-1/2})$ by quantile equicontinuity at positive continuous densities. A one-rank knot extension obeys the same bound.

For a noncentered prior and $t_n\to\infty$, $|b_n|$ also diverges when $k+t_n<n$. The first-order endpoint drift at $t_n\asymp\sqrt n$ is then generally nonzero. None of these fixed-input arguments supplies a uniform phase for an adaptively selected tilt.

## An error bound for using the agreement limits

A more quantitative version of the cell argument gives a rate at fixed $t$. Let $r_n$ be the length of the admissible interval for $Z_n$ given the fitted empirical endpoints and mean. It is the right-hand side of the corresponding fixed-$t$ probability formula above with $L,U,\mu$ replaced by $l,u,\bar X$. Set it to zero on failure. For a given law and interior target as above,

$$
\left|P(\mathrm{agreement})-E r_n\right|
   = O(n^{-1/2})+
     \begin{cases}
       0 & \text{original mass},\\
       O(t_n/(n-k)) & \text{compensated mass}.
     \end{cases}
$$

Here the original fit has fixed $t$ and the compensated fit allows $0<t_n<n-k$. In particular at fixed $t$, the difference between the actual probability and the population formula is $O(n^{-1/2}+|k/n-c|)$. The constants depend on the law and target.

To justify the rates, choose the fixed neighborhood of $p$ small enough that both end ranks lie in compact intervals of positive density separated by $J$. All conditioning events based on mixture counts and fixed rank brackets fail with probability $O(n^{-1})$ by Chebyshev. Failure of the actual crossing to lie in the neighborhood has the same bound. For either of the two deterministic bracketing start ranks, $S_j/n$ has variance at most $\operatorname{Var}(X)/n$ by the independent replacement variance inequality. Indeed replacing one value by $y$ changes the unnormalized sum of a fixed rank block by at most $|X_i-y|$, since all order statistics move in the same direction and their total change is exactly $y-X_i$. The mean of each normalized sum converges to the appropriate population integral by the quantile argument and a uniform second moment bound. Their limits strictly bracket the limit of $E(T/n)$, and $T/n$ has variance $O(n^{-1})$.

On each crossing cell the original allowable interval is constant. For compensation, both clipped thresholds move by at most $t_n/(n-k)$ as $Y$ varies across one cell, since $|\Delta\bar X|\le (u-l)/(n-k)$. Freeze the thresholds at one end of the cell. The agreement indicator can then differ only within two threshold strips of total relative length at most $4t_n/(n-k)$, and $r_n$ changes by at most $2t_n/(n-k)$. Equality cases are covered by the same strips. Integrating with a constant density on the cell and bounding its variation exactly as above proves the first assertion.

Finally put $D_n=\sup_x|F_n(x)-F(x)|$. Its expectation is $O(n^{-1/2})$ by the classical empirical CDF bound. On the good event a block at $j_0=\lfloor np\rfloor$ differs from the observed points in $[L,U]$ by at most $n(2D_n+|k/n-c|)+2$ observations of bounded magnitude at the edges. Thus
$E[1_{\rm good}|T-S_{j_0}|/n]=O(n^{-1/2}+|k/n-c|)$
by the second moment bound on the ordinary mean and the bounded truncated moment. The local lower bound on each $S_{j+1}-S_j$ gives the same expected error order for the normalized crossing rank. Inverting the CDF in the compact positive-density intervals gives the same order for $l-L,u-U$ on this event. The width is bounded away from zero, and the length formula clipped to $[0,1]$ changes by at most a constant times these absolute errors and $|\bar X-\mu|$ for fixed $t$. This proves the stated rate. It does not provide usable distribution-free constants.
