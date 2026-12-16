# The oracle at a stationary MPI

[Oracle formula at nonzero slope](oracle.md) · [Local minimax proof](minimax.md) · [Local width process](../../stage2/local.md)

A symmetric smooth distribution can have $W_c'(u_0)=0$. At this point there is no preferred sign on the first-order width scale. The law-informed selector sees the **whole** nested path of winning intervals. The location of the shortest interval at the largest allowance alone does not describe that path.

## 1. A two-sided Brownian formula

Retain the setup of [Theorem O2](oracle.md) except for the slope. Assume $\lambda=0$ and $Q$ twice continuously differentiable near both endpoint ranks with $Q'(u_0)=Q'(u_0+c)=g>0$. No positive curvature condition is required. Let $B_+,B_-$ be independent standard Brownian motions on $[0,1]$, and $M_\pm(t)=\max_{0\le u\le t} B_\pm(u)$. Define
$$
 K_+=\max\{t\in[0,1]:B_+(t)=\max(M_+(t),M_-(t))\},
$$
and define $K_-$ by interchanging the branches. These compact sets include zero. Write $K$ for a variable with the common marginal distribution. The two extremes need not be independent.

**Theorem O3.** Under each fixed bounded smooth local tilt, including the base law,
$$
 C_n(P_{n,h},e_n)\ \longrightarrow\
 O_{\rm stat}(r)=\Phi(z)E\!\left[2\Phi\{r(1+K)\}-1\right]. \tag{O3}
$$
Here $r=\lim\sqrt n e_n/v$ is finite. The expectation uses a Brownian path on a fixed time interval. For $r>0$ the limit lies strictly between $M(r)$ and $\Phi(z)\{2\Phi(2r)-1\}$. The threshold convergence and inversion in Theorem O2 apply with this new CDF.

## 2. Local coordinates and the objective

For $r=0$ the necessary bound in the [oracle proof](oracle.md) suffices. Take $r>0$ and work first under the base law. Let $j_0=\lfloor n u_0\rfloor$, $t_j=(j-j_0)/\sqrt n$. Write $d_j,w_j$ for the empirical displacement and width of a whole $k$-block starting at row $j$. Use [Stage 2, equations (2) and (3)](../../stage2/local.md). On compact time intervals the first line below holds uniformly. The second line gives weak convergence in the continuous function space after linear interpolation at the times $t_j$.
$$
\begin{aligned}
 \sqrt n\,d_j&=(w/c)t_j+\xi_n+o_p(1),\\
 -n^{3/4}(w_j-w_{j_0})&\ \Rightarrow\ \sqrt{2}\,g\,B(t).
\end{aligned}
$$
Here $B$ is a standard two-sided Brownian motion, the sign chosen so larger values mean smaller widths. If $a,b$ are the MPI endpoints, one may take
$$
 \xi_n=\frac{b-\mu}{c}\{s_p z-s_p G_n E_1\}
       -\frac{w}{c}G_n1_{\{Y\le a\}}+vG_n E_2.
$$
Indeed the lower uniform endpoint differs from $u_0$ on this scale by $t_j-G_n1_{\{Y\le a\}}+o_p(1)$, and the population mass fluctuation is $s_p z-s_p G_n E_1+o_p(1)$. The first line follows by differentiating the population displacement and adding the displacement score. The deterministic width drift on a compact interval is $O(n^{-1})$ by the zero slope and the smoothness assumption.

For clarity, the Brownian convergence holds jointly with the global scores, including any fixed $G_nh$, with an independent Brownian limit. At the two endpoint probabilities take local increments of the centered uniform empirical CDF over lengths $t/\sqrt n$, scaling by $n^{3/4}$. Disjoint increments have vanishing cross-covariances and their variances tend to the local lengths. Covariances with the global scores are $O(n^{-1/4})$ since all these scores are bounded near the endpoints. The triangular array central limit theorem applies by bounded local summands of order $n^{-1/4}$ and square integrability of the global scores. On each compact half-window, conditioning on its count gives a uniform empirical bridge with tight scaling plus a linear count fluctuation, yielding tightness. The order statistic identity shifts the local time origins by tight global scores at each end. Conditional on the limiting global vector, stationary increments remove those shifts upon subtracting the value at $j_0$. The two independent local increments enter with coefficients of magnitude $g$ and opposite signs. Taylor and rank rounding errors on these compacts are $O_p(n^{-1})$ before rescaling. This also explains why tilting by a bounded $h$ changes only the global limiting vector, by likelihood weighting and contiguity.

Use $u_j=d_j/e_n$ as the abscissa of each whole block. These knots increase strictly. They cover $[-1,1]$ up to a vanishing mesh with probability tending to one, since the first expansion limits their inverse times to
$$
 t(u)=\frac{c}{w}(rvu-\xi),
