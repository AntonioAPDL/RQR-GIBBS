# How much does the direct allowance change?

Let $H_n(b)$ be the narrowest empirical hull over fractional windows of weight $k$ with absolute mean displacement at most $b$, ties to the left. Write $W_n(b)=|H_n(b)|$. Throughout, $s(I)$ is the sum of endpoints. The centered input equation for a root pair at empirical displacement $\delta$ is
$$
 (k+t)d=k\delta+h\{s(I)-2\bar X\},\qquad
 h=A+B,\qquad t=2B.
$$
Here $A,B>0$ are fixed and $2\le k<n$, $k+t<n$. In the study $A=.5$, $B=.125$. We assume distinct observations. For each $\sigma\in\{-1,1\}$ let $\delta_\sigma$ be the displacement at input $d=\sigma b$, and $s_\sigma^*$ the corresponding sum. Both are unique by monotonicity of the completed graph, even when more than one interval attains the mode. The graph, including partial restrictions at knots, is derived in the [deterministic proof](exact.md). Thus
$$
 R=\max_\sigma\sigma\delta_\sigma,\qquad
 k(R-b)=\max_\sigma\{tb-\sigma h(s_\sigma^*-2\bar X)\}.                 \tag{1}
$$
The rule is $T(b)=H_n(\min(e,R))$ for $0\le b\le e$. The two-sided maximum works even when the displacements at the two band edges have the same sign.

## 1. Two approximations and a uniform transfer bound

Let $s_n(d)$ denote the sum of the tight empirical hull at signed displacement $d$ when feasible. Define
$$
\begin{aligned}
 R_1 &= b+\{tb+h|s(H_n(b))-2\bar X|\}/k,\\
 R_2 &= \left[b+k^{-1}\max_{\sigma}\{tb-\sigma h(s_n(\sigma b)-2\bar X)\}\right]_+ .
\end{aligned}
$$
In $R_2$ maximize over empirically feasible signed inputs only. If neither is feasible, take $R_2=R$. Write $T_j(b)=H_n(\min(e,R_j))$. The second approximation is a theoretical comparator that uses two signed empirical fits. It avoids solving the penalized edge equations on feasible inputs.

**Proposition 1.** On every sample, $R$ lies between $b$ and $R_2$. Both $R$ and $R_2$ are at most $R_1$. In particular $T_1$ can only have smaller or equal width than $T$. There is no corresponding order for joint success.

*Proof.* Suppose both signed inputs are empirically feasible. Compare the signed shift $u_\sigma=k(\sigma\delta_\sigma-b)$ from (1) with $a_\sigma=tb-\sigma h(s_n(\sigma b)-2\bar X)$. If $u_\sigma>0$, then $\sigma(s_\sigma^*-s_n(\sigma b))\ge0$ by ordering of root sums, so $u_\sigma\le a_\sigma$. If $u_\sigma<0$, the reverse comparison gives $a_\sigma\le u_\sigma$. Hence $u_\sigma$ lies between zero and $a_\sigma$, and $a_\sigma\ge0$ implies $u_\sigma\ge0$. Taking maxima and using $R\ge0$ proves the first assertion. The tight sum of the empirical winner is between the two signed tight sums, proving $R_2\le R_1$. More generally if $R>b$ take a maximizing $\sigma$. Its displacement is strictly beyond the witness of $H_n(b)$ in that direction. Therefore $\sigma(s_\sigma^*-s(H_n(b)))\ge0$ and $R\le R_1$. If a signed input is infeasible its $u_\sigma$ is negative. Omitting it from the approximation therefore preserves the bracketing. The $R_2\le R_1$ comparison needs only the relevant one-sided order of tight sums. With neither input feasible, $R_2=R$ by convention. $\square$

Put $D_n=X_{(n)}-X_{(1)}$ and $B_n=(te+2hD_n)/k$. Each of $T,T_1,T_2$ can be written $H_n(\widetilde b)$ with
$$
  0\le\widetilde b\le e,\qquad |\widetilde b-b|\le B_n
       \quad\text{simultaneously for }0\le b\le e.                   \tag{2}
