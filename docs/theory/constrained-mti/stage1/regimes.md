# Inactive constraints, contact with the shortest interval and the MPI limit

Research extension for the exact fractional estimator. These are pointwise asymptotic derivations. The positive-slope active theorem in the main note addresses a different regime. All limits here concern repeated sampling, with a fresh population draw used to define the random interval's mass and retained mean.

## 1. Main distinctions

Let $e_*$ be the absolute displacement of the unique shortest interval with population mass $c$. The following statements assume an interior solution and the regularity given below.

| Regime | Behavior of the fitted lower rank fraction | Consequence |
|---|---|---|
| Fixed $e>e_*$ | Ordinary shorth, cube-root rate | Mean passes with probability tending to one |
| Fixed $e=e_*>0$ | Cube-root limit with a one-sided domain | Mean still passes with probability tending to one |
| Fixed $0<e<e_*$ and strictly active optimum | Regular root-$n$ limit under the separate active theorem | Empirical binding can imply a limiting population mean pass probability of one half |
| Exact fitted allowance zero | Root-$n$ estimating equations | Population shift typically has size $n^{-1/2}$, even under exact fractional sample balance |
| MPI coincides with the shortest interval and the fitted allowance is $h/\sqrt n$ | Root-$n$ scale with a random position inside the band | The scaled fitted shift has an arcsine limit |

The second row is easy to confuse with the third. At the contact point the population width has zero derivative. Selecting the shortest empirical interval then typically leaves an inward margin of order $n^{-1/3}$, larger than the root-$n$ estimation error in the mean. The final row is a separate two-sided phenomenon.

## 2. Setup and conventions

Let $Y_1,\ldots,Y_n$ be iid with a continuous strictly increasing CDF $F$ on an interval support, finite second moment, quantile $Q$ and mean $\mu$. The interior density is positive and continuous, and continuously differentiable in neighborhoods of both endpoints considered below. The support can be unbounded. Let $0<c<1$ and define

$$
W_q(u)=Q(u+q)-Q(u),\qquad
d_q(u)=q^{-1}\int_u^{u+q}Q(v)\,dv-\mu .
$$

For a population interval $I$, write $p(I)=P(I)$ and $D(I)=E(Y\mid Y\in I)-\mu$. Use $\widehat D$ for the ordinary sample mean of the observations in the closed interval minus the full sample mean. The evaluation allowance $e_n$ determines success, whereas $b_n\ge0$ is the allowance used to fit the empirical interval. This distinction permits an inward correction.

Choose deterministic integer $k=k_n$ with

$$
q_n=k/n=c+\kappa/\sqrt n+o(n^{-1/2}).
$$

For order statistics $x_j=Y_{(j)}$, the $j$th block spans $[x_j,x_{j+k-1}]$. Write $D_{nj}=k^{-1}\sum_{i=j}^{j+k-1}x_i-\bar Y$ and $W_{nj}=x_{j+k-1}-x_j$. Choose the minimum-width feasible hull from the following families.

1. A block with $|D_{nj}|\le b_n$.
2. The hull of adjacent blocks when $[D_{nj},D_{n,j+1}]$ meets $[-b_n,b_n]$. Its endpoints are $x_j,x_{j+k}$ and the extreme fractional weights sum to one.

These families implement the exact unpenalized fractional MTI solution. Let $\widehat u=j/n$ be the lower rank fraction of the selected hull $\widehat I$. Changing the index convention by $1/n$ does not affect the limits. Select the lower endpoint first in a tie. Every hull satisfies

$$
P_n(\widehat I)=q_n+O(1/n),\qquad
|\widehat D(\widehat I)-\widehat\delta|
\le |\widehat I|/(k+1)
$$

for its fractional tilt $\widehat\delta$. Indeed, the count is $k$ or $k+1$. In the latter case the closed hull adds one unit of weight relative to the fractional fit.

For Sections 3–6 assume $W_c$ has a unique minimum $u_0\in(0,1-c)$ with $H=W_c''(u_0)>0$. Write

$$
p_1=u_0,\quad p_2=u_0+c,\quad
a=Q(p_1),\quad b=Q(p_2),\quad
w=b-a,\quad m=\mu+d_c(u_0),\quad s=w/c>0 .
$$

