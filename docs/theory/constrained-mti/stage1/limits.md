# How much can a uniformly valid interval exclude?

Research supplement for the constrained mean-tilted interval study, 15 December 2026

## Scope

Let $Y_1,\ldots,Y_n$ be iid from a continuous law $F$ with finite mean $\mu_F$. An interval rule returns a measurable closed interval $I=[L,U]$, possibly with extended endpoints, and may use independent randomization. A failure to return counts as failure of the requested guarantee. Write

$$
p_F(I)=F(I),\qquad D_F(I)=E_F[Y\mid Y\in I]-\mu_F,\qquad
S_F=\{p_F(I)\ge c,\ |D_F(I)|\le e\},
$$

where zero mass fails and $0<c<1$. Unless explicitly indicated, the allowance $e\ge0$ is an absolute number held fixed across comparison laws. Write $\mathbb P_F$ for probability over the sample and any randomization. A rule is honest on a class $\mathcal F$ if $\inf_{F\in\mathcal F}\mathbb P_F(S_F)\ge1-\alpha$. The same measurable rule is used across the class. In particular, a rule given the true population mean as an input need not satisfy the arguments below. Intervals with zero width, failed fits and empty answers can be assigned width zero when lower-bounding unconditional expected width.

The most relevant result for the main article is Theorem 1. It explains why exact empirical mean balance and exact population mean protection behave differently even on known bounded support. Theorems 2–4 address the scope and efficiency of finite-sample certificates.

## 1. A lower limit on small absolute allowances

**Theorem 1 (near-full content when the allowance shrinks too fast).** Fix a continuous, nondegenerate $F$ with finite second moment. Suppose the model contains a neighborhood of $F$ along each of the bounded-score paths

$$
dF_t(y)=\exp\{tS_M(y)-A(t)\}\,dF(y),\quad
S_M(y)=M\tanh(y/M),\quad A(t)=\log E_F\exp\{t S_M(Y)\}
$$

for arbitrarily large $M$. On bounded support it suffices to have the single path $S(y)=y$ after centering if desired. Fix $0<\gamma<1$. For rules honest at allowance $e_n$, constants $K,\kappa,h_0,e_0>0$ depending on $F,c,\gamma$ and the path exist such that, whenever $e_n\le e_0$ and $0<h\le h_0$,

$$
\mathbb P_F\{p_F(I_n)\le1-\gamma\}
\ \le\ \alpha+K\sqrt n\, h+\frac{e_n}{\kappa h}. \tag{1}
$$

Here a failed return has mass zero. Two consequences follow.

- At $e=0$, for each finite $n$, $\mathbb P_F\{p_F(I_n)=1\}\ge1-\alpha$.
- If $e_n=o(n^{-1/2})$, then $\liminf_n\mathbb P_F\{p_F(I_n)>1-\gamma\}\ge1-\alpha$ for every fixed $\gamma>0$. This permits an exceptional set of probability $\alpha$. An empirical optimizer of asymptotic content $c<1$ cannot provide this uniform guarantee.

**Proof.** Compactify the endpoint space to ordered pairs in $[-\infty,\infty]^2$. Under atomlessness, interval mass and its first two unnormalized moments are continuous in the endpoints, by dominated convergence. On the compact set

$$
\mathcal K=\{I:c/2\le p_F(I)\le1-\gamma\},
$$

the conditional moments are continuous too. At any $I=[a,b]\in\mathcal K$ with $D_F(I)=0$, both omitted tails must have positive probability. Omitting just one tail would move the retained mean strictly in the opposite direction. Thus $a,b$ are finite. The function $(y-a)(y-b)$ is strictly negative inside the interval and strictly positive outside except at endpoints. Its full expectation is strictly larger than its retained expectation. Because the means agree, the difference equals

$$
\operatorname{Var}_F(Y)-\operatorname{Var}_F(Y\mid I)>0 .
$$

On the compact subset of perfectly balanced intervals this gap has a positive minimum if that subset is nonempty. Differentiating the tilted mean gives

$$
\partial_t D_{F_t}(I)=
\operatorname{Cov}_{F_t}(Y,S_M(Y)\mid I)
-\operatorname{Cov}_{F_t}(Y,S_M(Y)).
$$