$$
Indeed the upper bound follows from Proposition 1. For the lower bound let $\Delta_n$ be the largest absolute feasible empirical displacement. Every displacement of absolute value at most $b-B_n$ in the empirical range has a tight sum giving $|d|\le b$. Consequently $R\ge\min(\Delta_n,b-B_n)$ when $b\ge B_n$. If $R<b-B_n$ then $R=\Delta_n$ and the same empirical decision is obtained at $b$. For $R_2$ with a feasible signed input the bound follows directly, and $R_1\ge b$. Thus (2) is about the *decision*. The numerical difference $R-b$ can be large at saturation.

For iid atomless $P$ with $E_P X^2<\infty$, $k/n\to c\in(0,1)$ and bounded $e$, $\sqrt n B_n\to_p0$ by $nP(|X|>\epsilon\sqrt n)\to0$. In fact $E(n B_n^2)\to0$ by splitting the maximum squared at $\epsilon n$ and bounding the rest by the sum of the squared tails. This transfer bound requires no smooth endpoint densities, sign estimate, or interior feasible edges.

## 2. Regular edges and the sign of the increment

Retain iid sampling from atomless $P$ with finite variance and $k/n\to c\in(0,1)$. Let $Q$ be the population quantile, $\mu=E_P X$, and put
$$
 d_c(u)=c^{-1}\int_u^{u+c}Q(v)\,dv-\mu,\qquad
 s(d)=Q(u)+Q(u+c)\quad\text{for }d_c(u)=d.
$$
Assume the signed targets $\pm b$ lie in a compact interior set of displacements with continuous positive densities in neighborhoods of their endpoint coordinates, uniformly separated from the support edges. Define
$$
 a_\sigma(b)=tb-\sigma h\{s(\sigma b)-2\mu\},\qquad
 a(b)=\max_\sigma a_\sigma(b).
$$

**Theorem 2.** Uniformly on these compact budget sets,
$$
\begin{aligned}
 k(R-b)&=a(b)+O_p(n^{-1/2}+|k/n-c|),\\
 |R_2-R|&=O_p(\log n/n^2).
\end{aligned}                                                        \tag{3}
$$
The first formula concerns the allowance before clipping. After clipping replace the right side by $\min\{a(b), k(e-b)\}$ with the same error. If a single signed edge is interior and the other signed target exceeds its feasible population range by a fixed positive margin, only the interior coefficient enters the maximum.

*Proof.* For the unpenalized windows, uniform consistency of the integrated sample quantile follows from truncation and the law of large numbers, and the displacements are strictly increasing in start rank. Bracketing every target by two ranks separated from its solution by a small fixed amount gives simultaneous localization. The same brackets work for the centered graph since its sum correction divided by $k$ vanishes at those ranks. In the localized region each displacement increment per unit of start rank is bounded below by a positive constant divided by $k$. Bounded endpoints and the signed input equation put the two starts at each regular edge within $O_p(1)$ observations. At a knot the sum can move by at most the adjacent spacings. The maximum spacing on a regular compact is $O_p(\log n/n)$ by a grid of bins with probability at least a large multiple of $\log n/n$ and the empty-bin bound. This proves the second line by comparison of the sums and nonexpansiveness of positive part.

For the stated rate in the first line, the population masses and displacements of the two tight signed empirical fits differ from $c,\sigma b$ by $O_p(n^{-1/2}+|k/n-c|)$ uniformly. Use the interval process for weights $1,X$ ([Stage 6, Lemma C](../../stage6-implementation/theory/guard.md)), closed versus fractional differences $O_p(1/n)$ in this region and $k/n\to c$. The inverse map from mass and displacement to endpoints has bounded derivative locally since width and endpoint densities are bounded below. This controls $s_n(\sigma b)-s(\sigma b)$ at the same rate. Apply (1) and the spacing bound. A signed target outside the feasible range by a fixed margin cannot win the maximum against a regular edge approaching $b$ in absolute value, by integrated quantile consistency. $\square$

In the [transfer laws](../transfer/geometry.py) at $c=.90$, the feasible population displacements in generating SDs run from $-.18323$ to $.03022$ on Matched and $-.22168$ to $.05397$ on LN. At $.10$ SD only the negative edge is regular and attainable. The positive target exceeds the upper limit by a fixed margin. The pre-clipping coefficients in SDs are $.91182$ and $.90700$ respectively. At $b=e$ both positive increments are clipped to zero. At a fitted inward distance of order $n^{-1/2}$ with positive limiting coefficient the cap is asymptotically inactive.

