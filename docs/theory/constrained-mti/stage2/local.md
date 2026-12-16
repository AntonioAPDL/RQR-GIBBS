# What happens near contact and near exact mean balance?

The error scale of the estimated mean is only part of the problem. Optimizing width can move a feasible solution considerably farther into the mean band. At a fixed regular active boundary the movement is negligible at first order. Near the shortest unrestricted interval its slope becomes small and the movement can change success probabilities.

This note checks [the original local proofs](../stage1/regimes.md), extends them to the intervening scales and derives an allowance correction near zero. Section 2 gives a second transition at a positive contact. Section 3 gives the corresponding classification at zero. Section 4 proposes a rule requiring no estimated slope. These are derivations under explicit assumptions, subject to independent review. The Brownian formulas and the general idea of changing rates under vanishing drift have precedents. See Section 7.

## 1. Setting and local tools

Work with iid observations, a continuous distribution on an interval, strictly increasing quantile $Q$ with finite second moment, and $0<c<1$. Require $Q$ twice continuously differentiable with positive derivative locally around both endpoint probabilities of each limiting interval under consideration. Take a deterministic integer $k$ with $k/n=c+\kappa/\sqrt n+o(n^{-1/2})$. Define

$$
W_q(u)=Q(u+q)-Q(u),\qquad
d_q(u)=q^{-1}\int_u^{u+q}Q(v)\,dv-\mu.
$$

Use the exact fractional selector at mass $k$, fitted allowance $b_n\ge0$, and deterministic evaluation allowance $e_n$. Its hull $I$ has mass $p=P(I)$, displacement $D=E[Y\mid Y\in I]-\mu$, fitted fractional shift $\delta$, and lower rank $\widehat u=j/n$. Order statistics are one-based. Ties in width use the smaller lower endpoint. For a consistent interior fit the ordinary closed-hull displacement differs from $\delta$ by $O_p(n^{-1})$, since at most one count is added and widths are tight. An ordinary feasible $k$-block, whenever available, suffices by the integer equivalence.

At a limiting start $u_0$, set $a=Q(u_0)$, $b=Q(u_0+c)$, $d_0=d_c(u_0)$, $m=\mu+d_0$, $w=b-a$, $s=w/c$ and $r_q=(b-m)/c$. For $J=1_{[a,b]}(Y)$ define

$$
\psi_p=J-c,\qquad \psi_D=J(Y-m)/c-(Y-\mu).
$$

Write $G_n=\sqrt n(P_n-P)$ and let $(Z_p,Z_D,Z_1)$ be the joint Gaussian limit of $G_n$ applied to $\psi_p,\psi_D,1_{Y\le a}$ respectively. Write $s_p^2=c(1-c)$ and $s_D^2=P\psi_D^2$. The covariance $P\psi_p\psi_D=-c d_0$ follows by centering within the interval.

### Reusable expansions

For a consistent hull, and uniformly over shrinking neighborhoods of an interior start,

$$
\sqrt n(p-c)=\kappa-G_n\psi_p+o_p(1),\qquad
\sqrt n(D-\delta)=-G_n\psi_D+o_p(1).
\tag{1}
$$

For ordinary blocks indexed by $j/n$ in these neighborhoods, with empirical displacement $D_{nj}$,

$$
\sqrt n\{D_{nj}-d_c(j/n)\}=\xi_n+o_p(1),\qquad
\xi_n=r_q(\kappa-G_n\psi_p)-sG_n1_{Y\le a}+G_n\psi_D.
\tag{2}
$$

To verify (1), symmetrize the empirical-process errors for interval counts and truncated sums. Conditional on the sorted observations, signed interval sums are differences of partial sums with independent signs. The squared maximal inequality bounds their conditional expected squared supremum by $16\sum_i v_i^2$ for weights $v_i=1$ or $Y_i$. Restricting to shrinking neighborhoods of the endpoints makes this bound divided by $n$ vanish in expectation. Thus the limiting interval can replace random indices in the centered empirical errors. Expand the mean ratio at the true mean within the selected set, subtract the full sample mean and use the closed-count bound. For (2), put $U_i=F(Y_i)$. The identity $U_{(j)}-j/n=-(F_n^U-\mathrm{id})(U_{(j)})$ gives $\sqrt n(U_{(j)}-j/n)=-G_n1_{Y\le a}+o_p(1)$, uniformly on the same shrinking neighborhoods. Expand $d_p(U_{(j)})$ using the derivatives $s,r_q$, then apply (1).