At $t=0$ this derivative converges uniformly on $\mathcal K$ to the conditional variance minus the overall variance. Indeed $S_M(Y)\to Y$ in $L^2(F)$, and all conditional expectations have denominators bounded below by $c/2$. Choose $M$ large enough for the derivative to be strictly negative on the balanced subset. Continuity and compactness now give $\kappa,\eta,h_0>0$ such that $\partial_tD_{F_t}(I)\le-\kappa$ on $\mathcal K$ when $|D_F(I)|\le\eta$ and $|t|\le h_0$. If the balanced subset is empty, the continuous function $|D_F|$ is bounded away from zero on nonempty $\mathcal K$, and this derivative condition is unnecessary.

Shrink $h_0$ and choose $e_0$ small enough that success under any $|t|\le h_0$ with $p_F(I)\le1-\gamma$ requires $I\in\mathcal K$ and $|D_F(I)|\le\eta$. This follows from uniform convergence of the masses and conditional first moments on $\mathcal K$ and the bounded density ratios. If $\mathcal K$ is empty or no such interval is balanced, the set of successful $t$ below is empty for each of these outputs.

For any fixed output with $p_F(I)\le1-\gamma$, the set of $t\in[-h,h]$ for which it succeeds has length at most $2e_n/\kappa$ by the derivative bound. Fixing an output here is legitimate because the next averaging step uses one common sampling law. In fact