A comparable argument shows
$$
 \sup |W_n(\min(e,R_j))-W_n(b)|=O_p(\log n/n)
$$
for $j=1,2$ and $R$ itself, uniformly when the regularity above holds. For $R_1$, the empirical zero-displacement comparison has bounded width in probability if the MPI ranks are regular, or more generally if their quantiles are locally bounded. This follows by bracketing zero with strictly interior ranks. All winning hulls then have bounded endpoints in probability since they contain at least $k$ observations. Thus all three budgets change by $O_p(1/n)$. A newly admitted winner may be replaced by a tight hull at the nearer old edge, changing only $O_p(1)$ ranks and hence at most $O_p(\log n/n)$ in width. Compare the two minima by monotonicity. This does not control the distance between winners when distinct intervals compete.

**Why the absolute-value approximation can fail.** At a fixed budget $b$ with unique population winner $I_*$ and consistency of the empirical minimizer,
$$
 k(R_1-b)\to_p tb+h|s(I_*)-2\mu|.
$$
This equals $a(b)$ when the winner has displacement $-b$ and sum at least $2\mu$, or by reflection for displacement $b$ and sum at most $2\mu$. Those sign conditions can fail. In a symmetric unimodal law, the conditional mean of a positive-displacement window lies at or to the left of its midpoint. Indeed its midpoint must be positive relative to $\mu$ by symmetry and monotone displacement, and symmetric pairs about that midpoint have no less density on the left. Hence $s(b)-2\mu\ge2b$, and by reflection $a(b)\le(t-2h)b=-2Ab<0$ for $b>0$. The one-sum approximation always moves outward before clipping.

Even strict activity and positive skew do not ensure agreement. On $[0,1]$ take density proportional to $\exp(-\lambda x)$ for $\lambda>0$. The quantile is strictly convex, so the shortest window has displacement $-b$ when both edges are feasible. At $c=.90$, $b=.02$ and the study's constants, the coefficients before clipping are

| Rate $\lambda$ | $a_-(b)$ | $a_+(b)$ | $a(b)$ | Limit for $k(R_1-b)$ |
|---:|---:|---:|---:|---:|
| .1 | −.01160 | −.02847 | −.01160 | .02160 |
| .5 | .02104 | −.06274 | .02104 | .02104 |

The first sign reversal also follows by continuity as $\lambda\downarrow0$, where both signed coefficients tend to $-2Ab$. At $b=0$ the two signed fits coincide, $R_1=R_2$ and the common limiting coefficient is $h|s(0)-2\mu|$.

## 3. From close budgets to identical decisions

An allowance change smaller than $1/n$ need not preserve a selected hull at an empirical knot. Deterministic input budgets allow a sharper result.

**Proposition 3.** Assume the hypotheses of Theorem 2, $c>1/2$, and deterministic $b_n\to b\ge0$ with both limiting signed edges interior. Suppose a closed interval $J$ strictly inside both limiting windows carries a density bounded below by a positive constant. This overlap is automatic for positive density on an interval support. Then, for any common cap $e_n\ge b_n$,
$$
 P\{T_2(b_n)\ne T(b_n)\}=O(\log n/n).
$$
The result also holds with just one regular edge when the other exceeds the feasible range by a fixed margin and $J$ lies inside the regular window. No uniqueness of the optimal population width is needed. The proof is for deterministic input budgets. It cannot be applied to an allowance selected on the same sample without checking the selection dependence.

*Proof.* Write $S_j$ for the sum of the $k$ consecutive order statistics beginning at $j+1$, and $m_j=S_j-k\bar X$. By the [empirical path identity](../../stage7-implementation/theory/oracle.md), different winners require a threshold $|m_j|/k$ between the two capped budgets. The common cap can only shorten their interval. For a common cap both budgets lie on the same side of each threshold unless the threshold is between the uncapped budgets, allowing equality.

Except on an event of probability $O(1/n)$, work in two fixed small neighborhoods of the limiting signed start ranks with the following properties.

1. Both order-statistic endpoints for all nearby bridges lie in fixed bounded neighborhoods with density bounded below, one to each side of $J$. All blocks in either neighborhood contain the observations from $J$. Their increments $m_{j+1}-m_j$ are bounded below by $w_0>0$ and above by a fixed constant.
2. The signed empirical crossings, centered crossings and all blocks with $||m_j|-kb_n|\le C$ lie in these neighborhoods for any fixed sufficiently large $C$. The sample mean is bounded, and the endpoint spacings used in (3) are at most $C'\log n/n$.

