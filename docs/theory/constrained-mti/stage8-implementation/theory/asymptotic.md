# Nominal tilts, profiling and the size of a prior effect

This appendix treats minimizers of the negative log density in the original endpoints with **unchanged input tilt**. All limits concern repeated sampling. The [exact correspondence](exact.md) with adjusted tilt needs none of the rates below. Our claims assume global minimization over a continuum and the prescribed width tie rule. Restricting to the paper's grid or applying an extra screen requires a separate argument.

## 1. Uniform perturbations including at sample knots

Let $Y_1,\ldots,Y_n$ be iid from an atomless law $P$, with finite second moment, mean $\mu$ and quantile $Q$. Put

$$
 d_c(u)=c^{-1}\int_u^{u+c}Q(t)\,dt-\mu,\qquad
 W_c(u)=Q(u+c)-Q(u),\qquad 0<c<1.
$$

For each pair $(c,d)$ in a fixed compact set require an interior solution $u$ of $d_c(u)=d$. It is unique by strict increase. Require both endpoint ranks to remain in open neighborhoods where $Q$ is continuously differentiable with positive derivative, with a common margin to the neighborhood boundaries. The population endpoints $I(c,d)=(L,U)$ are $Q(u),Q(u+c)$ and width is bounded below by a positive constant. Write $f$ for the local density. Use integer counts $k$ with $k/n$ uniformly approaching $c$.

Use penalty $h_n(S)-t_n LU$ in units of loss, $S=L+U$, $h_n$ convex and continuously differentiable. Let $\ell_n=k+j_n$, $m_n=\ell_n-t_n$ with $1<m_n<n$, $0<\ell_n<n$. The principal choices are $j_n=0$ and $j_n=t_n$. Suppose $|j_n|+|t_n|+\sup |h_n'|\le T_n=o(n)$, with the supremum needed only on a fixed neighborhood of the target endpoint sums. Bounds in probability are enough for probability statements by working on high-probability events. Denote a mode at input $d$ by $I_n^P(d)$, and any unpenalized mode at $(k,d)$ by $I_n^E(d)$. Each mode gives one ordered endpoint pair. By the [fractional representation](../../stage2/empirical.md) and the mode equations, a penalized fit has sorted slice mass $m_n$ and retained sum

$$
 M_n=\ell_n(\bar Y+d)-h'_n(S).
$$

**Theorem 1.** Uniformly over the stated targets, all such fits exist and localize to the corresponding $I(c,d)$ with probability tending to one. For the two fits on identical data the two slice starts differ by $O_p(1+T_n)$ in observation units and

$$
 \sup\|I_n^P(d)-I_n^E(d)\|_\infty
    =O_p((1+T_n+\log n)/n). \tag{1}
$$

This also bounds the difference of minimum widths up to a factor of two when profiling over the same nonempty, possibly random set of inputs in this domain.

**Proof.** Use zero-based start $a$ on the capacity axis and write $X$ for the sorted step function on unit cells. For mass $m$ the slice sum $M_m(a)=\int_a^{a+m} X$ is continuous and strictly increasing for distinct observations and $m>1$. At a fixed start the allowable root sums form an interval. At an integer left boundary the lower root can range across the preceding gap and at an integer right boundary the upper root can range across the following gap. Off knots both are fixed. These intervals fill the jumps of a nondecreasing graph, including rays at sample extremes. Hence $M_m(a)+h'_n(S)$ sweeps a connected interval and is strictly increasing between distinct starts.

Take small fixed probability offsets $\pm\epsilon$ on either side of each $u$. At both starts $n(u\pm\epsilon)$, all possible endpoints are uniformly close to their corresponding population quantiles. This follows from uniform convergence of the uniform order statistics and local continuity, also for adjacent ranks. The empirical quantile integrals converge uniformly by $L^1$ quantile consistency, which follows by truncation and the law of large numbers. Thus the graph divided by $n$ brackets $\ell_n(\bar Y+d)/n$ with probability tending to one. The gaps in the limit are uniformly positive by compactness and strict increase. Convexity and the connected graph give existence and confinement of every mode, excluding divergent knot extensions. Let $\epsilon$ decrease to zero to obtain localization.