**Local width increments.** Assume equal endpoint derivatives $Q'(u_0)=Q'(u_0+c)=g$. Let deterministic centers $v_n\to u_0$ and scales $L\to0$ with $L\sqrt n$ converging in $(0,\infty]$. Use $j(t)=\lfloor n v_n\rfloor+\lfloor nLt\rfloor$, and $W_{nj}=Y_{(j+k-1)}-Y_{(j)}$. In the uniform topology on every compact time interval,

$$
\sqrt{n/L}\left[(W_{n,j(t)}-W_{n,j(0)})-
  \{W_c(v_n+Lt)-W_c(v_n)\}\right]
 \Rightarrow \sqrt2 g B(t),
\tag{3}
$$

where $B$ is two-sided standard Brownian motion independent of the global scores.

For detail, use local increments of $F_n^U-\mathrm{id}$ about $v_n$ and $v_n+c$ on scale $L$, multiplied by $\sqrt{n/L}$. Disjoint increments have limiting variances given by the lengths in local time, cross-covariances $O(L)$ and covariances with global scores $O(\sqrt L)$ by local boundedness. Lindeberg follows from bounded local summands of order $(nL)^{-1/2}$ and square-integrable global scores. For tightness, condition on the binomial count in each side of a fixed compact local window. Inside, the rescaled locations are iid uniforms. The centered process is an ordinary uniform empirical bridge with a tight random multiplier plus a linear term with binomial fluctuation. This proves joint compact convergence. Moving deterministic centers cause no change in these bounds.

Apply the order-statistic identity to the two differences. When $L\sqrt n\to\infty$, the local time arguments at each end are $t+o_p(1)$ and $o_p(1)$. For a finite limit $l>0$, each pair is shifted by the same random amount, asymptotically $-Z_1/l$ at the left and $(\kappa-Z_1-Z_p)/l$ at the right. Tightness permits evaluation at those arguments after restriction to large compacts. Conditional on the limiting global vector, stationary independent Brownian increments remove both shifts. Taylor expansion of each quantile leaves coefficient variation, quadratic errors, grid rounding and the effect of replacing $(k-1)/n$ by $c$ in the deterministic difference. Their combined order is $O_p(L/\sqrt n+1/n)=o_p(\sqrt{L/n})$. The coefficients at the moving centers converge to $g$ and multiply tight local increments. This proves (3).

**Localization bound.** For a shell at distance between $r$ and $2r$ from a deterministic center, $r\ge n^{-1/2}$, work on the event $\max_j|U_{(j)}-j/n|\le K/\sqrt n$, of probability arbitrarily close to one for $K$ large. Relative to the central block, the stochastic terms are bounded by $C_K(r/\sqrt n+1/n)$ plus a constant times the maximal local CDF increments in deterministic windows of radius $C_Kr$ about the two centers. The latter increments have expected squared supremum $O_K(r/n)$ by the signed partial-sum bound. This argument uses unconditional bounds for increments even when the shell comparison is made on the high-probability event. It allows dyadic summation as detailed below.

## 2. Positive contact has two transition scales

Suppose $W_c$ has a unique unrestricted interior minimum $u_0$, $H=W_c''(u_0)>0$ and $d_0=-e_*<0$. Reflect the observation axis for the opposite sign. For the main statement suppose $e_n\to e_*$ and $b_n=e_n-\tau/\sqrt n+o_p(n^{-1/2})$ with fixed $\tau$. Write $\Delta_n=e_*-e_n$ and $\rho=ce_*/(s_ps_D)$.

| Distance from positive contact | Limiting probability of satisfying both requirements |
|---|---|
| $\Delta_n\le 0$ or $\Delta_n^+=o(n^{-1/4})$ | $\Phi(\kappa/s_p)$ |
| $n^{1/4}\Delta_n\to d\in(0,\infty)$ | $E\,\Phi_2(\kappa/s_p,(\tau+sT_d)/s_D;\rho)$ |
| $n^{1/4}\Delta_n\to +\infty$ | $\Phi_2(\kappa/s_p,\tau/s_D;\rho)$ |

Here $\Phi_2$ denotes the standard bivariate normal CDF. The variable

$$
T_d=\arg\min_{t\ge0}\{\sqrt2 g B(t)+(Hd/s)t\}
$$

is independent of the Gaussian vector and strictly positive almost surely. At the critical approach,

$$
\sqrt n(\delta+b_n)\Rightarrow sT_d,\qquad
\sqrt n(D+e_n)\Rightarrow \tau+sT_d-Z_D.
\tag{4}
$$

The $n^{-1/3}$ scale determines the shape of the width process. The $n^{-1/4}$ scale determines whether optimizing that process contributes to the first-order population mean error. A fixed strictly active law alone does not describe all shrinking gaps.