The first property follows from fixed count brackets and Chebyshev's inequality. For the second, the signed means at bracketing ranks have fixed limiting margins, also after $O(1)$ perturbations to the unnormalized target or sum. Indeed $S_j/n$ converges in expectation by quantile integral consistency and a uniform second moment bound, and $\operatorname{Var}(S_j/n)\le\operatorname{Var}(X)/n$ by independent replacement. Replacing one observation by another changes the sum of any fixed rank block by at most the absolute change in that observation, since every order statistic moves in the same direction. The sample mean has the same variance order. Use Chebyshev's inequality again and the empty-bin bound with sufficiently large $C'$. In the one-edge case use only the corresponding neighborhood, imposing the fixed strict separation for the opposite empirical extreme by the same variance bound at its extreme block. These events give deterministic bounds $|kR-kb_n|+|kR_2-kb_n|\le C$ and $k|R-R_2|\le C''\log n/n$ as in (3).

Use the [Stage 8 uniform-component argument](../../stage8-implementation/rates/agreement.md). Represent each observation as drawn from a fixed positive mixture weight on a uniform component on $J$ and a residual component. Condition on component indicators and all residual draws. Except with probability $O(1/n)$, a positive fraction of the $n$ draws are uniform. Write $V$ for their sum and $Y=(1-k/n)V$. The conditional density of $Y$ is unimodal with maximum $O(n^{-1/2})$ by the convolution bound in the cited argument. The endpoint rank brackets can be imposed using only this conditioning, since the order statistics at those ranks are outside $J$. Hence $m_j=C_j-Y$ in both neighborhoods with $C_j$ known, and $\bar X$ is affine in $Y$ with derivative $1/(n-k)$.

Partition the $Y$-axis into unit bins. Within each bin, at points satisfying the good-event conditions, only a bounded number of $j$ can have $||m_j|-kb_n|\le C$, by the spacing $w_0$ of the $C_j$. The same applies to candidate crossings of $\pm kb_n$ after increasing $C$ by the uniform upper increment bound. On each crossing cell the two signed tight sums are constant, apart from cell boundaries of zero measure. Thus the possible values of $kR_2$ in this bin lie on a bounded number of affine functions, including zero, with slopes bounded by $2h/(n-k)$. The possible nearby thresholds $|m_j|$ have slopes $\pm1$. For large $n$ their differences have absolute slope at least $1/2$. The part of the bin where a threshold is within $C''\log n/n$ of a candidate function has length $O(\log n/n)$, even if only a subset of that bin is good. Summing against the conditional density gives the same order since the sum of its bin suprema is bounded by one plus its total variation, at most one plus twice the maximum. Adding the excluded probabilities proves the result. $\square$

## 4. Fixed tolerance, local protection and width cost

Use the [Stage 6 guard](../../stage6-implementation/theory/guard.md) assumptions. In particular $P$ is atomless with continuous positive density on the interior of an interval support, $E_PX^2<\infty$, $1/2\le c<1$, $1/2<\gamma<1$, $e>0$ fixed, and the population optimum $I_*$ unique and finite. Let $p(I)=P(I)$, $D(I)=E_P[X\mid I]-\mu$, $d_*=D(I_*)$, $s_p^2=c(1-c)$, and $\sqrt n(k/n-c)\to s_p z$ with $\Phi(z)>\gamma$. Use
$$
 \psi_p=1_{I_*}-c,\qquad
 \psi_D=(X-\mu-d_*)1_{I_*}/c-(X-\mu),\qquad v^2=P\psi_D^2.
$$
Set $\rho=c|d_*|/(s_p v)$, and solve $\Phi_2(z,\tau;\rho)=\gamma$. Use the common Stage 6 estimates $\widehat v,\widehat\tau$ from the closed empirical raw fit $H_n(e)$. For a multiplier $u\ge0$ set $b_n(u)=(e-\widehat v u/\sqrt n)_+$. In what follows a transformed rule means any of $T,T_1,T_2$ with a common baseline budget. All three are on the original path. This distinction is important when comparing with the centered penalized decision, which may leave the path.

