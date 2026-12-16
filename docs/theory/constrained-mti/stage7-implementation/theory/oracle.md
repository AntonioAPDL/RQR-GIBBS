# Which scientific tolerances admit a successful interval?

[Local minimax bound](minimax.md) · [Fractional optimization](../../stage2/empirical.md) · [Count](../../stage2/scan.md) · [Earlier selection result](../../stage5-implementation/theory/README.md)

This section allows a selector to know the population law. The success probability measures whether a suitable interval exists on the fitted path. It bounds the performance of any procedure using that path. The scientific tolerance $e$ is fixed before fitting. Only the internal allowance $b\in[0,e]$ is varied on a given sample.

## 1. A single sample threshold for the entire curve

Take an integrable atomless population $F$ and a distinct ordered sample $x_1<\cdots<x_n$. Fix the integer count $2\le k\le n$. The profile winner $H_x(b)$ is the shortest closed hull of a length-$k$ fractional quantile slice whose weighted average differs from the full sample mean by at most $b$. Ties use the lower start. For each distinct winner $I_j$ as $b$ runs from zero to infinity, write $a_j$ for the first allowance at which it wins. Include the initial hull at $a_0=0$.

For $k<n$, the displacements of consecutive whole blocks strictly increase, with increments $(x_{i+k}-x_i)/k$. Fractional displacements interpolate adjacent values. Before any whole block qualifies the unique feasible hull consists of the two blocks bracketing zero taken together. If a whole block qualifies, every feasible fractional slice that is not a whole block has at least one qualifying adjacent block. Otherwise those adjacent displacements strictly bracket the entire admissible band, leaving no qualifying whole block anywhere. That adjacent block has strictly shorter width. It follows that the initial hull and the whole blocks entering at their absolute displacements suffice. Process equal thresholds together, compare width and then start, and record only changes. A winner's first allowance is attained, even at a simultaneous knot. If $k=n$ the only hull is the range. Ties in widths and entry thresholds are allowed. Ties in the observations require the separate capacity convention in [Stage 2](../../stage2/empirical.md).

Write $p_F(I)=P_F(Y\in I)$ and $D_F(I)=E_F(Y\mid Y\in I)-E_F Y$ for positive mass. A zero-mass hull fails. Put
$$
 B_F(x)=\min_{j:\,p_F(I_j)\ge c}\max\{a_j,|D_F(I_j)|\},
 \qquad \min\varnothing=+\infty.
$$

**Proposition O1.** For every finite $e\ge0$ the maximum joint reliability on this profile with known $F$ is
$$
 C_n(F,e)=P_F^{\,n}\{B_F\le e\}. \tag{O1}
$$

**Proof.** A successful winner at $b\le e$ has $a_j\le b$, content at least $c$ and $|D_F|\le e$. Conversely, if the minimum is at most $e$, request the minimizing hull at $a_j$. Finite tie breaking makes the choice measurable. The set of accessible winners grows with $e$ although success of the last winner alone may fall. For several possible laws, the corresponding success matrix has entry $(i,j)$ equal to one if $p_{F_i}(I_j)\ge c$ and $\max\{a_j,|D_{F_i}(I_j)|\}\le e$, and zero otherwise. A shared rule must choose one column on each sample. $\square$

The threshold scales by the absolute scale factor under an affine transformation when the selected hulls transform correspondingly. Positive transformations preserve all ties. Under reflection, exact width ties between different minimizers may reverse the priority. Under an absolutely continuous law such width ties among distinct whole blocks have probability zero.

For $0<\eta<1$ use the extended quantile $q_\eta=\inf\{e\ge0:C_n(F,e)\ge\eta\}$ with an empty infimum interpreted as infinity. Right continuity includes a finite endpoint. If $P_F^n(B_F<\infty)=\eta$, existence of a finite quantile does not follow from that equality alone. There is a stronger statement here. Let $Q$ be the quantile of $F$, $\mu=E_FY$ and
$$
 d_{\max}=\max\left\{\mu-\frac1c\int_0^c Q(u)\,du,\quad
                      \frac1c\int_{1-c}^1 Q(u)\,du-\mu\right\}.