Then $Q'(p_1)=Q'(p_2)=g>0$. Let $d_0=d_c(u_0)$ and $e_*=|d_0|$. For $e_*>0$ assume $d_0=-e_*$, which can always be arranged by reflection. For $d_0>0$ reverse the interval orientation and the sign of displacement in the corresponding statements.

The following centered functions and Gaussian variables will be used throughout. Let $J=1_{\{a\le Y\le b\}}$ and set

$$
\psi_p=J-c,\qquad
\psi_D=J(Y-m)/c-(Y-\mu),\qquad
s_p^2=c(1-c),\qquad s_D^2=E\psi_D^2.
$$

Write $G_n h=\sqrt n(P_n-P)h$. The joint Gaussian limits of $G_n\psi_p,G_n\psi_D,G_n1_{\{Y\le a\}}$ are denoted by $Z_p,Z_D,Z_1$. Their covariance is that of the corresponding one-observation functions. In particular $E(\psi_p\psi_D)=-c d_0$. In this continuous setting $s_D^2>0$ since the complement has positive mass and a nonconstant response. At MPI the two Gaussian errors $Z_p,Z_D$ are independent.

## 3. Theorem A. A transition at positive displacement

For $L=n^{-1/3}$ consider either setting.

- **Inactive.** $b_n$ converges in probability to a constant greater than $e_*$, or the band is unrestricted. Let $K=\mathbb R$.
- **Contact.** $e_*>0$ and $b_n=e_*+\gamma L+o_p(L)$ for a finite constant $\gamma$ of either sign. Let $K=[-\gamma/s,\infty)$.

Let $B$ be two-sided standard Brownian motion with independent branches, independent of $(Z_p,Z_D,Z_1)$, and define

$$
T_K=\operatorname*{arg\,min}_{t\in K}
\left\{\sqrt{2}\,g B(t)+\tfrac12 Ht^2\right\}.
$$

The minimum is attained at a unique point almost surely. Jointly,

$$
\begin{aligned}
 n^{1/3}(\widehat u-u_0)&\ \Rightarrow\ T_K,\\
 n^{1/3}\big(D(\widehat I)-d_0\big)&\ \Rightarrow\ sT_K,\\
 \sqrt n\big(p(\widehat I)-c\big)&\ \Rightarrow\ \kappa-Z_p,\\
 \sqrt n\big(|\widehat I|-w\big)&\ \Rightarrow\ g(\kappa-Z_p).
\end{aligned}
$$

Both endpoints have the same leading cube-root displacement $gT_K$. Cancellation of these two displacements leaves a root-$n$ width error.

For a fixed inactive target $e_n=e>e_*$,

$$
P\{p(\widehat I)\ge c,\ |D(\widehat I)|\le e\}\longrightarrow\Phi(\kappa/s_p).
$$

For contact and a deterministic evaluation allowance $e_n=e_*+\beta L+o(L)$ the joint probability tends to

$$
\Phi(\kappa/s_p)\,P\{T_K\ge-\beta/s\}.
$$

In particular, if $\beta=\gamma$, or the fitted band is tighter on this scale, the limiting mean pass probability is one. This includes the fixed target $e_n=e_*>0$ with any root-$n$ fitting adjustment. These statements do not give a uniform guarantee over nearly touching distributions.

**Why the endpoint of the half-line has probability zero.** The Brownian path plus quadratic drift grows to infinity in both directions almost surely. This follows, for example, by the Brownian maximal inequality on dyadic intervals and summability. Distinct times have nondegenerate Gaussian increments, so Kim and Pollard's Lemma 2.6 gives uniqueness on any deterministic compact interval and hence on the closed domains here. A fixed endpoint cannot be a minimizer with positive probability. Over time $\delta$ along the permitted side, the deterministic drift varies by at most $C\delta$ near that point. By the Brownian reflection principle the probability that the Brownian part stays above $-C\delta$ throughout is $O(\sqrt\delta)$. Let $\delta$ decrease to zero. The same argument excludes atoms at any other fixed location. Restricting the minimization to a half-line is generally different from clipping the unconstrained random argmin to that half-line.

## 4. Proof of Theorem A

### 4.1. Consistency and global fluctuations

