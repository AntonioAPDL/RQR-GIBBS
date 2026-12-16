# When a known variance helps and when it hurts

This extends [the no-bump calculation](README.md) to any fixed number of rare observations. Both sequences have **variance one** and the same absolute allowance .10. The known-variance method performs better on one sequence and worse on the other. These are varying laws, so there is no contradiction with pointwise validity.

## 1. Two sequences and their central optima

Use $c=.90$, $\gamma=.95$ and $e=.10$. In intermediate X units, a central draw $X_0$ has mean $\mu_0$ and unit variance. Independently replace it with probability $\pi_n=\lambda/n$ by

$$
\mu_0+\varepsilon\Delta_n+\sqrt7(2U-1),\qquad
\Delta_n=M\sqrt{n/(1-\pi_n)},\quad U\sim\operatorname{Beta}(3,3),
\quad\varepsilon\in\{1,-1\}.
$$

Report $Y=X/h$ with $h=\sqrt{1+\lambda M^2}$. Both mixture components have variance one and their mean difference is $\varepsilon\Delta_n$. The full distribution has variance $h^2$ in X units, hence variance one in Y units. Work below in X units, with allowance $he$.

1. **High bump.** Use $X_0\sim\operatorname{Exp}(1)$, $\varepsilon=1$, $\lambda=1$ and $M=2$. The central optimum is strictly active at the lower displacement bound, as shown in [Section 5](README.md).
2. **Low bump.** Let $A$ be the difference of independent exponential variables with rates 1 and 9 in that order. Set $X_0=(A-8/9)/(\sqrt{82}/9)$, $\varepsilon=-1$, $\lambda=.1$ and $M=3$. The density of A is $.9\exp(9x)$ on $x<0$ and $.9\exp(-x)$ on $x\ge0$. For the mass-.90 window its width derivative on $0<u<.10$ is $1/(.10-u)-1/(9u)$ in A units. The minimum is at $u=.01$. The standardized displacement there is $-.226025<-.10\sqrt{1.9}$. To verify it, for $x<0$ the partial first moment is $F_A(x)(x-1/9)$, and for $x\ge0$ it is $8/9-(1-F_A(x))(x+1)$. Since the displacement increases strictly to a positive value, the constrained minimum occurs at its lower feasible start $u_*\approx.04009159$, with strictly positive width derivative. Its endpoints are interior and strictly on opposite sides of the density mode.

Both central optima satisfy strict lower activity. The laws with the added bump also have positive continuous densities throughout the interiors of their supports for large n. For either sign, a central window of mass $c/(1-\pi_n)$ with central displacement $-he+\varepsilon\pi_n\Delta_n$ achieves exactly the required mixture mass and lower displacement. It exists by interior bracketing, tends to the central optimum and has bounded width. Intersecting the bump while containing mass c requires a diverging width, because a fixed compact set of central mass greater than $1-c$ must be intersected by every mass-c interval for all large n. Among intervals avoiding the bump, width minimization reduces to the central problem with this perturbed mass and band. Compactness of bounded-width competitors hitting the compact set and uniqueness of the central optimum localize all minimizing intervals to that optimum. The width derivative stays strictly positive there and displacement increases strictly with rank. Thus the mixture optimum is unique and strictly active for all sufficiently large n. Each individual law has moments of all orders.

## 2. The conditional experiment

Let $J_n$ count replacements. Denote the central exponential or standardized asymmetric Laplace law by P. Write $v,\rho$ for the central displacement SD and oriented correlation at its mass-c optimum with allowance he. Let $\Phi_2$ and $z,t_0$ be as in [the pointwise argument](README.md).

**Theorem.** Conditional on $J_n=j$ for any fixed nonnegative integer j, joint success for the fractional pilot and refit tends to

$$
P_j=\Phi_2\left(z,\frac{L_j+\varepsilon(j-\lambda)M}{v};\rho\right).
$$

The limiting inward margins in X units are

$$
L_j=
\begin{cases}
t_0\sqrt{v^2+jM^2} &\text{common pilot SD},\\
t_0\sqrt{v^2+\lambda M^2} &\text{known global variance with fitted internal variance},\\
t_0 h&\text{global SD directly}.
\end{cases}
$$

The unconditional limit is $\sum_{j\ge0}\exp(-\lambda)\lambda^j P_j/j!$.

**Proof.** Condition on j. The $m_n=n-j$ central observations are iid P and independent of the j bump values. No random ordering is relevant to the exact fitter. For fixed j the difference between the full and central sample means and the difference between the full and central population means satisfy

$$
\sqrt n(\bar X-\bar X_0)=\varepsilon j M+o_p(1),\qquad
\sqrt n(E X-\mu_0)=\varepsilon\lambda M+o(1).
$$