$$
where $\xi$ is the limit of $\xi_n$. More explicitly, choose a large deterministic time compact so that the grid brackets $[-1,1]$ with probability arbitrarily near one. The first expansion and monotonicity on this compact give uniform convergence of the inverse interpolations in a joint weak representation. Let the compact grow. Interpolate the negative width process at the $u_j$, subtract its interpolated value at $u=0$ and divide by $\sqrt{2}\,g\sqrt{crv/w}$. The resulting objective converges uniformly in distribution on $[-1,1]$ to two-sided Brownian motion with branches $B_+,B_-$, independent of $X,Z$ in the oracle proof. This follows conditionally on the global vector by shifting the Brownian origin once more and scaling time. Interpolation serves only to compare objective values. The actual choice maximizes over feasible grid points whenever one exists. Before the first feasible point the initial fractional hull has witness zero. Local changes of sampling law leave the limiting Brownian objective independent of the recentered scores, since the likelihood weighting uses only the global vector.

## 3. Passing to the entire nested path

The following argument avoids assuming that all the Brownian maximizers are simultaneously unique. Work in a joint representation with almost sure compact convergence of the interpolated objective and vanishing mesh, which can be taken along further subsequences. Let $L_{n,+}=K_{n,+}/r_n$ be the largest nonnegative winning $u_j$, including zero from the initial fit. Define $L_{n,-}$ analogously. For the upper bound any positive accumulation point $t$ of $L_{n,+}$ must maximize the limiting objective over $[-t,t]$. Along that subsequence any point strictly inside the interval can be approximated by feasible grid points, since the budget in normalized units is at least the winning coordinate. Continuity extends the comparison to the endpoints. Thus $\limsup L_{n,+}\le K_+$.

For the lower bound, fix rational $0<x<1$ and let
$$
 D_x=\max_{x\le t\le1}
 \left[B_+(t)-\max\{M_+(x),M_-(t)\}\right].
$$
If $K_+>x$ then $D_x\ge0$. In fact $P(D_x=0)=0$. Condition on $M_+(x)$, all subsequent increments of $B_+$ and the entire opposite branch. The maximum displayed is $B_+(x)$ plus a known quantity. The conditional law of $B_+(x)$ is atomless, since the joint law of $(M_+(x),B_+(x))$ has a density by the [reflection principle](https://math.berkeley.edu/~ltomczak/notes/Mich2022/AdvProb_Notes.pdf#page=47). Explicitly, for $m>0$ and $y<m$,
$$
 P\{M_+(x)\ge m,\ B_+(x)\le y\}=1-\Phi((2m-y)/\sqrt x).
$$
Differentiation gives the interior density. There is no boundary mass by reflection, also applied to the reversed increments. The independent increments after $x$ and the other branch do not alter this conditional law.

Simultaneously for all such rational $x<K_+$ there is therefore a time $t>x$ with a strictly positive gap in $D_x$. At radius $t$, corresponding to allowance $e_n t$, a grid point approaching $t$ from below beats every feasible point in $[-t,x]$ for all sufficiently large $n$. The winner has coordinate greater than $x$, regardless of ties elsewhere. Hence $\liminf L_{n,+}\ge K_+$. Apply the same reasoning to the opposite branch. This proves joint convergence of both extremes with the global scores, with $(K_{n,+},K_{n,-})$ tending in distribution to $(rK_+,rK_-)$. The strips in the oracle proof give conditional success probability
$$
 \Phi(z)\{\Phi(r+rK_+)+\Phi(r+rK_-)-1\},
$$
which gives (O3) after expectation. $\square$

## 4. Why the nonzero-slope formula cannot be extrapolated

One has $0<K<1$ almost surely. To see positivity, the event $M_+(2^{-j})>M_-(2^{-j})$ has probability $1/2$ at each $j$. The event of infinitely many such occurrences has probability at least $1/2$ and is a tail event for the independent pairs of increment paths on successive dyadic intervals $(2^{-j-1},2^{-j}]$. By the zero-one law it has probability one. Each occurrence forces some positive winning time. Also $K_+$ is bounded by the time $T$ of the maximum of $B_+$ alone on $[0,1]$. This maximum is unique almost surely, as a tie across any rational cut has probability zero conditional on the path up to the cut, by the continuous law of the future maximum increment. Neither endpoint wins with positive probability, by reflection and time reversal. Time reversal and sign symmetry give $E T=1/2$. With positive probability $M_-(T)>B_+(T)$ by independence and $T>0$, forcing $K_+<T$ on that event. Thus $E K<1/2$.

In particular $O_{\rm stat}$ is continuous, strictly increasing and has the strict bounds stated above. Its comparison to the nonzero-slope formula even changes sign. With $\phi$ the standard normal density,
$$
 \frac{O_{\rm stat}(r)-M(r)}{O(r)-M(r)}
 =2\frac{\int_0^1 \phi(r(1+t))P(K>t)\,dt}
          {\int_0^1 \phi(r(1+t))\,dt}.
$$
This ratio increases strictly from $2E K<1$ to $2$ as $r$ increases from zero to infinity. The normalized weights concentrate at zero and the ratio of weights for a larger versus a smaller $r$ decreases strictly in $t$. Its covariance with the nonconstant decreasing tail of $K$ under the smaller-$r$ weights is strictly positive. Consequently the two oracle curves cross once on $(0,\infty)$. This comparison concerns the limiting profiles. No finite-sample ordering or numerical location of the crossing is assumed.