### Proof

Consistency follows by uniform convergence of the slice means, obtained from $L^1$ convergence of the empirical quantile by truncation. The start $u_0$ is approximable by moving a fixed arbitrarily small distance toward the interior of the limiting feasible set. Quantile convergence bounds competing widths from below even along sequences approaching support boundaries by first moving in from each boundary. Uniqueness forces start and endpoint convergence. Locally adjacent block means differ by $O_p(1/n)$. A feasible ordinary block exists with probability tending to one since the band has fixed positive limiting width.

**Within a cube-root neighborhood.** If $n^{1/3}\Delta_n\to D_0$ finite, take $L=n^{-1/3}$ and $v_n=u_0$ in (3). The width process times $n^{2/3}$ has quadratic drift $Ht^2/2$ and the feasible half-line is $t\ge D_0/s$ by (2). Its minimizing time is tight. The deterministic drift on shells $r\ge ML$ dominates a constant times $r^2$ locally. The localization bound gives probabilities $O_K(1/(nr^3))$ of absorbing a fixed fraction of that drift, summing to $O_K(M^{-3})$. A fixed strictly interior local comparator costs only $O_p(n^{-2/3})$ relative to the center, and consistency excludes distant starts. The same proof applies when $n^{1/3}\Delta_n\to-\infty$ with the whole line feasible locally. In this case the evaluation slack is much larger than $L$.

On compact sets, the converging grid and the continuous limiting processes imply argmin convergence. Each limit point is feasible and can be compared with grid points approaching every strictly feasible point, then with the boundary by continuity. Nondegenerate Brownian increments give almost sure uniqueness on compacts by Kim and Pollard, Lemma 2.6. The drift dominates at infinity. A deterministic boundary cannot be the minimum with positive probability. Over duration $h$, staying above the initial level requires the Brownian increment to stay above $-C h$ throughout, with probability $O(\sqrt h)$ by reflection. Thus the leading mean slack is strictly positive on the cube-root scale, and mean success tends to one.

**Approach from inside, beyond the cube-root neighborhood.** Suppose $n^{1/3}\Delta_n\to+\infty$. Let $v_n$ solve $d_c(v_n)=-e_n$. Then $v_n-u_0\sim\Delta_n/s$ and $W_c'(v_n)\sim H\Delta_n/s$. Center at this exact root. Substitution of a linearized start could introduce a root-$n$ bias at the critical rate. By (2) and monotonicity the first feasible rank fraction equals

$$
v_n+(\tau-\xi_n)/(s\sqrt n)+o_p(n^{-1/2}).
\tag{5}
$$

Set $L=\max\{1/(n\Delta_n^2),n^{-1/2}\}$. Then $L=o(\Delta_n)$. The winner is within $O_p(L)$ of $v_n$. Indeed (5) excludes left excursions. A feasible comparator at (5) has excess width $O_p(\Delta_n L+\sqrt{L/n})=O_p(\Delta_n L)$ by (3). Right shells of radius $r\ge ML$ have local drift at least $C\Delta_n r$ by positive curvature. The localization bound gives probabilities $O_K(1/(n\Delta_n^2 r))$ of offsetting a fixed fraction of the drift. Their dyadic sum is $O_K(1/M)$ since $n\Delta_n^2 L\ge1$. The remainder $C_K(r/\sqrt n+1/n)$ is negligible relative to the drift. This proves tightness after sending $K,M$ to infinity and using consistency outside the local neighborhood.

* If $n^{1/4}\Delta_n\to0$, use $L=1/(n\Delta_n^2)$. The feasible boundary tends to zero on this scale. By (3), the scaled drift tends to $Ht/s$ and the quadratic remainder vanishes since $L/\Delta_n\to0$. Thus $(\widehat u-v_n)/L\Rightarrow T_1$ and $(\delta+b_n)/L\Rightarrow sT_1$. As $L\sqrt n\to\infty$, the mean passes asymptotically.
* If $n^{1/4}\Delta_n\to d>0$ finite, use $L'=n^{-1/2}$, comparable to $L$. The limiting process in (3) has drift $(Hd/s)t$ and a random lower boundary $(\tau-\xi)/s$, where $\xi$ is the Gaussian limit of $\xi_n$. After shifting to this boundary the Brownian increments have constant conditional law. Thus $\sqrt n(\widehat u-v_n)\Rightarrow (\tau-\xi)/s+T_d$. Equation (2) cancels the random boundary in fitted slack. Equation (1) gives (4).
* If $n^{1/4}\Delta_n\to\infty$, use $L=n^{-1/2}$ and divide width differences by $\Delta_n L$. The Brownian increments vanish on this scale by (3), giving linear drift $Ht/s$. The optimizer and first feasible rank coincide up to $o_p(n^{-1/2})$ in rank fractions. Equation (2) gives $\sqrt n(\delta+b_n)=o_p(1)$.