Define $U_i=F(Y_i)$, let $F_n^U$ be their empirical CDF and put $E_n(v)=F_n^U(v)-v$. Almost surely the observations are distinct and

$$
V_j=U_{(j)}-j/n=-E_n(U_{(j)}),\qquad
\max_j |V_j|=O_p(n^{-1/2}).
$$

The uniform bound follows from the ordinary uniform empirical process theorem. For fixed neighborhoods of $p_1,p_2$ with closures in $(0,1)$, Taylor expansion of $Q$ is therefore uniform in the corresponding ranks.

On compact interior rank neighborhoods, the sample block means satisfy $D_{nj}=d_c(j/n)+O_p(n^{-1/2})$ uniformly when $j/n$ is near $u_0$. One proof is to use the local endpoint bounds just given, the smooth population truncated first moment, and the uniform empirical process bound for interval counts and truncated sums. To see the latter bound directly, symmetrize the centered sums over intervals and condition on the sorted sample. Each signed interval sum is a difference of partial sums of independent signs times the sorted weights $1$ or $x_i$. For sorted weights $w_i$, the conditional expected square of the largest absolute partial sum is at most $4\sum_i w_i^2$ by Doob's inequality, hence at most $16\sum_i w_i^2$ for the largest absolute interval sum. Taking expectations gives the required order. Restricting the weights to shrinking neighborhoods of the two fixed endpoints makes the resulting normalized error $o_p(1)$, since the second-moment integral on these neighborhoods tends to zero. The same bound handles random intervals converging to the fixed one by first confining their endpoints to deterministic neighborhoods.

There is a feasible single-block competitor with $j/n\to u_0$. In the inactive case take the nearest rank. At contact take a fixed $t>-\gamma/s$ with $j/n=u_0+Lt+O(n^{-1})$. This works since $d_c'(u_0)=s$ and $n^{-1/2}=o(L)$. The competing width tends to $w$. Uniform quantile convergence away from the support boundaries and uniqueness then give $\widehat u\to_p u_0$. At a finite support edge the quantile is continuous from inside. At an infinite edge, any sequence of ranks approaching that edge yields divergent widths because $c\in(0,1)$. A pair hull is at least as wide as either adjacent block. Locally the consecutive mean increment $(x_{j+k}-x_j)/k$ is $O_p(1/n)$ uniformly. Since the allowance is bounded away from zero with high probability, a locally feasible adjacent pair must have at least one feasible component and cannot improve it. Single blocks suffice with probability tending to one.

For any consistent hull, expansion of the ordinary mean ratio and the empirical count gives

$$
\begin{aligned}
\sqrt n\{p(\widehat I)-c\}
 &=\kappa-G_n\psi_p+o_p(1),\\
\sqrt n\{\widehat D(\widehat I)-D(\widehat I)\}
 &=G_n\psi_D+o_p(1).
\end{aligned}\tag{1}
$$

The same expansions hold uniformly on shrinking interior rank neighborhoods. The closed versus fractional count difference contributes $O(n^{-1/2})$ to the first line on this scale.

### 4.2. Local Gaussian increments

For either $L=n^{-1/3}$ or $L=n^{-1/2}$ set

$$
A_{nr}(t)=\sqrt{n/L}\{E_n(p_r+Lt)-E_n(p_r)\},\qquad r=1,2.
$$

On every compact time interval the two processes converge jointly to independent two-sided standard Brownian motions $B_1,B_2$, independent of the three global Gaussian variables in Section 2. Here and below process convergence is for the uniform metric on compacts, or equivalently the Skorokhod topology with continuous limits.

For finite-dimensional convergence, apply the triangular-array central limit theorem to disjoint increments and the global sums. The variance of a normalized local increment over time length $\ell$ tends to $\ell$. Cross-covariances for disjoint local intervals are $O(L)$, and those between the local and global variables are $O(\sqrt L)$ since the global functions are bounded near the two endpoints. Each normalized local summand is $O((nL)^{-1/2})$, and the global functions are square-integrable, proving Lindeberg's condition.