**Theorem 4.** With the admissible scan count the original simultaneous content guarantee holds for every transformed choice. The transformed Stage 6 band has asymptotic simultaneous joint success at least $\gamma$, with the same limiting equalities as Stage 6. At strict interior activity all three transformations preserve the Stage 6 first-order cost and endpoint expansions uniformly on bounded multiplier sets. Under the same strict interior activity, for bounded multipliers the change in expected width from the baseline is $o(n^{-1/2})$ if $P|X|^{5/2}<\infty$.

*Proof.* The finite-sample content event only requires that every return contain at least $k$ observations. For the guard put $t_0=\Phi^{-1}(\gamma/\Phi(z))$. Take all $b$ between $b_n(t_0 n^{1/4})$ and $b_n((\widehat\tau-\epsilon_n)_+)$, with arbitrary $\epsilon_n=o_p(1)$ nonnegative. The effective budgets in (2) still tend to $e$ uniformly in probability. Also $\sqrt n(e-\widetilde b)\ge\widehat v\widehat\tau-o_p(1)$ uniformly. Hence the same common-score inequalities in Stage 6 Theorem A give a simultaneous lower limit of $\gamma$ at activity and the limit $\Phi(z)$ at slack. No positive derivative is required for the lower bound. At strict interior activity both endpoints are interior and the width derivative with respect to displacement is strictly positive in the inward direction.

On any fixed multiplier compact, the effective multipliers $\sqrt n(e-\widetilde b)/\widehat v$ differ from the originals by $o_p(1)$ uniformly, since $\widehat v\to_p v>0$ and clipping at zero disappears there. They lie in a deterministic slightly larger compact with high probability. Stage 6 Lemma B now gives the same expansions, including equality at $\gamma$ for the outer guard. Under strict activity write $s=-\operatorname{sign}(d_*)$, $A_* =s v\,\partial_d\mathcal W(c,d_*)>0$, with $\mathcal W$ the local population width at mass and displacement $(p,d)$. For any transformed interval $I_n(u)$ and $u\to_p u_0$ bounded,
$$
\begin{aligned}
 P\{p(I_n(u))\ge c,\ |D(I_n(u))|\le e\}
    &\to \Phi_2(z,u_0;\rho),\\
 \sqrt n\{|I_n(u)|-W_n(e)\}&=A_*u+o_p(1).
\end{aligned}
$$
The paired differences in true mass and displacement between transformed and baseline intervals are $o_p(n^{-1/2})$ uniformly, so the endpoint differences have the same order by the local inverse. The uniform probability remainders transfer to each finite list of bounded local alternatives $dP_{n,g}/dP\propto\exp(g/\sqrt n)$ by contiguity, with mass and displacement recentered as in Stage 6. This argument does not extend the sharp cost to arbitrary trained mappings that fail the multiplier condition.

For the expectation statement, let $M$ bound the multipliers. Every effective budget is in $[(e-\eta_n)_+,e]$, where $\eta_n=M\widehat v/\sqrt n+B_n$. This small extension of Stage 6 Lemma C needs care because $\sqrt n B_n/\widehat v$ need not have a fixed bound. Write
$$
 V_n=\sum_{f=1,X}\sup_I |(P_n-P)(f1_I)|+|\bar X-\mu|.
$$
Under $P|X|^m<\infty$ for $m=2$ or $5/2$, Lemma C gives $E[nV_n^2+\widehat v^2]=O(1)$ and $P(V_n+M\widehat v/\sqrt n>\epsilon)=o(n^{1-m})$ for fixed $\epsilon>0$. These estimates persist with $\eta_n$, since $n E B_n^2=O(1)$ and $P(B_n>\epsilon)\le nP(|X|>C n)=o(n^{1-m})$ for some $C>0$ and large $n$. These bounds also hold under the bounded local tilts.