In all three cases apply (1). The other mean inequality has fixed slack. Continuity of the Gaussian errors gives the probabilities in the table. Subsequences handle oscillation within the first row. This argument fixes the distribution and varies the allowances. It supplies no uniformity in the underlying law.

## 3. Shrinking bands and exact balance

Now $u_0$ is the unique zero of $d_c$. It lies in the interior by strict monotonicity and the signs of the extreme trimmed means. Use this MPI for all quantities in Section 1. In particular $Z_p$ and $Z_D$ are independent. Set $\lambda=W_c'(u_0)$.

### Root-$n$ bands

Suppose $\sqrt n b_n\to_p h\ge0$. Then

$$
\left(\sqrt n\delta,\sqrt n D,\sqrt n(p-c)\right)
\Rightarrow (V,V-Z_D,\kappa-Z_p),
$$

where $V$ is independent of the Gaussian scores. If $h=0$ then $V=0$. If $h>0$ and $\lambda\ne0$, $V=-h\,\mathrm{sign}(\lambda)$. If $h>0$ and $\lambda=0$, $V=h(2A-1)$ with $A\sim\mathrm{Beta}(1/2,1/2)$. No curvature condition is needed for this last case.

To check the proof, monotonicity of fitted block means first confines all feasible slices to any neighborhood of the unique zero. Equation (2) and the local positive displacement slope then confine their starts to $O_p(n^{-1/2})$ of the zero. For $h=0$, the fractional fitted band suffices directly. For $h>0$, an ordinary block is feasible with probability tending to one and on the root-$n$ rank scale the feasible grid tends to $[(-h-\xi)/s,(h-\xi)/s]$. If $\lambda\ne0$ the scaled width difference from the central block converges to $\lambda t$ by the quantile identities. If $\lambda=0$, apply (3) with $L=n^{-1/2}$. The width drift is $O(n^{-1})$, smaller than the $n^{-3/4}$ local noise. **Both** the process arguments and the feasible segment shift with global scores. The first shifts disappear in (3), and taking increments from the left edge of the random segment removes the second shifts conditionally on the scores. The relative position of the minimizing time therefore has the Brownian arcsine law independently of the global vector. The grid argument in Section 2 applies. Equation (2) gives the distribution of $V$. Equation (1) completes the proof.

For $\sqrt n e_n\to\eta\ge0$, joint success tends to

$$
\Phi(\kappa/s_p)E\left[
\Phi\left(\frac{\eta+V}{s_D}\right)+
\Phi\left(\frac{\eta-V}{s_D}\right)-1\right].
\tag{6}
$$

At exactly zero evaluation allowance the probability is zero already at finite sample size for positive-width sample-endpoint hulls under an absolutely continuous law. Conditional on the lower endpoint, the retained population mean is strictly increasing in the upper endpoint wherever it varies inside support. Apply absolute continuity to each pair and take a finite union. The statement concerns ordinary population balance. The fractional empirical constraint can be met exactly.

### Intermediate and larger shrinking bands

Let $e_n\downarrow0$, $\sqrt n e_n\to\infty$ and $b_n=e_n-\tau/\sqrt n+o_p(n^{-1/2})$. The following proofs also apply to nonmonotone deterministic sequences tending to zero.

1. **Nonstationary MPI.** If $\lambda\ne0$, orient so $\lambda>0$. Compare the selected width to the feasible exact slice at $-b_n$. Both starts converge to the zero. Their population mass difference is $o_p(n^{-1/2})$ by (1), and their true displacement difference is $\delta+b_n+o_p(n^{-1/2})$. Differentiating width as a function of population mass and displacement gives derivative $\lambda/s>0$ in the displacement coordinate. The mean value identity and minimality imply $\delta+b_n=o_p(n^{-1/2})$. The other constraint has diverging root-$n$ slack. Joint success tends to $\Phi(\kappa/s_p)\Phi(\tau/s_D)$.
2. **Stationary MPI with $e_n=o(n^{-1/3})$.** If $\lambda=0$, put $L=e_n$ in (3). The feasible segment tends to $[-1/s,1/s]$ by (2). The scaled drift is $O(\sqrt{n e_n^3})=o(1)$. Hence $\delta/e_n\Rightarrow 2A-1$. The transformed arcsine law has no endpoint atoms, so $P(|D|\le e_n)\to1$.
3. **Stationary MPI with $n^{1/3}e_n\to h_0\in(0,\infty)$.** The cube-root process has drift $W_c''(u_0)t^2/2$ and compact feasible segment $[-h_0/s,h_0/s]$. Even nonpositive curvature is allowed on this compact segment. The minimizing time has no endpoint atoms by reflection. Mean success tends to one.
4. **Stationary MPI with $n^{1/3}e_n\to\infty$.** Require $W_c''(u_0)>0$. The feasible segment expands on the cube-root scale. All feasible starts converge to the MPI by monotonicity, so local curvature alone supplies the needed quadratic drift. The shell proof of Section 2 gives the unconstrained Brownian-plus-quadratic argmin at that scale. Again mean success tends to one.