For tightness on a one-sided time segment $[0,M]$, condition on the number $N$ of uniforms falling in the corresponding segment of probability length $ML$. The rescaled locations inside it have the ordinary uniform empirical law. Decompose the centered count up to $t$ into its fluctuation around $Nt/M$ and the linear term $(N-nML)t/M$. Dividing by $\sqrt{nL}$, the first process is tight by the uniform empirical process theorem and $N/(nL)\to_p M$. The second is tight by the binomial variance. Apply this separately to the four sides of the two endpoints. The finite-dimensional limit identifies their joint law.

For $j_0=\lfloor n u_0\rfloor$, $j(t)=j_0+\lfloor nLt\rfloor$ and $l(j)=j+k-1$, use the order-statistic identity for $V_j$ to obtain

$$
\sqrt{n/L}\{V_{j(t)}-V_{j_0}\}
 =-A_{n1}\!\left(\frac{U_{(j(t))}-p_1}{L}\right)
  +A_{n1}\!\left(\frac{U_{(j_0)}-p_1}{L}\right).
$$

The analogous expression at the right rank uses $A_{n2}$ and $l(j)$. For $L=n^{-1/3}$ the two arguments in either expression are $t+o_p(1)$ and $o_p(1)$, uniformly on compact time intervals. Thus the scaled local differences of $V$ converge to $-B_1(t)$ and $-B_2(t)$. The case $L=n^{-1/2}$ is treated in Section 6.

### 4.3. Local widths and the argmin

Write $q'_n=(k-1)/n$. Uniformly near $u_0$ a Taylor expansion yields