On these localized ranges, changing $k$ to $m_n$ at the empirical start changes the slice sum by at most $C T_n$. The prescribed sums differ by at most $C T_n$ there as well. Between knots $M_{m_n}'(a)=X(a+m_n)-X(a)$ is uniformly bounded below by a positive constant by the same quantile localization. Integrating proves the start bound. The true endpoints of the mode lie within adjacent gaps, so a rank span of $O_p(1+T_n)$ suffices at each end. Uniform order statistic spacings have the law of iid unit exponentials divided by their total, including the two edge gaps. For a block of $b$ consecutive exponentials the probability its sum exceeds $4(b+\log n)$ is at most $2^b e^{-2(b+\log n)}$ by the moment generating function at $1/2$. Union over starts at one deterministic upper length, the law of large numbers for the total and the bounded local quantile derivative give (1). Taking infima proves the width statement. $\square$

## 2. The critical scale for unchanged inputs

Assume $\sqrt n(k/n-c)\to\kappa$, $j_n/\sqrt n\to j$, $t_n/\sqrt n\to t$ and $h'_n/\sqrt n\to H$ locally uniformly, with deterministic continuous $H$. The latter limits may be zero. Define $G_n=\sqrt n(P_n-P)$ with $P_n$ the empirical law and

$$
 \Delta=j-t,\qquad
 B(d)=\frac{t(\mu+d)-H(L+U)}{c},\qquad
 \psi_p=1_I-c,\qquad
 \psi_D=(Y-\mu-d)1_I/c-(Y-\mu).
$$

For intervals write $p=P(I)$, $D=E_P[Y\mid Y\in I]-\mu$ where the conditional quantity denotes the mean. Then

$$
\begin{aligned}
 \sqrt n(p(I_n^P)-c)&=\kappa+\Delta-G_n\psi_p+o_p(1),\\
 \sqrt n(D(I_n^P)-d)&=B(d)-G_n\psi_D+o_p(1).
\end{aligned}\tag{2}
$$