In the last three cases joint success tends to $\Phi(\kappa/s_p)$. The sequence of cases extends the original two stated scales. For nonpositive curvature in case 4 the conclusion is left open.

## 4. An inward correction that accounts for both sides near zero

Let $z=\kappa/s_p$ satisfy $\Phi(z)>1-\alpha>1/2$. Write

$$
p_0=\frac{1-\alpha}{\Phi(z)},\qquad
r_0=\Phi^{-1}((1+p_0)/2),\qquad t_\infty=\Phi^{-1}(p_0).
$$

The standardized allowance here is in **standard errors of the estimated displacement**. The evaluation allowance itself remains prespecified in response units. This is separate from an allowance estimated using the sample SD.

For $r\ge r_0$ let $h(r)$ be the unique nonnegative solution of

$$
\Phi(r+h)+\Phi(r-h)-1=p_0.
\tag{7}
$$

Set $h(r)=0$ below $r_0$. Given a consistent displacement scale estimate $\widehat s_D$ from the pilot at $e_n$, put

$$
\widehat r=\sqrt n e_n/\widehat s_D,\qquad
b_n=\widehat s_D h(\widehat r)/\sqrt n .
$$

For numerical stability solve for the multiplier $t(r)=r-h(r)$ in $[t_\infty,r_0]$ using $\Phi(t)+\Phi(2r-t)=1+p_0$ when $r\ge r_0$. At $\widehat r<r_0$ flag a target whose feasibility is uncertain and fit the zero-tilt slice. An empirically small ratio does not prove impossibility. An analyst seeking a guaranteed return should distinguish any full-support fallback from a genuine fitted interval.

**Claim for a fixed law.** Assume unique finite population optimizers at all limiting positive budgets, a pilot scale consistent along every deterministic convergent sequence of allowances with positive limiting scale, and the smooth interior MPI assumptions above. If $\lambda=0$ also require $W_c''(u_0)>0$. For deterministic $e_n$ in a bounded nonnegative range with

$$
\liminf_n\frac{\sqrt n e_n}{s_D(\mathrm{MPI})}\ \ge r_0,
$$

the rule has $\liminf$ joint success at least $1-\alpha$. If the count is a simultaneous content count, the content guarantee continues to hold at each feasible sample size. The result is asymptotic for the mean.

**Proof.** The left side of (7) is strictly decreasing in $h>0$ for fixed $r>0$, starts at $2\Phi(r)-1$ and is below $1/2$ at $h=r$. Thus the solution is continuous including the junction, with $0\le h<r$ above the threshold. Substitution shows $t_\infty\le t(r)\le r_0$ and $t(r)\to t_\infty$ as $r\to\infty$. Use subsequences to extract limiting allowances and, at zero, limiting standardized ratios in $[r_0,\infty]$.

* At finite $r\ge r_0$ the fitted root-$n$ allowance tends to $s_D h(r)$. The integrand of (6) decreases in $|V|$ and $|V|\le s_Dh(r)$, giving the claimed bound, with equality if $\lambda\ne0$. Moreover $h(r)$ is the largest limiting standardized fitted allowance giving this guarantee at a nonstationary MPI. If $r<r_0$, even $V=0$ falls short under (6). This is an obstruction within the root-$n$ fitting family at the **given count**, not a universal impossibility theorem.
* For ratios diverging at a zero limiting allowance, Section 3 applies with $\tau=s_Dt_\infty$. Cases 2–4 are exhaustive along further subsequences at a stationary MPI. Otherwise case 1 gives equality.
* At positive limiting allowance the fitted shift inward is $\widehat s_D t_\infty/\sqrt n+o_p(n^{-1/2})$. Consistency and (1) hold along the sequence by approximation toward the MPI. If one limiting constraint binds, orient it as the lower side. The true lower slack at root-$n$ scale is bounded below by $s_D t_\infty-G_n\psi_D+o_p(1)$. The other side has fixed slack. Since $\mathrm{Cov}(Z_p,Z_D)\ge0$ in this orientation, the Gaussian orthant probability is at least $\Phi(z)\Phi(t_\infty)$. This follows by conditioning on $Z_p$ and taking the covariance of two decreasing functions. If neither binds, only content contributes asymptotically. This last argument uses (1) alone and also covers finite support edge optima using the consistent-hull form of (1).

