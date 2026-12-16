# Equality in the local cost bound

This supplement to [the local minimax proof](minimax.md) treats a stronger hypothesis than attaining a lower limit of worst costs. It requires control along every fixed local alternative, with **upper** limits on cost. No premise about stability in distribution of the chosen multiplier is needed.

## 1. Gaussian result

Let $Y_G=\theta+\xi$, where $\xi\sim N_2(0,I)$, $\theta\in\mathbb R^2$. For $0<\rho<1$ put $v_\rho=(\rho,\sqrt{1-\rho^2})$, $H(t,\xi)=1\{\xi_1\le z,\ v_\rho^\top \xi\le t\}$, $t\ge0$. As before $g(t)=E H(t,\xi)$, $\tau>0$ satisfies $g(\tau)=\gamma$, and $\lambda=1/g'(\tau)$. A randomized rule draws $T\ge0$ from a fixed kernel $K(dt\mid Y_G)$. Define the penalized loss

$$
\ell(t,\xi)=t+\lambda\{\gamma-H(t,\xi)\}.
$$

**Proposition.** If $E_\theta\ell(T,\xi)\le\tau$ at every shift, then $K(\{\tau\}\mid y)=1$ for Lebesgue-almost every $y$. Thus constant $\tau$ is the unique minimax kernel up to null sets. In particular this applies to any kernel with $E_\theta T\le\tau$ and $E_\theta H(T,\xi)\ge\gamma$ for every $\theta$.

The argument uses the logarithmic cutoff from two-dimensional location admissibility. Compare [Brown and Fox (1974)](https://faculty.wharton.upenn.edu/wp-content/uploads/2012/04/Admissibility-of-procedures-in-2-d-location-parameter-problems.pdf) and [Brown and Han, eq. (33)](https://faculty.wharton.upenn.edu/wp-content/uploads/2011/09/2011b-Optimal-Estimation-of-Multidimensional-Normal-Means-with-an-Unknown-Variance.pdf#page=19). We give a direct argument for this loss, which pays for width and includes a discontinuous joint event.

**Proof.** The constant action has risk $\tau$. Write $D(t,u)=\ell(t,u)-\ell(\tau,u)$. For $t>M=\tau+\lambda+1$ one has $D(t,u)>1$ for every $u$. Replacing that action by $\tau$ cannot increase risk. First treat the resulting kernel with $0\le t\le M$.

For a fixed action let $d=|t-\tau|$. On this compact set there exists $c_1>0$ with
$$
E D(t,\xi)=t-\tau-\lambda\{g(t)-g(\tau)\}\ge c_1 d^2 .
$$
This follows from strict concavity and $g''(\tau)<0$, by extending the ratio continuously at $\tau$. There is also a weighted first-moment bound
$$
E[(1+\|\xi\|)^6 |D(t,\xi)|]\le c_2 d. \tag{U1}
$$
Indeed the change in the two event indicators is supported on the slab between $v_\rho^\top\xi=t$ and $v_\rho^\top\xi=\tau$. Rotate the Gaussian into the $v_\rho$ direction and its independent orthogonal coordinate. On the translating slab the first coordinate is bounded by $M$. Integration of the sixth-degree weight against the other normal leaves a bounded function times the first normal density. Its integral over a segment of length $d$ is at most a constant times $d$. The linear cost term has the same bound. This step handles the discontinuity without differentiating the rule.

For $R>2$ define finite unnormalized prior weights by
$$
w_R(y)=\left(1-\frac{\log(1+\|y\|)}{\log R}\right)_+,\qquad
\pi_R(y)=w_R(y)^2.
$$
With $r=\|y\|$ put
$$
B_R(y)=\frac{1}{(1+r)\log R}
\begin{cases}1,& r\le2R,\\(1+r)^{-1},&r>2R.\end{cases}
$$
Then
$$
|w_R(y-u)-w_R(y)|\le 2B_R(y)(1+\|u\|)^3,\qquad
\int_{\mathbb R^2} B_R(y)^2\,dy=O((\log R)^{-1}). \tag{U2}
$$
For the first bound, the logarithms differ by at most $\|u\|/(1+\min(r,\|y-u\|))$, which is at most $\|u\|(1+\|u\|)/(1+r)$. The positive part is a contraction. If $r>2R$ and the difference is nonzero then $\|u\|>r/2$, allowing one more factor $2(1+\|u\|)/(1+r)$. For the second bound integrate in polar coordinates. The interior radial integral before division by $\log^2 R$ is $O(\log R)$ and the exterior one is $O(R^{-2})$.

Integrate the risk difference against $\pi_R(\theta)\,d\theta$ and change variables from $(\theta,\xi)$ to $(y=\theta+\xi,\xi)$. The bounded-loss difference and finite prior justify Fubini. For every fixed $(y,t)$ the resulting inner integral satisfies
$$
\begin{aligned}
E[\pi_R(y-\xi)D(t,\xi)] &\ge
c_1 w_R(y)^2 d^2-C\{w_R(y)B_R(y)+B_R(y)^2\}d\\
&\ge (c_1/2) w_R(y)^2 d^2-C' B_R(y)^2 .
\end{aligned}
$$
The first inequality follows by expanding the difference of squares around $w_R(y)$, applying (U1) and (U2). The second uses Young's inequality and bounded $d$. Here the expectation is over a standard normal integration variable, with $y,t$ held fixed. Integrating with $K(dt\mid y)\,dy$, the left side is nonpositive by the assumed risk bound. Consequently
$$
\int_{\mathbb R^2} w_R(y)^2 \int (t-\tau)^2 K(dt\mid y)\,dy
 \le C''/\log R .
$$
Let $R$ increase to infinity and apply Fatou. This proves the claim for the bounded kernel. For the original kernel any positive probability of $t>M$ at a shift would have strictly decreased its risk by replacement, leaving risk below that of the now almost surely constant bounded kernel. Thus the original also chooses $\tau$ almost everywhere. $\square$

## 2. What follows for the MTI profile

Use the assumptions and notation of [the local minimax theorem](minimax.md). If a sequence satisfies
$$
\limsup_n\{K_n(h)+\lambda(\gamma-R_n(h))\}\le\tau
\quad\text{for every }h\in\mathcal D, \tag{U3}
$$
then under every such fixed tilt,
$$
 T_n\to_p\tau,\qquad R_n(h)\to\gamma,\qquad K_n(h)\to\tau.
$$

**Proof.** Bounded costs at zero follow from (U3) since $R_n(0)\le1$. For any subsequence, make the same joint extraction as in Section 2 of the main proof. Inequality (1) there and (U3) give (5) with $B=\tau$ for every tangent. The same approximation extends the inequalities to every shift of the two-score span. The proposition forces the limiting multiplier to be constant $\tau$. Because every subsequence has a further subsequence with this property, $T_n\to_p\tau$ under the base and hence by contiguity at each fixed tilt. The limiting success boundaries now have zero probability. The two-sided event argument gives $R_n(h)\to\gamma$. Equation (U3) then gives the upper bound $\tau$ on limiting costs and the nonnegative-cost inequality gives the lower bound. $\square$

In particular (U3) follows from $\limsup_n K_n(h)\le\tau$ and $\liminf_n R_n(h)\ge\gamma$ along every fixed tangent. It also follows if the iterated **upper** worst penalized cost over the nested finite subsets is at most $\tau$. The iterated lower limit alone can hold for a procedure alternating between an optimal choice and a more expensive one. Uniqueness here concerns the leading effective multiplier. The available actions can differ on smaller scales and at finite sample sizes.