The expansions hold locally uniformly, including at random nearby inputs, with scores at the target, or uniformly on a regular compact if the coefficient limits are uniform there. Indeed closed membership adds at most two to the mass and $O_p(1)$ to the retained sum. The fractional displacement is exactly $d+[t_n(\bar Y+d)-h'_n(S)]/m_n$. The empirical mass and truncated first moment errors are stochastically equicontinuous in these neighborhoods. One proof uses the usual Donsker theorem for VC classes of indicators of intervals multiplied by the fixed weights $1,Y$ with square-integrable envelope. Equivalently, on bounded endpoint neighborhoods partition into bins of small probability $\eta$, symmetrize signed sums over each bin and apply the fourth-moment maximal inequality to sorted partial sums. The fourth moment per bin after normalization is $O(\eta^2+\eta/n)$, so a union over $O(1/\eta)$ bins suffices. The global means are common to the expansion. The ratio identity gives (2).

The map from endpoints to mass and first moment has nonsingular derivative
$$
 J=\begin{pmatrix}-f(L)&f(U)\\-Lf(L)&Uf(U)\end{pmatrix}.
$$
By (2) and the differentiable inverse,
$$
 \sqrt n(I_n^P-I_n^E)
 =J^{-1}\binom{\Delta}{j(\mu+d)-H(L+U)}+o_p(1). \tag{3}
$$

In particular all $o(\sqrt n)$ penalties as in (1) have zero first-order effect. For equal Gaussian root precisions $H(S)=t(S-a)$, a compensated mass $j=t$ leaves only the displacement drift $B=t(\mu+d-L-U+a)/c$. At a single target a matched center can cancel it. An uncompensated $t>0$ forces mass drift $-t$ and loses the $k$ floor eventually. With $0<t_n<1$ and $j_n=0$, the closed count is at least $k$ and at most $k+1$. With $j_n=t_n$ it is between $k$ and $k+2$. The simultaneous finite-sample scan content guarantee applies whenever the count floor holds for every return, including fallbacks. No joint finite-sample claim follows.

All local statements below allow the [Stage 6](../../stage6-implementation/theory/guard.md) and [Stage 7](../../stage7-implementation/theory/minimax.md) local laws $dP_{n,g}\propto\exp(g/\sqrt n)dP$ for any fixed bounded centered smooth $g$, with unchanged inputs. Contiguity transfers probability remainders, since likelihood ratios have bounded second moments. In (2) replace $G_n\psi$ by $G_n\psi-P(\psi g)$ when evaluating success under the perturbed law. This follows by expanding the density ratio inside mass and conditional mean, including the change in the overall mean. The two recentered errors have their original centered Gaussian limits by the triangular array central limit theorem. All statements hold simultaneously on each fixed finite list of these laws.

## 3. Profiling at a fixed positive scientific tolerance

Assume the [Stage 6 strict-activity hypotheses](../../stage6-implementation/theory/guard.md), including a unique population optimum $I_*$, both endpoints interior, fixed $e>0$, active displacement $d_*=-s e$ with $s=\pm1$ and $sW'_c(u_*)>0$. A fit minimizes width over nominal $|d|\le b$ and all modes. The following argument needs regularity only near $I_*$, even if some other nominal tilts lie beyond the range of population window means. For this section assume the prior derivative bound on **every fixed compact**.

Take any budgets tending uniformly to $e$. The signed edge $d=-sb$ is attainable by Theorem 1 and its width tends to $w_*=|I_*|$. Every winner is at most this wide and has closed fraction tending to $c$, hence bounded endpoints in probability by tightness and the empirical CDF bound. On a bounded set of endpoints the correction to the displacement is $o_p(1)$. The empirical process bounds then force any limiting endpoints to be population feasible with width at most $w_*$. Uniqueness proves uniform localization and the nominal witnesses tend to $d_*$. This excludes remote competitors without imposing feasibility of the entire nominal band.

Write $\mathcal W(p,d)$ for the local population width at mass and displacement $(p,d)$. Its derivative satisfies $\mathcal W_d=cW'_c(u_*)/w_*$. Subtract (2) for the edge from (2) for the winner, whose input is $d_w$. The common stochastic errors and prior drifts cancel at order $n^{-1/2}$. Integrating the width gradient gives
$$
 0\ge W_{\rm win}-W_{\rm edge}
   =\{s\mathcal W_d+o_p(1)\}(b+s d_w)+o_p(n^{-1/2}).
$$
Since $b+s d_w\ge0$, the nominal slack is uniformly $o_p(n^{-1/2})$. Thus (3) also gives the difference of the **selected endpoints** at matched budgets, evaluated at $d_*$. At a stationary width this argument is unavailable.

Let $s_p^2=c(1-c)$, $z=\kappa/s_p$, $z'=z+\Delta/s_p$, $v^2=P\psi_D^2$ at $I_*$ and $\rho=ce/(s_p v)$. Set $b=(e-\widehat v u/\sqrt n)_+$ with a common consistent pilot and bounded $u\ge0$. In the notation of Stage 6 the two normalized success slacks now have expansions
$$
 z'-X_n+o_p(1),\qquad u+sB(d_*)/v-Z_n+o_p(1),
$$
with $X_n,Z_n$ the recentered standardized errors of $\psi_p,s\psi_D$. The opposite mean requirement is slack. For $u\to_p u_0$ the limiting success is $\Phi_2(z',u_0+sB(d_*)/v;\rho)$. For data-dependent multipliers without a constant limit a boundary atom cannot be ignored. The scaled excess width relative to empirical raw at budget $e$ is
$$
 \sqrt n (W^P_n(u)-W^E_n(0))
 =\mathcal W_p\,\Delta+\mathcal W_d B(d_*)+A u+o_p(1),
 \qquad A=s v \mathcal W_d>0. \tag{4}
$$

For compensated mass, matching the Stage 6 reliability with an attainable deterministic limiting multiplier requires $u_0=\tau-sB(d_*)/v$, with $\Phi_2(z,\tau;\rho)=\gamma$. At this choice the prior contribution to (4) cancels exactly. When the required multiplier is negative, $u=0$ already exceeds the target in the limit and costs more than $A\tau$ in (4). These are statements about convergent multipliers. For a fixed prior the drift vanishes and the Stage 6 simultaneous band proof carries over, using uniform localization and the outer fit. For slack (use the fixed $d_*$ as a comparator) or stationary contact with a unique interior optimum the same lower-bound argument uses (2) and $|d_w|\le b$ directly without estimating nominal slack. At slack the limit is $\Phi(z)$. No claim for a support boundary is needed.

For $o(\sqrt n)$ penalties the [Stage 6 local minimax proof](../../stage6-implementation/theory/minimax.md) extends to selection on the nominal path with excess cost measured against its **own** raw fit. Width is nondecreasing in the inward multiplier, so bounded expected normalized cost still implies tight multipliers by (4) on fixed compacts. The limiting cost and success inequalities of that proof then coincide, with the same dense tangent set, finite-set order of limits and lower bound $\tau$. This argument requires a common fitting path for all multipliers and global minima. It makes no assertion for sample-dependent switching among different prior paths. Expected cost attainment requires the next step.

### Expected cost and unbounded root extensions

Assume strict activity, deterministic Gaussian penalties of the form $a_n(S-2a)^2/2+b_n'(U-L)^2/2$ with $a_n,b_n'>0$ of order at most $\sqrt n$, bounded location $a$ and $j_n=0$ or $t_n=2b_n'$. For a fixed compact multiplier range, the left side of (4), also with an absolute value and supremum, is uniformly integrable under $P|Y|^{5/2}<\infty$ and the Stage 6 common pilot. This permits the expectation limit for convergent multipliers and the change between raw baselines for weak priors.

To check extreme samples put $R=\max(|a|,\max_i|Y_i|)$. At nominal tilt zero any mode has $|S|\le2R$. Indeed $S>2R$ would place the vertex above the sample, so the allocation fills the top $m_n$ rows and $M_n\ge m_n\bar Y$. Then $h_n'(S)\le t_n\bar Y$ whereas $h_n'(S)=(a_n+b_n')S-2a_n a>t_n R$. Reflect for the lower side. At least one endpoint lies in the sample range since $0<m_n<n$. The width at zero and therefore every winning width is bounded by $4R$. A sample-range bound by itself would miss possible extensions.

For explicit control let $V_n=\sum_{f=1,Y}\sup_I |(P_n-P)(f1_I)|+|\bar Y-\mu|$, $\eta_n=M\widehat v/\sqrt n$ for maximum multiplier $M$. By [Stage 6 Lemma C](../../stage6-implementation/theory/guard.md), $EV_n^2=O(n^{-1})$, $E\widehat v^2=O(1)$, and $\Pr(V_n+\eta_n>\epsilon)=o(n^{1-m})$ for fixed positive $\epsilon$ and $m=5/2$ or $2$ under the corresponding moment assumption.

On the complementary event for small $\epsilon$, the signed edge fits are in a fixed bounded neighborhood of $I_*$. Indeed in the bracketing argument of Theorem 1 use two fixed nearby ranks. Their quantiles are controlled by $V_n$ and their closed retained sums by $V_n$ plus local endpoint changes, with fractional error $O(1/n)$. Their deterministic displacement margins therefore persist. The true mass and displacement of any such fit differ from $(c,d_*)$ by at most $C(n^{-1/2}+V_n+\eta_n)$ by the mode equations, closed-count bound and empirical ratios. The inverse map yields the same width bound. Winning widths inherit this upper bound. All winners have bounded endpoints by tightness and the CDF bound. The compactness and uniqueness argument in Section 3 forces all winners into the local inverse neighborhood for sufficiently small $\epsilon$ and large $n$ (otherwise take $\epsilon\downarrow0$ along a contradicting sequence). Their true mass differs from $c$ by at most $C(n^{-1/2}+V_n)$, and $|D|\le e+C(n^{-1/2}+V_n)$. The inward width derivative is strictly positive there, giving $W_{\rm win}\ge w_*-C'(n^{-1/2}+V_n)$. These bounds also cover empirical raw. The resulting bound on absolute scaled differences has bounded second moment on the good event.

On the exceptional event with $R\le n$ the expectation contribution is at most $C n^{3/2}o(n^{-3/2})$ for $m=5/2$. With $R>n$ use $C n^{3/2}P(|Y|1_{\{|Y|>n\}})=o(1)$, also under bounded local density ratios. Under only a second moment the same conclusion for scaled differences follows if both rules return empirical raw on $R>K\sqrt n$ for a fixed $K>0$. This event has probability $o(1)$, and the remaining exceptional contribution is $O(n)o(n^{-1})$. That switch changes the algorithm. A weak convergence argument alone cannot dispense with tail control.

## 4. The accessible decisions near the mean-preserving interval

Let $I_0=I(c,0)$, $u_0$ its lower rank, $w$ its width, $\lambda=W'_c(u_0)$. Define $v^2=P\psi_D^2>0$ there, $\beta=B(0)/v$, $r_n=\sqrt n e_n/v\to r\in[0,\infty)$. At the MPI the recentered score errors $X_n,Z_n$ of $\psi_p/s_p,\psi_D/v$ tend to independent standard normals. For each nominal $|d|\le e_n$ put $u=\sqrt n d/v$. Equations (2) give uniformly
$$
 \sqrt n(p-c)/s_p=z'-X_n+o_p(1),\qquad
 \sqrt n D/v=u+\beta-Z_n+o_p(1). \tag{5}
$$
Use all budgets $0\le b\le e_n$ and the narrowest mode at each. Define $\mathcal S_n$ as the closure of their winning $u$ values, using one measurable nominal witness for each choice. Include $u=0$ at zero budget. For the quadratic case finite piecewise paths and one-sided limits suffice for measurability and approximation. We assume deterministic $m_n$ in this section. For more general penalties assume measurable choices and measurable closed sets throughout. The shifted set $\beta+\mathcal S_n$ is the first-order range of displacements before sampling noise.

**Theorem 2.** In Hausdorff distance $\mathcal S_n$ converges in distribution jointly with the recentered scores and each fixed finite vector of global tangent scores. Its limit $\mathcal S$ is independent of that vector.

* If $r=0$, $\mathcal S=\{0\}$.
* If $\lambda\ne0$, $\mathcal S$ is the segment from zero to $-r\,\mathrm{sign}(\lambda)$.
* If $\lambda=0$, additionally require $Q$ twice continuously differentiable near both ranks. For standard two-sided Brownian motion $B_0$ with independent branches,
$$
 \mathcal S=\{u\in[-r,r]\mid B_0(u)=\max_{|v'|\le|u|}B_0(v')\}.
$$

**Proof.** At nonzero slope subtract the expansion of the signed-edge comparator as in Section 3, with $s=\mathrm{sign}(\lambda)$ and edge $-s b$. This works simultaneously for every $b\le e_n$. All nominal witnesses are within $o_p(n^{-1/2})$ of their signed edge, giving the claimed segment.

At zero slope take $r>0$. It is important to center **within the penalized profile**. The bound (1) need not be smaller than $n^{-3/4}$ when $T_n$ is of order $\sqrt n$. Use integer blocks of length $k'=\lfloor m_n\rfloor$ and $j_0=\lfloor n u_0\rfloor$ as a comparison, with zero-based start index. Write $t_j=(j-j_0)/\sqrt n$. By [Stage 2 equations (2)–(3)](../../stage2/local.md) and the [Stage 7 joint Brownian argument](../../stage7-implementation/theory/stationary.md), on every compact time interval,
$$
 \sqrt n\,d_j=(w/c)t_j+\xi_n+o_p(1),\qquad
 -n^{3/4}(W_j-W_{j_0})\Rightarrow \sqrt{2}\,Q'(u_0) B_0(t).
$$
Here $d_j,W_j$ are the whole block displacement and width, the second convergence uses linear interpolation and $\xi_n$ is the global score expression of Stage 2 with $\kappa$ replaced by $\kappa+\Delta$. In particular the limiting Brownian motion is independent of the global Gaussian scores and $\xi$. The hypotheses used by those expansions are local quantile smoothness, second moments and $\sqrt n(k'/n-c)\to\kappa+\Delta$. Quantile irregularities away from the two ranks are immaterial because $d_j$ uses interval sums.

Rounding the start and mass of any local mode to these blocks changes the displacement by $O_p(1/n)$ and width by $O_p(\log n/n)$ uniformly, by bounded local observations and the spacing argument. Its fractional displacement is $d+v\beta/\sqrt n+o_p(n^{-1/2})$. Consequently the interpolated time for nominal $u$ is
$$
 t(u)= (c/w)\{v(u+\beta)-\xi_n\}+o_p(1)
$$
uniformly on the nominal domain. For tightness first bracket all nominal inputs at $t_j$ near $\pm M$ by the first expansion and the monotone graph, then let $M$ grow. The signed width process at every nominal input differs from the interpolant at its time by $o_p(1)$ in $n^{3/4}$ units. Subtract the process value at $u=0$ and divide by the positive $\sqrt{2}Q'(u_0)\sqrt{cv/w}$. Conditional on the global limit the random translation and deterministic rescaling preserve the two-sided Brownian law by stationary independent increments. Thus after this centering the objective converges uniformly in distribution to $B_0$ on the scaled input domain, replacing $u$ by $u r_n/r$ on a fixed $[-r,r]$. One may use the continuous interpolants plus uniform error to make this convergence rigorous even for discontinuous mode choices.

For the record sets work in a joint representation with almost sure uniform convergence of the approximating continuous processes and vanishing errors along subsequences. Any accumulating winning coordinate must maximize on the smaller domain up to its own absolute value, so lies in $\mathcal S$. For the converse take rational $0<x<y$ with $y\le r$, allowing also $y=r$. Use the positive branch $B_+$, and let $M_\pm$ denote the running maxima of the branches. If $\mathcal S$ meets $(x,y]$, then
$$
 D_{x,y}=\max_{x\le t\le y}[B_+(t)-\max\{M_+(x),M_-(t)\}]\ge0.
$$
The probability of equality is zero. Condition on $M_+(x)$, the subsequent increments of $B_+$ and the entire other branch. The expression is $B_+(x)$ plus a known variable, and the conditional law of $B_+(x)$ is atomless by the [reflection calculation](../../stage7-implementation/theory/stationary.md). A positive gap forces a winner in $(x,y]$ at some radius at most $y$ for every sufficiently large sample in the representation. Use both branches, countably many intervals, compactness and inclusion of zero. This proves convergence of the entire random closed set and also works if budgets are restricted to deterministic grids whose normalized mesh vanishes and which include zero, by continuity of the limiting gaps. Likelihood weighting by global scores transfers the claim to each fixed finite family of local alternatives. $\square$

For $T_n=o(\sqrt n)$ the same Brownian realization can be used for empirical and penalized fits. Indeed $k'-k=o(\sqrt n)$, so the two endpoint time shifts in the uniform empirical increments differ by $o(1)$, with the same centering used separately for each width process. Tightness of these increments on compacts in Stage 2 equation (3) gives the joint assertion. The argmax at a fixed positive limiting radius is almost surely unique. Thus the scaled nominal witnesses agree up to $o_p(1)$ there, even though uniform closeness of the entire winner function need not follow. At zero limiting radius the conclusion is immediate.

## 5. Known-law and shared choices with a drifting prior

Define $g_r(a)=\Phi(a+r)-\Phi(a-r)$, an even function decreasing in $|a|$ for $r>0$, and $D_\beta=\min_{u\in\mathcal S}|\beta+u|$. Retain the deterministic prior sequences of Theorem 2 and the [Stage 7 local experiment](../../stage7-implementation/theory/minimax.md). A selector may choose any budget on this **one** nominal path. The possible actions are determined by the data. The same algorithm applies under each alternative.

**Theorem 3.** For the probability of at least one jointly successful winner when the law is known, the limit under each fixed local alternative is
$$
 \Phi(z')E\left[
   \Phi(\beta+\max\mathcal S+r)-\Phi(\beta+\min\mathcal S-r)
 \right]. \tag{6}
$$
For the supremum over shared selectors of the minimum joint reliability over each finite tangent set, both the upper and lower limits as $n\to\infty$, followed by exhaustion of the dense tangent set, equal
$$
 \boxed{\quad \Phi(z')\,E\, g_r(D_\beta) .\quad} \tag{7}
$$
This is a local result at a given base law. As in Stage 7, constants of the base law may be used when bounding the best possible shared rule. They are not supplied with the identity of the local perturbation.

**Proof of (6).** In (5), the limiting success intervals for $Z$ have centers $\beta+u$, $u\in\mathcal S$, and radius $r$. Their union is the interval between the outer limits since $0\in\mathcal S$ and $|u|\le r$. For $r>0$ the same overlap holds after a sufficiently small common shrinkage because each interval still intersects the interval centered at $\beta$. Use upper and lower boundary strips as in [Stage 7 Theorem O2](../../stage7-implementation/theory/oracle.md). The scores are independent of $\mathcal S$ and have a density. The case $r=0$ follows by the upper strip alone.

**Lower bound in (7).** Use a deterministic grid of budget fractions with mesh tending to zero, including zero. The shared rule can use fixed base-law $\beta,v$ or consistent estimates common across the fixed local alternatives. These estimates perturb all scaled centers by $o_p(1)$ uniformly since $\sqrt n e_n$ stays bounded. For fixed $\epsilon>0$, select the winner giving the largest center among all those whose absolute value is at most $D_{\beta,n}+\epsilon$, where $D_{\beta,n}$ is the minimum absolute center over the grid. For a fixed compact center set this largest value is monotone in $\epsilon$, hence continuous except at countably many positive values. Hausdorff convergence squeezes this choice between the choices at $\epsilon\pm o(1)$ up to $o(1)$ errors. By Fubini choose arbitrarily small fixed $\epsilon$ at which continuity holds almost surely. The limiting choice then depends on the independent set only. Equations (5) give joint success at least $\Phi(z')E\,g_r(D_\beta+\epsilon)$ under each fixed alternative. Let $\epsilon$ decrease to zero after taking the lower limit for each finite tangent set.

**Upper bound in (7).** Consider any sequence of selectors, including randomized choices. At the base law take a subsequential joint limit of the scores, $\mathcal S_n$, the chosen center $A_n=\beta+u_n$, and the empirical scores $G_n g$ for the countable dense set of tangents. Tightness follows from the bounded actions, Theorem 2 and countable product tightness. Then $A\in\beta+\mathcal S$ almost surely. Write $G$ for the isonormal Gaussian limit, $X=G(\psi_p/s_p)$, $Z=G(\psi_D/v)$ and $L_g=\exp(Gg-Pg^2/2)$. The upper limit of success under tangent $g$ is bounded by
$$
 E L_g\, 1\{X\le z'+P(g\psi_p)/s_p,\quad
                |Z-P(g\psi_D)/v-A|\le r\}. \tag{8}
$$
This follows by likelihood weighting, bounded second moments of the likelihood ratios and the closed-set upper bound with (5). The inequalities remain weak to accommodate selectors concentrating on boundaries. To bound the nested optimal value, use a diagonal sequence of nearly optimal rules on increasing finite sets along subsequences approaching the upper limits. Every fixed tangent eventually belongs to the sets, so each bound (8) is at least the candidate limiting worst-case success.

Approximate $g=t\psi_D/v$ in $L^2(P)$ by those tangents for any fixed real $t$. The Gaussian likelihoods converge in $L^1$ since $E L_g L_h=\exp(Pgh)$. The indicator has upper limit bounded by its closed-set value at the limiting shifts. Thus the candidate is at most, for every $t$,
$$
 E\left[e^{tZ-t^2/2} 1\{X\le z',\ |Z-t-A|\le r\}\right].
$$
This is an approximation within the Gaussian experiment and needs no exponential moment of $Y$. Average over $t\in[-M,M]$. Conditional on $Z=y$, multiplying by its density converts the weight to $\phi(y-t)$. For $|y|\le M$ and any realized $A$,
$$
 \int_{-M}^M \phi(y-t)1\{|y-t-A|\le r\}\,dt
 \ \le\ g_r(A)\ \le\ g_r(D_\beta).
$$
The right side depends only on $\mathcal S$, independent of $X,Z$. Integration in $y$ and division by $2M$ therefore yields at most the right side of (7). The remaining contribution at $|y|>M$, after dropping both indicator restrictions, is at most $2\int_0^\infty\Phi(-t)\,dt/(2M)\to0$. This proves the upper bound. $\square$

### Consequences for the article

* For all fixed priors in the theorem, $\beta=\Delta=0$. Since $0\in\mathcal S$, (7) recovers $\Phi(z)\{2\Phi(r)-1\}$. Equation (6) recovers both Stage 7 known-law formulas. This agreement is asymptotic and does not assert identical finite-sample winner paths.
* For a compensated Gaussian penalty of order $\sqrt n$, $z'=z$ but generally $\beta\ne0$. At nonzero slope, put $\sigma=-\mathrm{sign}(\lambda)$. Equality with the shared benchmark for $r>0$ holds exactly when $0\le-\sigma\beta\le r$. In that case a suitable nominal budget can cancel the bias. Otherwise the loss is strict. At a stationary MPI the loss is strict for any $\beta\ne0$ and $r>0$, since a fixed nonzero time in the domain is almost surely not a running record of its own Brownian branch by time reversal and reflection. The random record set is compact.
* At nonzero slope the best attainable **known-law** probability in (6) for fixed $z'$ and $r>0$ occurs at $\beta=-\sigma r/2$. It centers the success union of length $3r$ around zero, giving $\Phi(z')\{2\Phi(3r/2)-1\}$. This is larger than the unshifted oracle probability but leaves (7) unchanged. This optimization treats $\beta$ as an available design constant. Choosing it from the evaluation law would require information outside the shared decision problem.
* The shifted-set formulas require the stated prior sequences and limit experiment. The more general [Stage 7 count-cap bound](../../stage7-implementation/theory/minimax.md) still applies to arbitrary selectors when its uniform count cap holds. There is no finite-sample extrapolation of (6) or (7), and no automatic extension of a finite $k+1$ calculation to $k+2$.

### A numerical implication of the limit

Take the [Stage 6 scan limit](../../stage6-implementation/theory/guard.md) $z=2.587541689$, compensated mass, $\lambda>0$ and $r=1.5$. For any shift $\beta$, (6) is $\Phi(z)[\Phi(\beta+r)-\Phi(\beta-2r)]$ and (7) uses the center closest to zero in $[\beta-r,\beta]$.

| $\beta$ | Accessible limiting centers | Known-law limit | Shared local limit |
|---:|---|---:|---:|
| $0$ | $[-1.5,0]$ | .92734 | .86220 |
| $+.75$ | $[-.75,.75]$ | .97084 | .86220 |
| $-.75$ | $[-2.25,-.75]$ | .76955 | .75747 |

These are evaluations of the limiting normal probabilities. The centered segment crosses .95 only for the known-law criterion. Inverting the centered oracle gives the local .95 root $2\Phi^{-1}((1+.95/\Phi(z))/2)/3=1.33404$, compared with $2.00106$ for the shared criterion. Neither value is a finite-sample cutoff. Designing a center using estimated endpoint sums, estimated slope and the desired evaluation allowance would be a data-dependent adjustment of the allowed tilts, distinct from external prior information.