On $V_n+\eta_n\le\epsilon$ for sufficiently small $\epsilon$, the scaled width excess over raw is between zero and $C'(1+\sqrt n V_n+\sqrt n\eta_n)$. Indeed use the population comparator of mass $k/n+2V_n$ and displacement $-s(e-\eta_n-C''V_n)$ from Lemma C. It contains at least $k$ observations and its closed empirical displacement fits $e-\eta_n$ by the ratio bound for large $C''$. Sliding a fractional window inside this comparator matches the closed empirical mean. The upper width bound follows by differentiability, while the raw lower bound follows from localization, bounded closed-to-fractional error and the positive inward derivative as in Lemma C. The displayed upper bound has bounded second moment. Off this event, for $m=5/2$ the contribution from $\max |X_i|\le n$ is at most $2n^{3/2}o(n^{-3/2})$. The rest is at most $C'n^{3/2}P(|X|1_{\{|X|>n\}})=o(1)$. This proves uniform integrability, and thus the expected width claim. With just $m=2$ the same conclusion holds if both rules revert to raw whenever $D_n>K e\sqrt n$ for fixed $K>0$. The exceptional contribution on the remaining samples is $O(n)o(n^{-1})$. This range switch changes the finite-sample procedure and is not used to repair study failures. $\square$

### Sharpness of the moment qualification

The new correction need not cure the heavy-tail failure of the baseline fitted rule. Fix $c=.90$, $\gamma=.95$, $e=.25$ in response units, with $h=.625,\ t=.25$. For $P(X>x)=x^{-\alpha}$ on $x\ge1$, $2.4\le\alpha\le2.5$, the empirical fitted-correlation allowance followed by any of $T,T_1,T_2$ has divergent expected root-$n$ excess width over raw for $\alpha<2.5$, and strictly larger liminf than $A_*\tau$ at equality.

The quantile is strictly convex, hence width increases in start rank. Writing $\mu=\alpha/(\alpha-1)$, the extreme mass-$c$ displacements are
$$
 d_{\min}=\mu\{1-(1-c)^{1-1/\alpha}\}/c-\mu<-.27,
 \qquad .071<d_{\max}=\mu(c^{-1/\alpha}-1)<.077.
$$
Both bounds follow by substituting the ends of the shape range since both absolute shifts decrease in $\alpha$. Thus the optimum is interior and strictly active at $-e$.

Let exactly one observation be $na$ with $.279\le a\le .287$ and all others below $.279n$. Its probability is
$$
 n^{1-\alpha}(.279^{-\alpha}-.287^{-\alpha})
    [1-(.279n)^{-\alpha}]^{n-1}.
$$
Conditionally the remaining sample has total variation distance $o(1)$ from the ordinary product law, by the union bound on exceedances. The ordinary maximum is $o_p(n)$, the full mean is $\mu+a+o_p(1)$ and the highest ordinary $k$-block has displacement $d_{\max}-a+o_p(1)$ relative to this mean. These statements follow by quantile integral consistency, uniformly in $a$. A fixed interior ordinary block with limiting displacement $.05$ relative to $\mu$ qualifies for raw allowance $e$, so $H_n(e)$ has bounded width in probability and excludes the outlier with high conditional probability. The outlier's pilot score is $-(na-\bar X)$. Consequently $\widehat v/\sqrt n\ge a-o_p(1)$ and the fitted-correlation allowance clips to zero since $\widehat\tau\ge\Phi^{-1}(.95)$.

The empirical zero fit includes the outlier. Thus $s(H_n(0))=na+o_p(n)$ and
$$
 R(0),R_2(0)\ \le\ R_1(0)=ha/c+o_p(1)
              \le .625(.287)/.90+o_p(1)<.200+o_p(1).
$$
Every ordinary window has absolute displacement at least $.279-.077+o_p(1)=.202+o_p(1)$. All three transformed rules must therefore include the outlier with high conditional probability, incurring at least $.13 n$ excess width. The tail contribution to the expected scaled excess is at least a positive constant times $n^{5/2-\alpha}$. At $\alpha=5/2$ the nonnegative excess on the complementary event still converges after scaling in probability to $A_*\tau$. Its expectation has at least that liminf. This proves the claim. For any moment order below $5/2$ one can take $\alpha$ strictly between that order and $5/2$ within this example.

## 5. Scientific tolerance approaching zero