The sequential argument gives an infimum of marginal success probabilities over $e\in[r_0s_D(\mathrm{MPI})/\sqrt n,E]$ for fixed finite $E$ under the assumptions. It provides no simultaneous mean guarantee over the curve or protection for an allowance chosen after viewing outcomes. If curvature is uncertain a more conservative alternative near zero is the constant multiplier $r_0$ with zero clipping. At a zero limiting allowance and diverging ratio, (1) and $|\delta|\le b_n$ suffice by using $|Z_D|\le s_Dr_0$ and independence from $Z_p$. The finite-ratio case uses the same triangle bound. At positive limits the larger multiplier retains the marginal bound.

**Illustration.** For $z=2.58754$ and $1-\alpha=.95$, $t_\infty=1.69134$ while $r_0=2.00106$. At $r=2.05$, (7) gives $t=1.82649$ and $h=.22351$. At a nonstationary MPI the fixed one-sided multiplier alone would give limiting joint probability $.94203$, short of $.95$. At $r=3$ the two multipliers already agree within $.0001$. This refinement addresses shrinking allowances. It does not explain every finite-sample failure at fixed positive allowances.

### Optional strengthening for a stationary MPI

The **lower probability bound** in Section 4 extends to $\lambda=0$ without the condition $W_c''(u_0)>0$, still under the local smoothness and uniqueness assumptions there. This extension does not assert the exact mean success limit of one in case 4 of Section 3. The argument uses a comparison of endpoint windows on samples that actually fail.

It suffices to consider $e_n\to0$, $\sqrt n e_n\to\infty$, $b_n=e_n-\tau/\sqrt n+o_p(n^{-1/2})$ with $\tau=s_D t_\infty$. Let $v_n^\pm$ solve $d_c(v_n^\pm)=\pm e_n$. These are deterministic, with $(v_n^\pm-u_0)/e_n\to\pm 1/s$. Let $W_n^\pm$ be the widths of the ordinary blocks at the corresponding ranks $\lfloor n v_n^\pm\rfloor$. The blocks themselves need not be feasible. However, the first and last feasible blocks lie within $O_p(n^{-1/2})$ in rank fraction of $v_n^-$ and $v_n^+$ respectively by (2), monotonicity and $\sqrt n b_n\to_p\infty$. This also ensures that an ordinary block wins with probability tending to one.

On a lower failure $D<-e_n$, (1) and $\delta\ge-b_n$ imply $\delta+e_n=O_p(n^{-1/2})$ restricted to that event. By (2) and $s>0$ the winning rank fraction then lies within $O_p(n^{-1/2})$ of $v_n^-$. The analogous assertion holds at the upper failure $D>e_n$. These bounds on failure events mean that the remainder times the event indicator has the stated order. No conditional convergence given a rare event is required.

Uniformly within $K/\sqrt n$ of either deterministic center for fixed $K$, (3) at $L=n^{-1/2}$ gives random width increments after subtracting deterministic drift of order $O_p(n^{-3/4})$. The drift itself is $O_K(e_n/\sqrt n+1/n)$ since $W_c'(u_0)=0$ and the second derivative is locally bounded. Both are $o_p(\sqrt{e_n/n})$. Taking $K$ large and comparing the winner with the opposite feasible end therefore gives, for $R_n=(W_n^- - W_n^+)/\sqrt{e_n/n}$ and each $\epsilon>0$,

$$
P(D<-e_n,\ R_n>\epsilon)+P(D>e_n,\ R_n<-\epsilon)\longrightarrow0 .
$$

By (3) with $L=e_n$, subtracting $(W_c(v_n^-)-W_c(v_n^+))/\sqrt{e_n/n}$ from $R_n$ gives a centered normal limit with variance $4g^2/s$, independent of the global scores. This uses two distinct limiting times $-1/s,1/s$ and equicontinuity for the rounded ranks. Along any subsequence take a further subsequence on which the deterministic shift converges in the extended real line. Then the sign of $R_n$ converges jointly with the scores to an independent sign, possibly constant. The probability of a near tie vanishes as $\epsilon$ decreases after taking limits.