$$
\operatorname{KL}(F^{n}\,\Vert\,F_t^{n})
=n[A(t)-tA'(0)]\le nM^2t^2/2 ,
$$

using $A''=\operatorname{Var}_{F_t}(S_M)\le M^2$. Pinsker's inequality and honesty give $\mathbb P_F(S_{F_t})\ge1-\alpha-M\sqrt n\,|t|/2$, with the indicator evaluated at $F_t$ but the data drawn from $F$. Independent auxiliary randomization does not change this bound. Integrating uniformly over $[-h,h]$ and applying Fubini bounds the same average above by $\mathbb P_F(p_F>1-\gamma)+e_n/(\kappa h)$. This proves (1) with $K=M/4$ or any larger constant. For the bounded linear path use its sup norm after centering.

Let $h\downarrow0$ at fixed $n$ for zero allowance, then let $\gamma\downarrow0$. Otherwise choose $h$ with $e_n\ll h\ll n^{-1/2}$, for instance $h=n^{-1/2}\sqrt{\sqrt n\,e_n+1/n}$. This proves both claims. $\square$

**Consequences and scope.** The conclusion also holds for standardized allowances $r_n=o(n^{-1/2})$ by replacing $e_n$ in the argument with $r_n\sup_{|t|\le h_0}\sigma_{F_t}$, finite by bounded density ratios. For an unrestricted bounded-support class no shape restriction is needed. For a shape-constrained submodel check path membership. A known symmetry center, a specified mean or strong parametric restrictions can invalidate the path assumption. This result concerns the true conditional mean of a selected interval. It leaves exact sample-level fractional balance completely possible.

**The order is attainable on bounded support.** Suppose the known range has length $R$ and observations are distinct. Let $q=k/n$ where $k$ is the simultaneous scan count at confidence $1-\alpha/2$, and choose the zero-tilt fractional MTI hull at that mass. Assume $2\le k<n$. It includes $k$ or $k+1$ observations, and its ordinary empirical retained mean differs from $\bar Y$ by at most $R/(k+1)$. On the event $\|F_n-F\|_\infty\le\eta=\sqrt{\log(4/\alpha)/(2n)}$, uniformly over closed intervals, empirical and true masses differ by at most $2\eta$. After translating the support to $[0,R]$, the same bound times $R$ holds for the first unnormalized moment, by layer-cake integration of interval indicators. The overall means differ by at most $R\eta$. Thus on the scan and DKW events together,

$$
|D_F(I)|\le R/(k+1)+R\eta(1+4/c).
$$

A union bound gives confidence at least $1-\alpha$. The count satisfies $k/n\to c$ for fixed $c,\alpha$, by uniform convergence for intervals on the probability scale, so the actual mass tends to $c$ in probability. This elementary sufficient constant is deliberately loose. The earlier signed bound in the joint note can be tighter. Together with (1) this separates the attainable and unattainable orders for uniform inference with nontrivial mass on a known bounded range. It does not determine a sharp leading constant.

## 2. Unrestricted absolute displacement

**Theorem 2 (both infinite endpoints are forced).** Suppose the class includes each continuous reference $F$ of interest and its mixtures

$$
G_{\pi,T}=(1-\pi)F+\tfrac\pi2\,H_{T}+\tfrac\pi2\,H_{-2T},
$$

where $H_s$ is a fixed smooth, mean-zero, compactly supported density translated to $s$, $T$ can grow without bound and $\pi$ can be arbitrarily small and positive. At any finite absolute $e$ and fixed $n$, every honest rule must satisfy $\mathbb P_F(I=\mathbb R)\ge1-\alpha$.

**Proof.** Under $G_{\pi,T}$, the event that all observations came from $F$ has probability $(1-\pi)^n$. Hence

$$
\mathbb P_F(S_{G_{\pi,T}}^c)\le\alpha/(1-\pi)^n. \tag{2}
$$

The mixture mean is $(1-\pi)\mu_F-\pi T/2$. For each fixed finite interval, its retained mean eventually stays bounded or its mass is zero. For a right-unbounded interval with finite left endpoint the retained mean diverges positively. For a left-unbounded interval with finite right endpoint the retained mean is at most $-\pi T+O(1)$ since it admits all of the negative component and none of the positive component, with denominator at most one. Every proper interval therefore fails eventually. Dominated convergence in (2), followed by $\pi\downarrow0$, proves the result. $\square$

Finite variance alone, or even existence of every polynomial moment for every law, does not remove this obstruction. The comparison uses a class with no common tail bound. In a half-line model use one-sided contamination to force an infinite upper endpoint. The previous same-mode gamma construction demonstrates failure of everywhere-finite answers even with strict unimodality. It does not justify the two-sided claim for a restricted unimodal class.

## 3. Standardized displacement and necessary sample size

**Theorem 3.** For the requirement $|D_G|\le r\sigma_G$ with $r>0$, put $c_r=\max(c,1/(1+r^2))$. Assume the class contains the one-sided mixtures $G=(1-\pi)F+\pi H_T$ of a finite-variance reference and a compact smooth component translated to arbitrarily large $T$, for all $\pi>1-c_r$ sufficiently near $1-c_r$. Then any honest procedure must satisfy

$$
\mathbb P_F(U<+\infty)\le\alpha/c_r^n . \tag{3}
$$

Failures to return are counted in the left-hand probability. A rule returning finite endpoints almost surely therefore requires $n\ge\lceil\log(\alpha)/\log(c_r)\rceil$.

**Proof.** For a fixed finite upper endpoint the added component is eventually missed, and the content is at most $1-\pi$. When $1-\pi<c$ this alone proves failure. Otherwise the retained mean is bounded whenever the interval has positive mass, while $\mu_G=\pi T+O(1)$ and $\sigma_G/T\to\sqrt{\pi(1-\pi)}$. The standardized shift converges to $\sqrt{\pi/(1-\pi)}>r$ when $1-\pi<1/(1+r^2)$. Use Fatou's lemma in (2) with the one-sided mixture, then let $\pi\downarrow1-c_r$. $\square$

Cauchy–Schwarz gives $|D|/\sigma\le\sqrt{(1-p)/p}$, so a sufficient finite-sample rule uses content $c_r$ at full confidence. The range already suffices when $1-c_r^n-n(1-c_r)c_r^{n-1}\ge1-\alpha$. For $c=.90,\alpha=.05$ the sample-size comparison is

| Relative allowance $r$ | Necessary for finite endpoints on this class | Sufficient via the range |
|---|---:|---:|
| .05 | 1,200 | 1,901 |
| .10 | 302 | 478 |
| .20 | 77 | 122 |
| .30 | 35 | 56 |

These are distinct bounds. When the mean constraint dominates and $r\downarrow0$, both grow as $r^{-2}$ at fixed confidence. The standardized rule must not be supplied an oracle SD for the lower-bound experiment. In the upper bound the SD is part of the target and is never estimated. The comparison does not establish optimality of the simultaneous scan or universal impossibility between the two columns.

## 4. Stronger width bounds with a known support

Assume the class contains a continuous reference law $F$ on $[0,1]$ and mixtures with a smooth upper component $H_h$ supported in $[1-h,1]$ as $h\downarrow0$. Write $\mu=\mu_F$, $G_h=(1-\pi)F+\pi H_h$, $M_F^+(p)=p^{-1}\int_{1-p}^1Q_F(t)\,dt$. Let $V$ be the shortest width meeting the two requirements for $F$ and $W_+$ the infimum of widths among such intervals with upper endpoint at least 1. The entire known range qualifies so $V\le W_+\le1$.

**Earlier calculation.** When $0<\pi<1-c$ and

$$
\pi(1-\mu)>e+M_F^+(c/(1-\pi))-\mu, \tag{4}
$$

every interval missing the added component fails for $G_h$ for all sufficiently small $h$. Indeed it needs baseline mass at least $c/(1-\pi)$, whose maximum possible conditional mean is the top-fraction average by monotonicity of quantiles. Thus $\mathbb P_F(U\ge1)\ge[1-\alpha/(1-\pi)^n]_+$. This verifies the earlier sharpening in the revision code. The test is sufficient, and solving its equality gives a limiting threshold by continuity and monotonicity. The inequality is strict before taking limits.

**Theorem 4 (intersection with success under the reference law).** For $2e<1-\mu$, let $\pi_*=2e/(1-\mu)$ and

$$
B_*=\left[1-\alpha-\alpha/(1-\pi_*)^n\right]_+.
$$

Then

$$
\mathbb P_F(S_F,\ U\ge1)\ge B_*,
\qquad
E_F|I|\ge(1-\alpha)V+B_*(W_+-V). \tag{5}
$$

**Proof.** Take $\pi>\pi_*$. For sufficiently small $h$, $\mu_{G_h}-\mu_F>2e$. An interval with $U<1-h$ has the same retained mean under both laws whenever its baseline mass is positive. It cannot meet both mean requirements. Therefore $S_F\cap S_{G_h}$ forces $U\ge1-h$. The intersection has probability at least $1-\alpha-\alpha/(1-\pi)^n$ under the baseline sampling law by (2) and honesty for $F$. Let $h\downarrow0$ using the inclusion in the fixed decreasing events $S_F\cap\{U\ge1-h\}$, then take $\pi\downarrow\pi_*$. On $S_F$ the width is at least $V$ and on the intersection it is at least $W_+$. Integrating proves (5). $\square$

The two tests complement each other. If $1-\pi<c$ or (4) holds, an upper-boundary probability follows without first requiring $S_F$. For (5) the earlier threshold can be used in place of $\pi_*$ whenever smaller. Reflection yields the analogous lower endpoint bound. When joint validity forces both endpoints on large overlapping events, their intersection gives a full-support probability by inclusion–exclusion.

### Numerical audit of the Beta example

For $F=\mathrm{Beta}(1,8)$, $n=100$, $c=.90$, $\alpha=.05$, take the **same absolute** $e=.05\sqrt{8/810}$ for all laws in the comparison. The mean is $1/9$, the SD is $\sigma=\sqrt{8/810}$, and $Q(t)=1-(1-t)^{1/8}$. Equation (4) yields the earlier threshold .01660594 and endpoint probability bound .73318.

Using (5), $\pi_*=.01118034$ and $B_*=.79609216$. For an interval reaching 1 with lower endpoint $\ell\ge0$, the retained mean is $\ell+(1-\ell)/9$. Thus $\ell\le\min\{Q(.1),9e/8\}$ and $W_+=1-9e/8=.99440983$. The density is strictly decreasing, so $V$ is attained at the leftmost mass-.90 window satisfying $D=-e$. Solving for its lower probability gives .06266195 and $V=.32893543$. Consequently

$$
\mathbb P_F(S_F,\ U\ge1)\ge .79609,\qquad
E_F |I|/\sigma\ge8.47515.
$$

This improves the earlier $6.78\sigma$ width bound. It is a restriction on a rule honest over the stated class. A model known to be exactly Beta or to have a decreasing density can exclude the comparison alternatives. At $e=.20\sigma$ the intersection argument gives no informative lower bound at this sample size.

The following independent arithmetic reproduces the width calculation in Python.

~~~python
from math import sqrt
from scipy.optimize import brentq

sigma = sqrt(8 / 810)
e = .05 * sigma
c = .90
quantile = lambda t: 1 - (1 - t) ** (1 / 8)

def displacement(u):
    a, b = quantile(u), quantile(u + c)
    return (8 / 9) * (a * (1 - a)**8 - b * (1 - b)**8) / c

u = brentq(lambda t: displacement(t) + e, 0, 1 - c)
V = quantile(u + c) - quantile(u)
W = 1 - min(quantile(1 - c), 9 * e / 8)
pi = 2 * e / (1 - 1 / 9)
B = max(0, .95 - .05 / (1 - pi)**100)
print(u, V, W, pi, B, (.95 * V + B * (W - V)) / sigma)
~~~

### One further direction

For a fixed mixture, define $V_{\cap}(F,G)$ to be the minimum width feasible under both $F$ and $G$, with $+\infty$ if there is no feasible interval. The same transfer gives $\mathbb P_F\{|I|\ge V_{\cap}\}\ge [1-\alpha-\alpha/(1-\pi)^n]_+$. Vary the alternative deterministically to obtain a lower envelope of width survival probabilities at each fixed width, then integrate. This argument takes a supremum of deterministic lower bounds on the same probability at each width. It does not assert simultaneous sampling success for a continuum of alternatives. Close alternatives with a bounded likelihood ratio can also be handled by direct testing instead of a latent mixture label.

## 5. Literature and novelty assessment

This is a targeted screen for the lower bounds. The exact empirical loss solution and the fixed-positive-allowance asymptotics require separate priority checks.

- [Bahadur and Savage (1956), The nonexistence of certain statistical procedures in nonparametric problems](https://doi.org/10.1214/aoms/1177728077) is the classical obstruction for unrestricted mean inference. [Romano and Wolf (2000)](https://doi.org/10.1214/aos/1015951997) discuss finite-sample nonparametric inference and efficiency with bounded observations. [Bertanha and Moreira (2020)](https://www.sciencedirect.com/science/article/pii/S0304407620301366) place the impossibility phenomenon in a broader testing and confidence-set framework. A claim of discovering unrestricted mean impossibility would be inaccurate. Theorem 2 specializes this logic to the selected interval itself and forces both infinite endpoints on the same event.
- [Cai and Low (2004), An adaptation theory for nonparametric confidence intervals](https://doi.org/10.1214/009053604000000049), and [Shekhar and Ramdas, On the near-optimality of betting confidence sets for bounded means](https://arxiv.org/abs/2310.01547) give related lower-bound perspectives on confidence length or width. The parameter of those confidence sets and the physical width of an interval selecting observations are different objects. Testing two nearby laws, exponential tilting, Pinsker's inequality and intersection bounds are established techniques.
- [Wilks (1941)](https://doi.org/10.1214/aoms/1177731788) supplies the classical tolerance-limit sample-size comparison. [Di Bucchianico, Einmahl and Mushkudiani (2001)](https://doi.org/10.1214/aos/1013203456) address adaptive shortest tolerance regions. These are core references for the content side. The standardized-displacement upper bound is a direct use of the covariance inequality. [Massart (1990)](https://doi.org/10.1214/aop/1176990746) supplies the sharp DKW confidence constant.
- [Pouplin et al. (2024), Relaxed quantile regression](https://proceedings.mlr.press/v235/pouplin24a.html), and the [authors' MTI preprint](https://arxiv.org/abs/2607.26098) supply the residual-product and mean-tilt context. Theorem 1 is a statement about honest population protection under small allowances for **any** interval rule. It does not depend on fitting a particular loss. Distribution-free *conditional predictive* impossibility, as in [Barber et al.](https://arxiv.org/abs/1903.04684), concerns a different conditioning event and should not be invoked as a proof.

Searches combining tolerance or shortest intervals, retained or truncated means, displacement, exact balance, selection, contamination and impossibility did not identify a direct prior statement of (1), (3) or (5). The most distinctive argument is the uniform variance-gap derivative for proper balanced intervals in (1), together with the attainable order. Equations (3) and (5) are shorter specializations of classical lower-bound reasoning. The novelty claim should be limited to the stated constrained-interval conclusions pending further review. None of these arguments establishes a minimax-optimal constant for the proposed algorithm.