Adopt [Stage 7's local experiment](../../stage7-implementation/theory/minimax.md) with MPI displacement zero, $v^2=P\psi_D^2$ at the MPI and $r_n=\sqrt n e_n/v\to r<\infty$. The admissible count formulation and alternative laws are the same as there. At the MPI the limiting standardized content and mean scores are independent standard normals. The following results concern the original empirical path and each transformed path, without changing the nominal selector's pilot inputs.

**Shared selectors.** The sharp limiting worst-case joint probability over the Stage 7 nested finite collections of local alternatives remains
$$
 M(r)=\Phi(z)\{2\Phi(r)-1\}.
$$
The Stage 7 upper bound applies by the unchanged count cap. At baseline budget zero, (2) implies $\sqrt n\widetilde b/v=o_p(1)$. The empirical expansion (M1) then gives the lower bound for each fixed finite list of alternatives. No smoothness beyond that upper bound and expansion is needed here. For any finite $n$ the oracle capacity on each transformed path is bounded by the corresponding original empirical capacity, by set inclusion.

**Known-law selectors.** Under the regular MPI assumptions of [Theorem O2](../../stage7-implementation/theory/oracle.md) or [Theorem O3](../../stage7-implementation/theory/stationary.md) the known-law limits on the transformed paths also equal the respective Stage 7 limits. At nonzero width slope, (2) perturbs every normalized budget by $o_p(1)$, so the two extremes of the limiting oriented segment are preserved. At zero slope and $r>0$, the normalized budgets include an asymptotically dense set in $[0,1]$ by applying (2) on a grid of mesh tending to zero. In the proof of O3 each lower bound on a winning record uses a strictly positive Brownian gap. Such a gap persists at nearby radii by continuity of the limiting path and running maxima. Thus it remains detectable on the perturbed grid even if the perturbations depend on the sample. The opposite bound follows by inclusion. At $r=0$ the original oracle limit is zero.

**Particular training-free allowances.** Assume the corresponding O2 or O3 regularity. If the normalized baseline allowance $\sqrt n b_n/v$ converges in probability to $u\in[0,r]$, the limiting joint success probability at nonzero slope is
$$
 J(r,u)=\Phi(z)\{\Phi(r+u)+\Phi(r-u)-1\}.
$$
Indeed the winning scaled displacement tends to $u$ or $-u$ according to the sign of the width slope, using O2 and (2). At zero slope the limit is $E[J(r,|U|)]$, where $U$ maximizes two-sided standard Brownian motion on $[-u,u]$, independent of the two global scores. O3's objective convergence and almost sure uniqueness at a fixed radius give this assertion for $u>0$. For $u=0$ use $U=0$ by the displacement constraint. Thus the stationary probability is bounded below by $J(r,u)$ by monotonicity. These arguments cover random allowances tending to a deterministic normalized limit. Arbitrary data-dependent multipliers need not have these limits.

Assume $\Phi(z)>\gamma>1/2$. For the [Stage 7 rules](../../stage7-implementation/study/core.py), consistency of the common pilot follows by localization to the MPI and the uniform truncated moment law of large numbers. In particular $\widehat\rho\to_p0$. Write $p_0=\gamma/\Phi(z)$, $t_0=\Phi^{-1}(p_0)$ and $r_0=\Phi^{-1}((1+p_0)/2)$.

- Zero allowance has $u=0$. Its limiting success reaches $\gamma$ exactly at $r_0$ and exceeds it above $r_0$.
- The fitted-correlation allowance has $u=(r-t_0)_+$. At nonzero slope it falls strictly below $\gamma$ at **every finite** $r$. For $r\le t_0$, $M(r)\le 2\gamma-\Phi(z)<\gamma$. Otherwise $J(r,r-t_0)=\gamma-\Phi(z)\{1-\Phi(2r-t_0)\}<\gamma$.
- The two-sided allowance has $u=0$ below $r_0$ and for $r\ge r_0$ solves $J(r,u)=\gamma$ with $0\le u<r$. Existence, uniqueness and continuity follow from strict decrease on positive $u$ and $J(r,r)<\gamma$. Thus above the threshold it gives equality at nonzero slope and at least $\gamma$ at zero slope. For fixed $e>0$ instead, its multiplier tends to $t_0$ by the defining equation and the increasing normalized tolerance. Then Section 4 applies.

The fitted-correlation rule is designed for a fixed positive scientific allowance. The loss of reliability in the shrinking regime arises from ignoring the second displacement boundary. A change of order $o_p(n^{-1/2})$ in the budget cannot resolve that loss. None of the local limit formulas supplies a finite-sample cutoff.

The deterministic [checks](limits_checks.py) verify the two truncated-exponential coefficients by independent moment calculations, the strict Pareto inequalities and the normal probability comparisons.