$$
The conditional mean on any interval of mass at least $c$ lies between the two displayed tail averages. For a fixed mass slide its probability window to either extreme, then reduce the mass to $c$. On the simultaneous scan event $H_x(0)$ already has enough content. Thus, for the qualifying scan count,
$$
 q_\gamma\le d_{\max}\le \frac{E_F|Y-\mu|}{2c}.
$$
The second inequality uses the equal integrals of the positive and negative parts of $Y-\mu$. With finite variance, Cauchy–Schwarz applied to the centered membership indicator also gives $d_{\max}\le \sigma_F\sqrt{(1-c)/c}$ for atomless $F$. These coarse sufficient bounds require population information. Even when $q_\gamma$ is finite, $B_F$ can be infinite, for instance when every observation falls into a fixed interval of positive mass below $c$. A sample of simulated thresholds under known $F$ describes that population alone.

## 2. Local oracle near the mean-preserving interval

Use the iid setting and the local alternatives of the [minimax proof](minimax.md). The base distribution $P$ is atomless with finite variance. Its quantile $Q$ is continuously differentiable with strictly positive derivative in neighborhoods of the two MPI endpoint ranks. No density regularity is imposed elsewhere. A change in density away from both endpoints, such as a tail stretch, is allowed. Let $u_0$ be the unique zero of
$$
 d_c(u)=c^{-1}\int_u^{u+c}Q(t)\,dt-\mu,\qquad
 W_c(u)=Q(u+c)-Q(u).
$$
The two extreme averages strictly bracket $\mu$. Atomlessness gives strict increase of $d_c$ and locally near $u_0$ we have $d_c'(u)=W_c(u)/c>0$. The mean-preserving interval (MPI) $I_0$ starts at $u_0$ and has width $w=W_c(u_0)>0$. Set $s_p^2=c(1-c)$ and
$$
 E_1=(1_{I_0}-c)/s_p,\qquad
 \psi=(Y-\mu)(1_{I_0}/c-1),\qquad v^2=P\psi^2,\qquad E_2=\psi/v .
$$
Here $1_{I_0}$ denotes membership of $Y$. The scores are centered, standardized and orthogonal. Use $\sqrt n(k/n-c)\to s_p z$ and $r_n=\sqrt n e_n/v\to r\in[0,\infty)$. Hold $e_n$ fixed across the local alternatives $dP_{n,h}\propto \exp(h/\sqrt n)dP$ with $h$ bounded, smooth and centered. The case $h=0$ includes the base law.

Let $G_n=\sqrt n(\widehat P_n-P)$ for empirical measure $\widehat P_n$. Under sampling from $P_{n,h}$ define
$$
 X'_n=G_n E_1-P(E_1h),\qquad Z'_n=G_n E_2-P(E_2h).
$$
Their joint limit consists of independent standard normals $X,Z$. Write $A_n(b)=\sqrt n\,\delta_n(b)/v$ for the signed fractional displacement of a winning slice in these units. For the initial fractional hull take its zero-displacement witness. If a whole block wins, use its whole-block displacement. Every member has $|A_n(b)|\le r_n$. Put
$$
 K_{n,+}=\max_{0\le b\le e_n} A_n(b),\qquad
 K_{n,-}=-\min_{0\le b\le e_n} A_n(b).
$$
Both are nonnegative since the zero fit is included. Formula (M1) in the [minimax proof](minimax.md) gives, uniformly over the winners,
$$
 \frac{\sqrt n}{s_p}(p_{n,h}-c)=z-X'_n+o_p(1),\qquad
 \frac{\sqrt n}{v}D_{n,h}=A_n(b)-Z'_n+o_p(1).
$$
The same expansions hold for any feasible fractional slice by the localization result there.