The first equality follows by writing the mean difference as $n^{-1}\sum_{i\ {\rm replaced}}(X_i-\bar X_0)$ and using the bounded bump residuals. The second is exact before taking the limit. The empirical full variance tends to $1+jM^2$ since the j remote squared observations contribute $jM^2+o_p(1)$ to the empirical second moment.

**Localization of both fits.** The farthest central observation divided by $\sqrt n$ in absolute value tends to zero by its finite second moment. The j replacements are all on one side, at distance $(M+o_p(1))\sqrt n$ from the central observations when j is positive. The central observations alone admit a bounded-width, strictly feasible slice with probability tending to one. Indeed $k_n/m_n\to c$, so approximate the interior central zero-displacement window with the central empirical quantiles. The sample mean shift just derived vanishes. Every slice using any replacement must also use central observations since $k_n>j$ eventually. Its width diverges. Therefore the pilot lies entirely in the central sample with probability tending to one.

For any central slice let $\delta^0$ denote its empirical displacement relative to $\bar X_0$ and let $\Delta_{\rm emp}=\bar X-\bar X_0$. Its actual empirical constraint is

$$
-b_n+\Delta_{\rm emp}\le \delta^0\le b_n+\Delta_{\rm emp}.
$$

For the pilot $b_n=he$. Both edges converge to their central targets. The consistency proof of [Stage 2 Lemma 1](../../stage2/joint.md) still applies. Every limiting slice is feasible and arbitrarily close strictly feasible interior competitors approximate the unique optimum. Thus the pilot converges to this optimum and its internal variance converges to the central retained variance. The empirical pilot variance identity now gives the first margin in the display, and the true variance substitution gives the second. The third uses h directly. Each is finite, so the refit has $b_n=he-L_j/\sqrt n+o_p(n^{-1/2})$. The bounded competitor, separation of the bumps and consistency argument therefore apply to the refit as well.

**The two slacks.** The central sample still uses $k_n$ and satisfies $\sqrt{m_n}(k_n/m_n-c)\to s_pz$, since j is fixed. On this sample the lower empirical edge binds to order $o_p(1/\sqrt n)$. Indeed the slice at exact tilt $-b_n+\Delta_{\rm emp}$ exists by continuity and interior bracketing, has the same central limit in location, and meets the other inequality with positive limiting slack. Compare its width with the optimizer as in [Proposition 1](README.md). Substitution cancels the two leading central empirical process terms and the positive displacement derivative forces $\sqrt n(b_n+\delta^0-\Delta_{\rm emp})=o_p(1)$. No assumption of independence of the pilot and refit enters.

The central empirical process on the consistent refit gives the same Gaussian pair $(X_p,Z_D)$ as for a purely central sample. The population mixture mass of a central interval H avoiding the bump equals $(1-\pi_n)P(H)$ and its displacement is $D_P(H)-\varepsilon\pi_n\Delta_n$. The scaled mass slack therefore tends to $s_p(z-X_p)$. The scaled lower mean slack jointly tends to

$$
L_j+\varepsilon(j-\lambda)M-vZ_D.
$$

The other mean slack tends to $2he$ before scaling. No boundary has positive limiting probability. This proves the conditional formula. Finally $J_n$ converges to a Poisson variable of mean $\lambda$ and $P(J_n>K)\le\lambda/K$. Sum first over $j\le K$ and send K to infinity. $\square$

## 3. Consequences

| Sequence | Common | Known variance | Direct global SD |
|---|---:|---:|---:|
| High bump | .711907 | .988526 | .990887 |
| Low bump | .979113 | .918534 | .928918 |

These are joint success limits, evaluated in [mixtures.csv](mixtures.csv) with the first 32 Poisson terms. For either mean the omitted weight is less than $10^{-34}$ by the geometric bound on successive terms. The [calculation](limits.py) uses central partial moments and Gaussian quadrature. The known-variance failure also follows without summing the series.

**A direct bound.** In the low-bump experiment exactly one rare observation occurs with limiting probability $.1\exp(-.1)$. The sample displacement correction must contend with a downward shift of $2.7$ in scaled units. Since $v\le1$, both external margins are at most $t_0\sqrt{1.9}$. Thus the Gaussian threshold for displacement is at most $t_0\sqrt{1.9}-2.7<-.368$. Their unconditional failure probabilities have lower limits of at least $.1\exp(-.1)\Phi(.368)>.058$. The central SD $v=.775016$ gives conditional joint probabilities .208833 with the known variance and .317110 with the direct global SD. In this case the empirical score uses the outlier's squared size and the external calibration does not, reversing their ordering in the high-bump experiment.

These failures occur with fixed population variance and allowance. They concern these selected procedures. They do not prove impossibility for all methods with a known variance. The simple no-bump bootstrap calculation in [Section 5](README.md) uses only j=0. For j positive the empirical leverage condition can fail, so one cannot insert the fixed-law bootstrap quantile into this theorem.