Consequently a lower failure requires the narrower deterministic-rank window to be the lower one and $G_n\psi_D\ge\tau+o_p(1)$, outside events of vanishing probability. An upper failure similarly requires the upper window and $G_n\psi_D\le-\tau+o_p(1)$. By (1), independence of $Z_p,Z_D$ at MPI and independence of the limiting sign, the combined probability of a mean failure **and** content success has limsup at most $\Phi(z)\{1-\Phi(\tau/s_D)\}$. Subtract from the limiting content success $\Phi(z)$ to obtain $1-\alpha$ as the lower bound along every such subsequence. The sign argument only restricts the side on which failure can occur. It does not establish that the optimizer itself lies at either end with high probability.

## 5. Empirical stress test of the second transition

[local.py](local.py) generates [local.csv](local.csv) using independently seeded samples across sizes, paired across budgets. Run it with Python, NumPy and SciPy in this directory. The strictly increasing quantile is

$$
Q(u)=(u-.4)+4(u-.4)^3,\qquad c=.5,\quad k=n/2.
$$

The symmetric quantile window centered at $.4$ uniquely minimizes width by the strict quadratic form of $W_c$. Its mean is zero, while the whole population mean is $.204$. Thus $u_0=.15$, $e_*=.204$, $g=1.75$, $s=1.25$, $H=12$. At each size use 3,000 iid samples, fitting $b_n=e_n=e_*-d n^{-1/4}$ or a fixed positive gap $.10$. The sample size and minimum allowance ensure each adjacent displacement step is smaller than the band length, so all samples admit an ordinary feasible block. Ordered uniforms come from cumulative normalized exponentials. True content and mean use the known quantile and its polynomial antiderivative. No fit uses a population scale correction. In particular $\kappa=0$, **not** a simultaneous tolerance count.

For the critical-limit quadrature let $\nu=Hd/(s\sqrt2 g)$ and $A=\nu\sqrt{T_d}$. The density of $A$ is $4[\phi(a)-a\Phi(-a)]$ for $a>0$. One derivation uses the probability that the future minimum of $X(t)=B(t)+\nu t$ is above the previous minimum. The future drop has exponential rate $2\nu$ by the usual drifted Brownian hitting probability. Reversing time increments on $[0,t]$ gives $X(t)-\min_{v\le t}X(v)$ the law of the maximum of $X$ on that interval. Reflection with exponential tilting gives its CDF $\Phi((x-\nu t)/\sqrt t)-e^{2\nu x}\Phi((-x-\nu t)/\sqrt t)$ for $x\ge0$. Integrating $e^{-2\nu x}$ against this CDF yields $P(T_d>t)=2(1+a^2)\Phi(-a)-2a\phi(a)$ at $a=\nu\sqrt t$. Differentiation proves the stated density. This also follows from the infinite-horizon limit of Buffet's formula (1.3). The code checks normalization and integrates the normal probabilities conditional on $A$. For $\kappa=0$ it uses $\Phi_2(0,z;\rho)=\Phi(z)/2+\mathrm{OwensT}(z,\rho/\sqrt{1-\rho^2})$.

| Gap | Mean pass, 1,024 | 16,384 | 262,144 | Mean limit | Joint, 262,144 | Joint limit |
|---|---:|---:|---:|---:|---:|---:|
| 0 | .832 | .863 | .886 | 1 | .394 | .500 |
| $.30 n^{-1/4}$ | .674 | .682 | .693 | .688 | .357 | .392 |
| $.60 n^{-1/4}$ | .578 | .577 | .590 | .578 | .341 | .350 |
| $.90 n^{-1/4}$ | .545 | .542 | .553 | .538 | .327 | .334 |
| $.10$ | .591 | .533 | .511 | .500 | .291 | .283 |

Every marginal Monte Carlo standard error is below $.0092$. The mean probabilities support a transition between the two fixed-regime limits. At exact contact, convergence is very slow even with a benign bounded population. At the largest size the mass pass probability is $.426$ against a limit of $.500$. Joint convergence also remains incomplete at the small positive gap. These results discourage fitting a hard regime classifier from observed slope and treating its selected asymptotic probability as a reliable small-sample approximation. They do not measure coverage of the recommended corrected procedure.

## 6. Review of the optional discrete-rank law

The deterministic-design proof on pages 12–15 of [the Stage 1 report](../stage1/MTI_Stage1.tex) appears internally consistent under the stated density and strict drift assumptions. It cannot be justified by replacing a deterministic spacing index with a consistent random index. The following points are essential.

