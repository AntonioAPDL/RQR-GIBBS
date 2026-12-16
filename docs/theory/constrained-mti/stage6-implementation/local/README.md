# What a centered Gaussian calculation can miss

[Decision checks](gaussian.py) · [Controls](controls.csv) · [Finite grids](shifts.csv) · [Diffuse priors](diffuse.csv)

This diagnostic concerns only the two-dimensional Gaussian experiment in the [local theory](../theory/minimax.md). The coordinates correspond to score errors at a strictly active interior optimum. There is no sample of size 500 in these calculations.

Write $\xi=(X,Z)$ for a centered bivariate Gaussian vector with unit variances and correlation $\rho$. Observe $Y=h+\xi$, where the shift $h$ is unknown. Any additional randomization is independent. Choose $T\ge 0$ and require
$$
 P_h(X\le z,\ Z\le T)\ge\gamma .
$$
Here $z=2.58754169$ and $\gamma=.95$. The cost is $E_h T$, in first-order units of extra width relative to the raw fit, after division by the local width coefficient. Set $g(t)=\Phi_2(z,t;\rho)$, $\tau=g^{-1}(\gamma)$. The severe lognormal and bounded match enter only through their respective correlations .32973536 and .31218310.

## Two ways to appear to beat the constant

**Known error.** If the shift were known, one could observe the noise itself. The minimum cost at reliability $\gamma$ is attained by
$$
 T_{\rm oracle}=Z\,1\{X\le z,\ 0<Z\le\tau\}.
$$
All successes with $Z\le 0$ are free. When $X\le z$ and $Z>0$, success requires spending at least $Z$. Choosing the least expensive such successes first gives the displayed rule and cost $\int_0^\tau t g'(t)\,dt$. The action matches the success boundary on a set of positive probability. This calculation uses closed inequalities in the limit experiment. Transfer to a finite-sample oracle requires the separate [Stage 5 argument](../../stage5-implementation/theory/guard.md).

**Assume the shift is zero.** An observable rule in the Gaussian model can use
$$
 T_{\rm base}=(Y_2+d)1\{-d<Y_2\le\tau\}, \qquad d=1/8.
$$
Let $b=h_2$. If $b<-d$, every positive $Z$ fails, including on the paid region. If $b\ge-d$, positive $Z$ passes exactly up to $\tau-b$, if positive. Thus the two success probabilities are $g(0)$ and $g((\tau-b)_+)$ respectively. For $l=-d-b$ and $u=\tau-b$, expected cost is
$$
 \varphi(l)-\varphi(u)+(d+b)\{\Phi(u)-\Phi(l)\}.
$$
The buffer separates this example from an artifact of exact equality at zero shift. The multiplier's distribution varies with the shift. An empirical analogue would need the base score direction. These calculations make no assertion of distribution-free attainability.

| Rule | LN cost at zero | Matched cost at zero | LN success at −.25 | LN success at 0 | LN success at +.25 |
|---|---:|---:|---:|---:|---:|
| Constant $\tau$ | 1.68245 | 1.68317 | .95000 | .95000 | .95000 |
| Known error | .29945 | .29961 | .95000 | .95000 | .95000 |
| Assume zero | .36189 | .36202 | .49924 | .95000 | .92065 |

A pointwise calculation can therefore put an inexpensive anchored rule close to an oracle. A small shift changes that conclusion.

## Finite-shift decision problems

Keep 208 rectangular cells of the observation plane and 14 actions throughout. The first coordinate is cut at −2, 0, 1, 2, z, 3 and 4. The second uses the union of half steps from −4 through 4.5 and all action values. The actions are quarter steps from 0 to 3 plus $\tau$. For each shift $h$, cell $i$ and action $a$ compute
$$
 q_{hia}=P_h(Y\in i,\ X\le z,\ Z\le a),\qquad
 w_{hia}=a P_h(Y\in i).
$$
These unconditional contributions use intersections of shifted rectangles with the success region. The primal minimizes the largest mean cost over the listed shifts among cellwise randomizations $\pi_{ia}$ satisfying $\sum_{ia}q_{hia}\pi_{ia}\ge\gamma$ for each shift. An independently constructed dual maximizes
$$
 \gamma\sum_h\lambda_h + \sum_i\min_a\sum_h
 (\alpha_h w_{hia}-\lambda_h q_{hia})
$$
for $\lambda_h\ge0$ and $\alpha$ in the simplex. Weak duality follows by weighting the cost and reliability constraints. The row minima are represented by free variables under linear upper bounds. Both programs are finite and feasible since $\tau$ is included.