Only the two extremes of the winning displacements matter to first order. For the leading displacement errors, every interval $[A_n(b)-r_n,A_n(b)+r_n]$ contains zero. Their union is $[-r_n-K_{n,-},r_n+K_{n,+}]$. More exactly, if $r>0$, on the event of uniform errors below $\epsilon<r/4$, a necessary condition for success is
$$
 X'_n\le z+\epsilon,\qquad
 -r_n-K_{n,-}-\epsilon\le Z'_n\le r_n+K_{n,+}+\epsilon .
$$
Replacing $\epsilon$ by $-\epsilon$ is sufficient for large $n$, since each shrunken interval still meets the one centered at zero. Thus if the limiting extremes are independent of $X,Z$, these boundary strips have vanishing effect as $\epsilon\downarrow0$. For $r=0$ the necessary condition alone gives limiting probability zero.

**Theorem O2.** Suppose $\lambda=W_c'(u_0)\ne0$. For each fixed $h$ and uniformly on every fixed finite list of $h$,
$$
 C_n(P_{n,h},e_n)\ \longrightarrow\
 O(r)=\Phi(z)\{\Phi(r)+\Phi(2r)-1\}. \tag{O2}
$$

**Proof.** Set $s=-\operatorname{sign}(\lambda)$. With probability tending to one, a comparator slice of exact displacement $s b$ exists simultaneously for all $b\in[0,e_n]$. Two fixed ranks on either side of $u_0$ bracket the entire shrinking target range, and fractional displacements are continuous. All such slices localize by the same argument as for (M1).

Work first under $P$. Near $(c,0)$ the population width of any such interval is a continuously differentiable function $\mathcal W(p,d)$ of its mass and displacement. This follows by inverting the displacement in the starting rank at fixed mass. In particular $\mathcal W_d(c,0)=c\lambda/w$. Subtract the comparator's expansion from the winner's. Their mass difference is uniformly $o_p(n^{-1/2})$ and their population displacement difference is $\delta_n(b)-s b+o_p(n^{-1/2})$. Integrating the width gradient between them gives uniformly
$$
 0\ge W_{\rm win}-W_{\rm comp}
 =\{c|\lambda|/w+o_p(1)\}\{b-s\delta_n(b)\}+o_p(n^{-1/2}).
$$
The quantity $b-s\delta_n(b)$ is nonnegative. Consequently
$$
 \sup_{b\le e_n}|s A_n(b)-\sqrt n b/v|\ \to_p\ 0 .
$$
Contiguity transfers this statement to each fixed local alternative. The oriented set of winning displacements approaches $[0,r]$ in Hausdorff distance. In the same orientation the mean event becomes $-r\le sZ\le2r$, with the independent content event $X\le z$. The preceding strips prove (O2). $\square$

**Inversion.** On the extended half-line $\sqrt n B_{P_{n,h}}/v$ converges weakly to a variable with finite-argument CDF $O$ and mass $1-\Phi(z)$ at infinity. The latter includes possible escape of finite thresholds and need not equal the limit of the probabilities of an infinite threshold. For $0<\gamma<\Phi(z)$, the corresponding scaled $\gamma$ quantile converges to $O^{-1}(\gamma)$ by bracketing with two continuity points on opposite sides. For $\gamma\ge\Phi(z)$ it diverges. For fixed $e>0$ the zero fit alone tends to success $\Phi(z)$ under each fixed tilt, giving a lower limit for capacity. The local formula does not determine the full fixed-$e$ capacity.

The [locally attainable limit](minimax.md) is $M(r)=\Phi(z)\{2\Phi(r)-1\}$. The gain from knowing the law at nonzero slope is $\Phi(z)\{\Phi(2r)-\Phi(r)\}>0$ for finite $r>0$. At zero slope the bounds $M(r)$ and $\Phi(z)\{2\Phi(2r)-1\}$ still follow from $0\le K_{n,\pm}\le r_n$. The [stationary supplement](stationary.md) refines them under extra smoothness.