$$
W_{nj}=W_{q'_n}(j/n)+Q'(j/n+q'_n)V_{l(j)}-Q'(j/n)V_j+O_p(n^{-1}).
$$

On the cube-root scale the difference of the deterministic terms from their values at $j_0$, multiplied by $n^{2/3}$, tends to $Ht^2/2$. The linear term caused by $q'_n-c=O(n^{-1/2})$ is negligible. Replacing the derivative coefficients by $g$ costs $O_p(Ln^{-1/2}+n^{-1})$ on compact local sets. Consequently,

$$
n^{2/3}(W_{n,j(t)}-W_{n,j_0})
 \ \Rightarrow\ g[B_1(t)-B_2(t)]+Ht^2/2 .
$$

The same expansion for $D_{nj}$ at the coarser cube-root scale gives $L^{-1}(D_{n,j(t)}-d_0)=st+o_p(1)$ uniformly on compacts. Since block means are increasing, the feasible grid approaches the whole real line or the stated half-line, with mesh tending to zero.

For completeness, the minimizing time is tight. Consider a shell of rank fractions $r\le |j/n-u_0|\le2r$ with $r\ge M n^{-1/3}$ and $r$ smaller than a fixed small constant. The population width difference from $j_0$ is bounded below by $Cr^2$ for large $n$, by positive curvature and $q'_n-c=O(n^{-1/2})$. With probability arbitrarily close to one, all order-statistic errors are bounded by $K_0n^{-1/2}$ for a fixed sufficiently large $K_0$. On this event both actual endpoint ranks in probability space stay within $C_0r$ of their respective centers. The variation of derivative coefficients and Taylor remainders contribute at most $C_1(K_0)(rn^{-1/2}+n^{-1})=o(r^2)$ uniformly over these shells. For the remaining increments,

$$
E\sup_{|v-p_i|\le C_0r}|E_n(v)-E_n(p_i)|^2\le C_2r/n .
$$

This follows by the signed partial-sum argument of Section 4.1 restricted to this probability segment, using squared symmetrization. Markov's inequality gives an upper bound $C_3/(nr^3)$ for an increment large enough to absorb a fixed fraction of the quadratic drift. Summing over dyadic shells from $Mn^{-1/3}$ gives $O(M^{-3})$. The feasible competitor in Section 4.1 has width difference $O_p(n^{-2/3})$ from the reference block by the local expansion, and consistency excludes the remaining distant ranks. Letting $M$ grow establishes tightness.

On compact sets, uniform convergence to a continuous process in a distributional representation and the converging feasible grids yield convergence of minimizers. Indeed any converging subsequence of feasible minimizers has a feasible limit and can be compared with grid points tending to each interior feasible point. Continuity extends the comparison to a boundary point. Uniqueness identifies the limit. Tightness removes the compact restriction.

The displacement and mass conclusions now follow from (1) and differentiability of $d_c$. For the width, local minimization changes the reference width by $O_p(n^{-2/3})$, negligible at root-$n$ scale. The reference width has first-order expansion $g(\kappa-G_n\psi_p)$ after centering and multiplying by $\sqrt n$, by the equal endpoint derivatives and the uniform order-statistic identity. Independence of the local processes and global Gaussian variables proves the probability statements.

## 5. When the shortest interval is already mean-preserving

Suppose $d_0=0$, retaining the unique interior minimum and positive curvature in Section 2. If $b_n=h n^{-1/3}+o_p(n^{-1/3})$ with $h>0$, Theorem A holds with

$$
K=[-h/s,h/s].
$$

Both constraints enter the local feasible set. The grid argument follows from $D_{n,j(t)}=sn^{-1/3}t+o_p(n^{-1/3})$. The reference block is feasible with probability tending to one. The locally bounded increment of order $1/n$ remains smaller than the band width. Tightness follows directly from the bounded limiting feasible domain. With deterministic evaluation allowance $e_n=h n^{-1/3}+o(n^{-1/3})$, the mean passes with probability tending to one because the argmin has no atom at either endpoint. This argument stops when $h=0$. A fitting allowance of order $n^{-1/2}$ requires a separate local limit.

## 6. Theorem B. The root-$n$ band around MPI

Here $u_0$ is the unique solution of $d_c(u_0)=0$. It is interior because the bottom and top mean displacements have opposite signs. The smoothness conditions of Section 2 at $p_1=u_0,p_2=u_0+c$ remain in force. We **drop** the requirement that $u_0$ minimize width, and reset $a,b,w,m,s,\psi_p,\psi_D$ and the Gaussian variables using this MPI, with $m=\mu$. Write

$$
\lambda=W_c'(u_0)=Q'(p_2)-Q'(p_1),\qquad
r=\partial_q d_q(u_0)|_{q=c}=(b-\mu)/c.
$$

Take $b_n=h/\sqrt n+o_p(n^{-1/2})$ with $h\ge0$ and $b_n\ge0$. Define $V$ by the following cases.

- If $h=0$, $V=0$.
- If $h>0$ and $\lambda\ne0$, $V=-h\,\mathrm{sign}(\lambda)$.
- If $h>0$ and $\lambda=0$, $V=h(2A-1)$ with $A\sim\mathrm{Beta}(1/2,1/2)$ independent of $(Z_p,Z_D,Z_1)$.

Then

$$
\begin{aligned}
 \sqrt n\,\widehat D(\widehat I)&\ \Rightarrow\ V,\\
 \sqrt n\,D(\widehat I)&\ \Rightarrow\ V-Z_D,\\
 \sqrt n\,\{p(\widehat I)-c\}&\ \Rightarrow\ \kappa-Z_p,\\
 \sqrt n\,(\widehat u-u_0)&\ \Rightarrow\ (V-\xi)/s,\qquad
 \xi=r(\kappa-Z_p)-sZ_1+Z_D .
\end{aligned}
$$

The estimated endpoints $\widehat a,\widehat b$ on the response scale, satisfy

$$
\sqrt n
\begin{pmatrix}\widehat a-a\\ \widehat b-b\end{pmatrix}
\ \Rightarrow\
\begin{pmatrix}
 Q'(p_1)R\\
 Q'(p_2)(R+\kappa-Z_p)
\end{pmatrix},
\qquad
R=(V-Z_D-r(\kappa-Z_p))/s .
$$

For deterministic $e_n=\eta/\sqrt n+o(n^{-1/2})$, $\eta\ge0$, joint success tends to

$$
\Phi(\kappa/s_p)\,
E\left[
\Phi\!\left(\frac{V+\eta}{s_D}\right)-
\Phi\!\left(\frac{V-\eta}{s_D}\right)
\right].
$$

At zero fitted allowance this is $\Phi(\kappa/s_p)[2\Phi(\eta/s_D)-1]$. An evaluation allowance of exactly zero therefore has limiting success zero despite exact fractional empirical balance. For fixed positive evaluation allowance and $b_n=O_p(n^{-1/2})$, mean success tends to one. A symmetric unimodal law with a smooth positive density at the MPI endpoints illustrates the arcsine case. No global symmetry is required.

### Proof

Any feasible block or pair lies near $u_0$ with high probability. The increasing sequence of block means brackets the band between any fixed neighboring probability fractions on opposite sides of $u_0$, by consistency of those individual trimmed averages. A feasible pair can extend this bracket by at most one rank on either side. The bound $D_{nj}=d_c(j/n)+O_p(n^{-1/2})$ uniformly in the interior neighborhood and $s>0$ then give $\widehat u-u_0=O_p(n^{-1/2})$. If $h=0$, (1) and the fractional count bound give $\sqrt n\,\widehat D=o_p(1)$ directly. Even if the selected hull uses an extra observation, its endpoints have only one additional rank difference.

For a local block $j(t)=\lfloor nu_0\rfloor+\lfloor\sqrt n t\rfloor$, the population probability at its lower endpoint satisfies

$$
\sqrt n\{U_{(j(t))}-p_1\}=t-G_n1_{\{Y\le a\}}+o_p(1)
$$

uniformly on bounded $t$ by the order-statistic identity and empirical equicontinuity. At the upper endpoint the corresponding expression is $t+\kappa-G_n1_{\{Y\le b\}}+o_p(1)$. Substituting into the differentiable map $(u,q)\mapsto d_q(u)$, then using (1), gives

$$
\sqrt n D_{n,j(t)}
 = st+r(\kappa-G_n\psi_p)-sG_n1_{\{Y\le a\}}+G_n\psi_D+o_p(1).
$$

This also holds for the displacement of the adjacent pair's closed hull, since the difference is $O_p(n^{-1})$. Thus for $h=0$ the displayed rank and endpoint laws follow. For $h>0$ the feasible grids converge jointly with the global variables to the random segment

$$
K_\xi=[(-h-\xi)/s,(h-\xi)/s] .
$$

Since consecutive displacement increments are locally $O_p(n^{-1})$, the selected hull is a single block with probability tending to one. When $\lambda\ne0$, the local width difference multiplied by $\sqrt n$ converges uniformly on compact sets to $\lambda t$ by the same endpoint expansions. Its minimizer over the segment is the left or right endpoint according to the sign of $\lambda$, giving the second case of $V$.

When $\lambda=0$, use Section 4.2 with $L=n^{-1/2}$. In the local order-statistic identity, the two limiting time arguments at the lower endpoint are $t-Z_1$ and $-Z_1$. At the upper endpoint they are $t+\kappa-Z_1-Z_p$ and $\kappa-Z_1-Z_p$. Joint convergence and continuity permit these random arguments, first confining all shifts to deterministic compacts with arbitrarily high probability. Conditional on the limiting global vector, the shifts are fixed. Brownian stationary increments therefore give independent two-sided Brownian motions started at time zero for the two local differences. Their conditional laws do not depend on the global vector.

The deterministic width drift over bounded root-$n$ neighborhoods is $O(n^{-1})$ because $\lambda=0$ and $Q$ is twice continuously differentiable there. The derivative-coefficient and Taylor remainder terms have the same or smaller order. After multiplication by $n^{3/4}$ the only surviving terms are the two local increments, yielding

$$
n^{3/4}(W_{n,j(t)}-W_{n,j_0})\ \Rightarrow\ \sqrt2\,gB(t).
$$

Conditional on the global Gaussian vector, the minimizer over $K_\xi$ has the classical Brownian arcsine distribution for its relative location on this segment. The law is unchanged by taking a minimum instead of a maximum. The relative location is independent of the global vector because its conditional law is constant. The converging-grid argmin argument of Section 4.3 now gives $\sqrt n\,\widehat D\Rightarrow -h+2hA$. Equation (1) and the endpoint expansions give the remaining claims. Independence of $Z_p$ and $Z_D$ at MPI and the continuity of the normal distributions yield the joint success expression.

### Numerical check of the arcsine case

This is a development diagnostic using the existing solver from the revision study. In a standard Normal population with $c=.90$, $\kappa=1.645\sqrt{c(1-c)}$ and $h=\eta=.8$, the target second moment of $\sqrt n\widehat D/h$ is $1/2$. The limiting joint success is approximately .5923. To obtain the latter, write $a_0=\Phi^{-1}(.95)$ and $v=1-c+2a_0\phi(a_0)$, where $\phi$ is the standard normal density. Then $s_D^2=v+(1-v)(1/c-1)^2$ and integrate the formula in Theorem B over the arcsine law. The table uses 4,000 replications per size.

| $n$ | Estimated second moment | Content success | Joint success |
|---:|---:|---:|---:|
| 1,000 | .407 | .898 | .664 |
| 4,000 | .437 | .907 | .630 |
| 16,000 | .458 | .930 | .626 |
| Limit | .500 | .950 | .592 |

In particular, the finite-sample content error remains material even at the largest size. These are local normal margins, not the simultaneous scan counts. The pilot illustrates slow convergence and cannot validate an asymptotic law. A deterministic check of the same code is that $\sqrt n|\widehat\delta|\le h$ by construction.

Run the following in the directory containing the original revision solver, using the package versions in its README. The reported second moment uses the fractional tilt, asymptotically equivalent to the closed-hull displacement at this scale.

~~~python
import numpy as np
from scipy.special import ndtr, ndtri
from fractional import solve

rng = np.random.default_rng(5195)
c, z, h = .9, 1.645, .8
a0 = ndtri(.95)
v = 1-c + 2*a0*np.exp(-a0**2/2)/np.sqrt(2*np.pi)
sd = np.sqrt(v + (1-v)*(1/c-1)**2)
nodes = np.polynomial.chebyshev.chebgauss(200)[0]
print(ndtr(z)*np.mean(ndtr((h*nodes+h)/sd)-ndtr((h*nodes-h)/sd)))
for n in (1000, 4000, 16000):
    k = int(np.round(n*c+z*np.sqrt(n*c*(1-c))))
    rows = []
    for _ in range(100):
        x = np.sort(rng.normal(size=(40, n)))
        a, b, delta, _, ok = solve(x, k, h/np.sqrt(n))
        assert ok.all() and np.all(np.abs(delta)*np.sqrt(n) <= h+1e-9)
        p = ndtr(b)-ndtr(a)
        d = (np.exp(-a*a/2)-np.exp(-b*b/2))/(np.sqrt(2*np.pi)*p)
        rows.append(np.stack([delta*np.sqrt(n)/h, p, d*np.sqrt(n)], axis=1))
    t, p, d = np.vstack(rows).T
    print(n, np.mean(t*t), np.mean(p>=c), np.mean((p>=c)&(abs(d)<=h)))
~~~

## 7. Literature and scope

- [Kim and Pollard, *Cube root asymptotics*, Annals of Statistics 18 (1990), 191–219](https://www.stat.yale.edu/~pollard/Papers/KimPollard90AS.pdf). Example 6.1 analyzes the ordinary shorth for mass one half. Lemma 2.6 gives uniqueness of Gaussian extrema under nondegenerate increments. The ordinary shorth cube-root rate and Brownian-plus-quadratic limit are established results. The proof above adds the empirical mean band and the moving feasible domain.
- [Grübel, *The length of the shorth*, Annals of Statistics 16 (1988), 619–628](https://www.ivfm.uni-hannover.de/en/institute/personenverzeichnis/rudolf-gruebel/publications). Kim and Pollard's Example 6.1 also discusses the connection to Grübel's length result. A root-$n$ limit for ordinary shorth length is precedent, independent of how the empirical constraint is introduced.
- [Groeneboom, *Brownian motion with a parabolic drift and Airy functions* (1989), Corollary 3.2](https://link.springer.com/content/pdf/10.1007/BF00343738.pdf). The unrestricted Brownian extremum location is classical. The moving half-line in Theorem A should be treated separately.
- [Manjunath Krishnapur, lecture 18 (notes by Rui Dong), *The Zero Set and Arcsine Laws of Brownian Motion*, Theorem 18.3](https://www.stat.berkeley.edu/~pitman/s205s03/lecture18.pdf). This gives the location law used in Theorem B. The arcsine identity itself is classical.

The candidate contributions here are the specialization to the retained-minus-overall mean restriction, the joint limit with content, and the change of local scale when both sides of the mean band close at MPI. These proofs do not establish priority. They do not cover multiple shortest windows, endpoint optima, vanishing curvature in Theorem A, ties or dependence. The procedures have no claimed uniform error control near an unknown transition. In particular, choosing between the active and inactive formulas after testing for contact requires additional analysis.