| Constrained shifts | LN optimum | Matched optimum | LN minimum success between grid points |
|---|---:|---:|---:|
| Origin | .35661 | .35678 | .49924 |
| 9 integer pairs within ±1 | 1.16938 | 1.17004 | .49924 |
| 25 integer pairs within ±2 | 1.32432 | 1.32506 | .82209 |
| 81 half-step pairs within ±2 | 1.54694 | 1.54761 | .92065 |

The last column evaluates the particular returned optimizer at $h_1=0$, $h_2=-1.75,-1.25,\ldots,1.75$. All four programs met their in-grid targets. The final row still misses the target between grid points. Optimizers can be nonunique, so these diagnostic rates need not apply to every optimizer. Restricting the observation partition and action set raises the optimum, while testing fewer shifts lowers it. The resulting LP values have no general bound direction for the unrestricted minimax problem.

## An exact diffuse-prior error bound

The minimax cost in the Gaussian experiment with **all** shifts is $\tau$. A quantitative check is possible without a finite grid. Write $\Sigma=\operatorname{Cov}(\xi)$ and average the shifts with $h\sim N(0,a^2\Sigma)$, independently of $\xi$. Denote the resulting joint law of $(\xi,Y)$ by $P$ and the product of its marginals by $Q$. Let $r=(1+a^2)^{-1/2}$. For this two-coordinate experiment,
$$
 \delta_a=\|P-Q\|_{\rm TV}
 =\frac{r}{2(1-r)}(1-r^2)^{1/r},
 \qquad \|P-Q\|_{\rm TV}=\sup_B |P(B)-Q(B)|.
$$

To see this, whiten the two variables separately. Their cross-covariance under $P$ is $r I_2$. Apply the orthogonal sum and difference transform to obtain independent two-vectors with variances $(1+r)I_2$ and $(1-r)I_2$ under $P$, both $I_2$ under $Q$. Their half squared norms $U,V$ are independent unit exponentials under $Q$ and independent exponentials of means $1+r,1-r$ under $P$. Consequently
$$
 \log(dP/dQ) = \ell + \tfrac{r}{1+r}U - \tfrac{r}{1-r}V,\qquad
 \ell=-\log(1-r^2).
$$
The event of a negative log ratio has probabilities $(1+r)e^{-\ell(1-r)/r}/2$ under $Q$ and $e^{-\ell/r}/2$ under $P$, by integrating the exponential tails. Subtracting yields the expression above.

The rule receives only $Y$ and independent randomness. Under $Q$ its action has the same marginal distribution as under $P$ and is independent of $\xi$. As $g'(t)=\varphi(t)\Phi((z-\rho t)/\sqrt{1-\rho^2})$ decreases on $t\ge0$ for $\rho\ge0$, Jensen's inequality gives
$$
 \gamma \le P(X\le z,\ Z\le T)
 \le E_Q g(T)+\delta_a \le g(E_P T)+\delta_a .
$$
This applies to every rule reliable at every shift with finite average cost. Infinite cost already satisfies the lower bound. Hence the largest mean cost is at least $g^{-1}(\gamma-\delta_a)$ when $\gamma-\delta_a>g(0)$ and at least zero otherwise. As $a$ increases, $\delta_a\to0$ and the lower bound approaches the cost of the feasible constant. For LN the lower bounds at $a=10,100,1000$ are 1.29946, 1.63220 and 1.67723. These prior scales are in Gaussian coordinates, unrelated to the original sample size. Passage from the statistical experiment to this Gaussian decision model requires the tangent and contiguity arguments in the local theory.

## Verification

From the Stage 6 implementation directory run

    python local/gaussian.py

Use the optional --write switch only to regenerate the CSVs. The script uses the Stage 4 population definitions. No policy training draws or simulated success labels enter the calculation.

The bivariate normal CDF uses 18-node Gauss–Legendre integration of the Gaussian density in the correlation variable from 0 to $\rho$. The derivative identity follows by differentiating the density in correlation and integrating the mixed coordinate derivative. Infinite endpoints in the derivative term are cut off at ±12 with marginal tail error under $4\times10^{-33}$ per changed coordinate. The code compares 50 CDF values against univariate conditional integration and verifies that summing the cell probabilities gives each constant-action success at all shifts. The largest observed primal, dual or consistency discrepancy was below $5\times10^{-9}$ across the eight cellwise solves. Two additional one-cell solves recover $\tau$ by independent randomization. At the origin the grid result also matches rounding up each positive oracle payment to the next grid price. Alternative integrals verify the continuous oracle cost, anchored cost and total variation expression. The numerical checks use double precision. The integral and LP errors are diagnostic tolerances, not interval arithmetic.