1. The event that the fixed core lies inside all central blocks and their required neighbors is measurable from the core labels and exterior observations. Choose the local forward fraction smaller than the distance in probability from the left endpoint to the core, the remaining upper support probability, and the mass $c$. This also keeps compared left and right spacing sets disjoint. Given the exterior, the common random contribution to every crossing sum is $(1-k/n)$ times the core sum. The scores are affine on that core. An estimated allowance generally destroys this representation.
2. For core sizes proportional to $n$, the conditional density of that sum is uniformly $O(n^{-1/2})$ and its variation across distances $o(\sqrt n)$ is $o(n^{-1/2})$ by the Fourier argument in Stage 1. Bounded conditional density requires a compact core with positive continuous density. Thus an overshoot interval of length $w+o_p(1)$ has probability of order at most $n^{-1/2}$. Uniformity of the **integrated** overshoot follows by additive errors after summing $O(\sqrt n)$ central indices. A uniform relative-density approximation in tail bins is unnecessary.
3. On the good exterior event, the spacing tests at central ranks are exterior-measurable. After integration and freezing weights in bins of size $l=\lfloor n^{1/4}\rfloor$, take the absolute error bound
   $$
   \frac{C}{\sqrt n}\sum_{\mathrm{bins}} l\ E|\bar H_{\mathrm{bin}}-E H_\infty|.
   $$
   The averages on the right are unconditional. On the good event they agree with the exterior averages. In the normalized exponential representation, first truncate the finitely many exponential arguments of each bounded Lipschitz test. Derivatives and the shared denominator can then be replaced uniformly in mean by their limits. Removing truncation costs a uniform exponential tail per term. Remaining tests have fixed dependence range within a bin, with disjoint left and right stretches throughout that bin. Their average has variance $O(1/l)$. This proves vanishing total error without independence of weights and spacings. It would be incorrect to assert exponential spacings conditional on the exterior.
4. For tightness at deterministic $j$, on the good event $W_{j+h}\le W_j$ implies one length-$h$ exponential sum is at most a fixed fraction of another. The unconditional probability is $O(e^{-Ch})$ by Chernoff. The comparison restricted to the good event is exterior-measurable. Multiplication by the conditional crossing bound $O(n^{-1/2})$ is justified before summing over central ranks. For $h$ larger than a small fraction of $n$ use consistency. This proof has no uniformity as $g_b-g_a\downarrow0$. That failure of uniformity motivates Section 2.

For the Catalan waiting-time calculation the generating function $G=p_-+p_+zG^2$ gives $EN=r/(1-r)$ and $E[N(N+1)]/2=r/(1-r)^3$ at $r=g_a/g_b$. Thus $E K=r/(1-r)^2$ for the limiting walk. This says nothing alone about convergence of finite-sample expectations. The previous [crossing diagnostic](../stage1/crossing.csv) contains slowly converging examples. For Beta$(2,5)$ at 500, first feasible wins $.518$ versus $.476$ in the limit. At 10,000 it is $.493$ with MC standard error $.0091$. Keep this argument outside the main inference theorem and avoid using its constants in the estimated correction. The continuous local arguments in Sections 1–4 do not require it.

## 7. Precedents and scope

* [Kim and Pollard (1990), Lemma 2.6 and Example 6.1](https://www.stat.yale.edu/~pollard/Papers/KimPollard90AS.pdf) give the Gaussian uniqueness tool and ordinary shorth asymptotics.
* [Buffet (2003), equations (1.2)–(1.3)](https://www.kurims.kyoto-u.ac.jp/EMIS/journals/HOA/IJSA/Volume16_3/207.pdf) records the classical time-of-maximum formulas with and without drift. The arcsine and drifted Brownian distributions themselves have established precedents.
* [Aue, Gabrys, Horváth and Kokoszka, Theorem 2.2](https://www.usu.edu/physics/files/cass/estimation-of-a-change.pdf) illustrates the inverse-squared shrinking-drift rank scale in a different statistical problem. The additional step here is to compare that scale with the error in an estimated, data-dependent mean boundary.

The potential contributions are the constrained-window specialization, the interaction between local width optimization and global mean estimation, and the associated allowance adjustment. No priority claim follows from this check. The derivations concern a fixed iid law, deterministic count sequence, a prespecified evaluation allowance, a single interval and the exact unpenalized optimizer. Multimodal ties, atoms, data-driven choice across budgets, dependence and sample-SD targets need separate justification. For the paper, retain the near-zero warning and correction in the main discussion and the finer local laws in a supplement.
