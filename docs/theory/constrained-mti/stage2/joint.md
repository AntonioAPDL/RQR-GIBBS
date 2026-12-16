# Joint inference after selecting a constrained MTI

## Audit conclusion

The fixed-allowance correction in Stage 1 survives this audit. The result is pointwise in a fixed law, content and positive absolute allowance. Exact scan protection is finite-sample for content. The guarantee for the intersection with the retained-mean requirement is asymptotic. A single sample supplies the optimizer, pilot and refit. An important subtlety is that estimating the overall mean on this same sample induces *positive* dependence of the two errors oriented toward violation.

The correlation-adjusted margin gives limiting equality at regular strict activity. The common margin generally overcovers there, but it is sharp among constants multiplying the consistent displacement scale with the same scan count. The proof below also treats positive smooth contact without a curvature assumption and gives a separate localization rule for multiple population minimizers.

## 1. Setup and deterministic geometry

Take iid scalar observations with an atomless law $P$, a positive continuous density on the interior of an interval support, and $P Y^2<\infty$. Let $\mu=PY$, $Q=F^{-1}$ and $P_n$ be the empirical measure. For a closed interval $I$ of positive content write

$$
 p(I)=P(I),\qquad D(I)=P(Y1_I)/p(I)-\mu.
$$

The target minimizes width subject to $p(I)\ge c$ and $|D(I)|\le e$, with fixed $0<c<1$ and $e>0$ in response units. Any interval of greater mass contains a mass-$c$ subinterval with the same retained mean. Slide a probability window of length $c$ from its lowest to its highest position. The two averages bracket the original average and the moving integral is continuous. For a finite interval shortening is strict. It suffices to minimize

$$
 W_c(u)=Q(u+c)-Q(u),\qquad
 |d_c(u)|\le e,\qquad
 d_c(u)=c^{-1}\int_u^{u+c}Q(v)\,dv-\mu,\quad 0\le u\le 1-c.
$$

Use limits for support endpoints. The displacement is continuous and strictly increasing, with $d_c'(u)=W_c(u)/c>0$ in the interior. Its unique zero lies in the interior since the extreme averages strictly bracket $\mu$. A finite minimizer exists by lower semicontinuity and compactness. Assume uniqueness except in Section 8. Write its rank as $u_*$, interval as $I_*=[a,b]$, width $w=b-a$, displacement $d_*$ and retained mean $m_*=\mu+d_*$.

**Fitting rule.** For sample mass fraction $q_n$ and nonnegative fitting allowance $b_n$, consider all empirical quantile slices of fractional length $q_n$ starting at $u\in[0,1-q_n]$. Use the empirical quantile integral to define $\delta_n(u)$ just as for $d_c$, with $q_n,Q_n,\bar Y$ replacing $c,Q,\mu$. The candidate $H_n(u)$ is the closed hull of atoms of positive slice weight. Choose a shortest such hull with $|\delta_n(u)|\le b_n$, with any measurable tie convention. This definition profiles the unpenalized loss, with distinct observations and $1<nq_n<n$. A mass-one fit means the sample range. See [empirical proof](empirical.md) for optimization details. Here $b_n$ is a budget and $b$ an endpoint.

## 2. Consistency and the two errors evaluated on the same interval

**Lemma 1.** If $q_n\to_p c$ and $b_n\to_p e$, even if they depend on the data, the selected rank and endpoints converge in probability to $u_*,a,b$. This also holds at $e=0$.

**Proof.** Almost surely $\|Q_n-Q\|_1\to0$. Truncate both at $\pm M$, apply quantile convergence and bounded convergence, and bound the tails by $(P_n+P)(|Y|-M)_+$. The strong law and then $M\to\infty$ give the assertion. Thus for any convergent sequence of admissible starts and masses tending to $u,c$, the fractional displacement tends to $d_c(u)$ by absolute continuity of the integral. Quantile endpoint ranks differ from the slice limits by at most $1/n$. Interior quantile convergence and monotonicity give endpoint convergence along such sequences, with one-sided limits, possibly infinite, at the extremes. At a finite edge the support bound gives the missing one-sided inequality.

Pass to a further almost surely converging subsequence of $q_n,b_n$ from any subsequence. Every accumulation rank of selected slices is feasible and width has liminf at least the limiting population width. Interior, strictly feasible competitors approximate any optimum for $e>0$ by moving toward the zero of $d_c$. At $e=0$ the empirical zero exists by continuity and converges by strict population monotonicity. Comparing widths gives the reverse bound. Uniqueness and the subsequence principle prove the claim. Without uniqueness the proof gives convergence in distance to the compact set of minimizing ranks. It tolerates $o_p(1)$ excess width.

For any such hull $H$ with fractional tilt $\delta_H$, at most two atoms are partially used. If $N=nP_n(H)$ and $\widehat D(H)=P_n(Y1_H)/P_n(H)-\bar Y$, then

$$
 0\le N-nq_n<2,\qquad
 |\widehat D(H)-\delta_H|\le (N-nq_n)|H|/N.
$$

The second inequality follows by adding the omitted portions to the fractional average. It is $O_p(n^{-1})$ for consistent finite hulls. These inequalities concern distinct observations.

Put $J=1_{I_*}$, $G_n=\sqrt n(P_n-P)$ and define

$$
 \psi_p=J-c,\qquad \psi_D=J(Y-m_*)/c-(Y-\mu).
$$

**Lemma 2.** For every consistent slice hull $H$, jointly over any finite list of them,

$$
 \sqrt n\{p(H)-q_n\}=-G_n\psi_p+o_p(1),\qquad
 \sqrt n\{D(H)-\delta_H\}=-G_n\psi_D+o_p(1). \tag{1}
$$

**Proof.** For $h=1,Y$, the expected supremum of $|G_n(h1_I)|$ over intervals is bounded by $C\sqrt{P h^2}$. Symmetrize with independent signs conditional on the observations and sort by response. Each signed interval sum is a difference of two partial sums. Doob's $L^2$ inequality bounds the expected squared maximal partial sum by four times the sum of squared weights. Dividing by $n$ and taking expectations proves the bound. For endpoints within $\epsilon$ of $a,b$, apply that argument to differences from $J$ on the two endpoint neighborhoods. The upper bound becomes a constant times the square root of the second-moment integral there, tending to zero by atomlessness. This proves substitution at a random consistent index without independence or a specified endpoint rate. For the ratio use the exact identity

$$
 \sqrt n\{\widehat D(H)-D(H)\}=
 \frac{G_n[(Y-\mu-D(H))1_H]}{P_n(H)}-G_nY.
$$

The count identity, substitution and $P_n(H)\to_p c$ give (1). A trimmed mean at fixed ranks answers a different question. Here both population and empirical quantities refer to the *same random interval*.

## 3. Strict activity and a lower bound requiring no activity test

Use $s=1$ for $d_*=-e$ and $s=-1$ for $d_*=e$. Thus the potentially binding slack is $e+sD$, and empirical feasibility implies $b_n+s\widehat\delta\ge0$. Assume

$$
 \sqrt n(q_n-c)\to_p\kappa,\qquad
 \sqrt n(e-b_n)\to_p\tau
$$

for constants $\kappa,\tau$. Let $Z_p,Z_D$ denote the joint Gaussian limit of $G_n\psi_p,G_n\psi_D$.

**Theorem 1.** Under the preceding assumptions, with $s_p^2=c(1-c)$ and $s_D^2=P\psi_D^2$, mass succeeds with limiting probability $\Phi(z)$, $z=\kappa/s_p$. If $|d_*|<e$, joint success has the same limit. At either active sign,

$$
 \liminf_n \Pr\{p(\widehat I)\ge c,\ |D(\widehat I)|\le e\}
 \ \ge\ \Phi_2(z,\tau/s_D\,;\rho),\qquad
 \rho=\frac{ce}{s_p s_D}. \tag{2}
$$

Here $\Phi_2$ denotes the standard bivariate normal CDF with the indicated correlation. The bound is an equality and a limit if $a,b$ are interior and $sW_c'(u_*)>0$.

**Proof.** From (1), the scaled mass slack is $\kappa-G_n\psi_p+o_p(1)$. For strict slack use consistency. At activity the other mean inequality has slack tending to $2e$. Expand the relevant slack as

$$
 \sqrt n\{e+sD(\widehat I)\}
 = \tau-sG_n\psi_D + \sqrt n(b_n+s\widehat\delta)+o_p(1).
$$

The extra term is nonnegative. For a rigorous lower bound require both leading Gaussian coordinates of the slacks to exceed a fixed positive buffer, apply joint convergence, then decrease the buffer to zero. Direct integration gives

$$
 P\psi_p\psi_D=-cd_*,\qquad
 s_D^2=\operatorname{Var}(Y)+(1/c-2)\operatorname{Var}(Y\mid I_*).
$$

Subtracting the linear projection on $\psi_p$ leaves variance
$(1-c)^2\operatorname{Var}(Y\mid I_*)/c+(1-c)\operatorname{Var}(Y\mid I_*^c)>0$.
Thus $(Z_p,sZ_D)$ has correlation $\rho\in(0,1)$. In particular, the higher active sign requires reversing the sign of the displacement error. These calculations establish the lower bound including at a support boundary or a stationary contact.

For strict activity construct a comparator $H_0$ with exact fractional tilt $-s b_n$. Existence with probability tending to one and convergence to $I_*$ follow by bracketing its interior start with two fixed nearby ranks. In a neighborhood of $I_*$ width is a continuously differentiable function $\mathcal W(p,d)$ of true mass and displacement, since $d'_c(u_*)=w/c>0$. In particular $\mathcal W_d=cW'_c(u_*)/w$. In (1) the two leading terms cancel between $\widehat I$ and $H_0$. Integrate the gradient along the segment joining their true $(p,d)$ values. Optimality gives

$$
 0\ge |\widehat I|-|H_0|=
 \{s\mathcal W_d+o_p(1)\}(b_n+s\widehat\delta)+o_p(n^{-1/2}).
$$

Positivity forces the nonnegative fitting slack to be $o_p(n^{-1/2})$. The proof admits feasible optimization error $o_p(n^{-1/2})$ in width. It proves joint convergence of the two slacks to $(\kappa-Z_p,\tau-sZ_D)$ on the root-$n$ scale and hence equality in (2).

**Endpoints.** Put $P_0=\kappa-Z_p$ and $D_0=s\tau-Z_D$ under strict activity. Differentiating $p$ and the conditional first moment gives $dp=f(b)\,db-f(a)\,da$ and $c\,dd=(b-m_*)f(b)\,db+(m_*-a)f(a)\,da$. Consequently the joint limits of the scaled lower and upper errors are

$$
 \frac{cD_0-(b-m_*)P_0}{wf(a)},\qquad
 \frac{cD_0+(m_*-a)P_0}{wf(b)}.
$$

Subtract for width. In particular the *deterministic shift* in scaled width from a standardized inward correction $t$ is $s\mathcal W_d s_D t$ with the count held fixed. This is not a convergence-of-expectations assertion. At strict activity with $t=0$ the mean alone passes with probability tending to one half. At $e=0$ the other inequality has no fixed slack and (2) does not apply.

## 4. Exact content gate and its limiting quantile

For $1/2\le c<1$ and $1/2<\gamma=1-\alpha<1$, choose the least feasible $2\le k_n\le n$ with $A_n(k_n,c)\ge\gamma$, where $A_n(k,c)$ is the probability that every $k$-point span of $n$ independent standard uniforms is at least $c$. With probability at least $\gamma$, **every** closed interval retaining at least $k_n$ observations has population content at least $c$. Indeed, apply the probability integral transform and take a consecutive $k_n$-point block in that interval. This reasoning permits arbitrary selection or refitting at the same minimum count. Full known support or the whole line is a valid fallback if no count exists. Abstaining is a separate outcome, with no conditional-on-return guarantee.

An exact formula for [the count implementation](../scan.py) follows by moving a length-$c$ uniform window. With $h=n-k+1$ and $V\sim\operatorname{Bin}(n,2(1-c))$,

$$
 A_n(k,c)=\sum_{v=2h}^n \Pr(V=v)2^{-v}
 \sum_{\ell=h}^{v-h}\left[\binom v\ell-\binom v{h-1}\right].
$$

Only points in the two extreme strips of length $1-c$ change membership. Translate the right strip onto the left and order the labels. Conditional on $V=v$ the labels are fair independent signs. For $\ell$ left labels the outside count walks from $v-\ell$ to $\ell$, increasing on each left label. Success requires staying at least $h$ throughout. For admissible endpoints reflection through $h-1$ up to the first hit gives a bijection from failing paths to paths starting at $2(h-1)-(v-\ell)$ and ending at $\ell$, of which there are $\binom v{h-1}$. An exact equality of observed span to $c$ has probability zero. Computed counts must avoid rounding across $\gamma$. A tolerance decrement from the requested confidence changes the claim.

Let $M_n$ be the maximum number inside a length-$c$ probability window. Then $A_n(k,c)=\Pr(M_n<k)$. Write $L=1-c$. The uniform empirical process theorem and the supremum mapping give the limit of $(M_n-nc)/(s_p\sqrt n)$ as the supremum of $[B(Lt+c)-B(Lt)]/s_p$ for a standard bridge $B$ and $0\le t\le1$. Its covariance is $1-|t-r|/c$ because these probability windows overlap. Matching covariances identifies the process as
$\sqrt{(2c-1)/(2c)}\,Z + (2W_t-W_1)/\sqrt{2c}$ with independent standard normal $Z$ and Brownian motion $W$. Pitman's identity gives the limit distribution

$$
 T_c=\sqrt{(2c-1)/(2c)}\,Z+\chi_3/\sqrt{2c},
 \qquad z_c=F_{T_c}^{-1}(\gamma)
$$

with independent terms. This law is continuous and strictly increasing at the quantile. Feasibility holds eventually since the uniform range tends to one. The lattice step vanishes after scaling, so $\sqrt n(k_n/n-c)\to s_p z_c$. Moreover $\Phi(z_c)>\gamma$. The supremum dominates the first coordinate and the two endpoint coordinates have correlation $1-1/c<1$, giving a strict probability difference at the positive quantile even when $c=1/2$ and the endpoints are perfectly anticorrelated. Positivity follows by domination of a standard normal and $\gamma>1/2$.

## 5. Same-sample pilot and refit

1. Use the preceding count for the pilot and refit. For the pilot set the allowance to $e$. Let $\widehat J$, $\widehat p$, $\widehat m$ denote its closed-set membership, empirical fraction and retained mean. Compute

$$
 \widehat s_D^2=P_n\{\widehat J(Y-\widehat m)/\widehat p-(Y-\bar Y)\}^2,\quad
 \widehat\rho=\min\{1-1/n,\ c|\widehat m-\bar Y|/(s_p\widehat s_D)\}.
$$

2. Use either the common constant $t_0=\Phi^{-1}(\gamma/\Phi(z_c))$ or the positive solution $t(r)$ to $\Phi_2(z_c,t(r)\,;r)=\gamma$ at $r=\widehat\rho$.
3. Fit again with $b_n=(e-t\,\widehat s_D/\sqrt n)_+$, retaining the count. Count infeasibility calls for the support fallback above. On a numerical failure use a count-valid fallback and record that occurrence.

**Theorem 2.** For fixed $e>0$ and the unique optimizer in Section 1, both margins give finite-sample content protection and pointwise joint success with liminf at least $\gamma$. For strict activity the fitted-correlation version has limit $\gamma$, whereas the common version has limit $\Phi_2(z_c,t_0\,;\rho)>\gamma$. Assume numerical failures have probability tending to zero and computed multipliers differ from their mathematical definitions by $o_p(1)$.

**Proof.** Pilot localization and interval uniform laws for $1,Y,Y^2$ yield consistent first and second moments. For the latter truncate and apply the maximal inequality in Section 2 to bounded weights, controlling the remainder by $(P_n+P)Y^2 1_{\{|Y|>M\}}$. Thus $\widehat s_D\to_p s_D$ without fourth moments. The estimated correlation tends to $c|d_*|/(s_p s_D)<1$. The bivariate CDF at $t=0$ is at most $1/2$ and increases continuously and strictly to $\Phi(z_c)>\gamma$ as $t\to\infty$. The solution is continuous at every limiting correlation. The bivariate CDF increases strictly in correlation for finite coordinates and $|r|<1$, as follows by differentiating its density in $r$, which gives the mixed spatial derivative, and integrating to obtain the positive density at the two thresholds. Hence $t(r)\le t_0$ for $r\ge0$. Clipping the budget to zero has vanishing probability for fixed positive $e$. Theorem 1 now applies with $\tau=t\,s_D$ at the limiting multiplier. Pilot and refit need no independence since only consistency of the estimated multiplier and scale enters this argument. The finite-sample content event is unaffected by clipping or a count-valid fallback.

**Implementation caution.** A fixed grid interpolating $t(r)$ is not automatically exact in this asymptotic statement. A root computed with diminishing error, a refining grid, or evaluation at a rigorously rounded-down correlation is appropriate. A conservative lower correlation chosen from a fixed grid preserves a lower bound by monotonicity, but can lose equality. At grid discontinuities the bound follows directly from $t_{\rm grid}\ge t(\widehat\rho)$ and the nonnegative-slack proof. A fixed rounded-down approximation to $t_0$ has no such guarantee.

## 6. Sharpness of the common multiplier

**Proposition 3.** Fix $c,\gamma,e$ as in Theorem 2. Over constant inward multipliers applied to the same consistent displacement scale with the same scan count, $t_0$ is the least value attaining the pointwise asymptotic lower bound for every regular strictly active law in this class.

**Proof.** For $X\sim\operatorname{Exp}(1)$ the width derivative is strictly positive on every interior rank, and $d_c(0)=(1-c)\log(1-c)/c<0$. Take $Y=LX$ with $L$ a large finite constant. The effective allowance for $X$ is $e/L$, so the unique optimum is at the interior lower active edge. As $L\to\infty$ its rank approaches the interior MPI rank. The displacement standard deviation for $Y$ divided by $L$ tends to a strictly positive limit by Section 3 and continuity of the conditional moments. Thus $\rho_L=ce/(s_p s_{D,L})\to0$. For any $t<t_0$ the limiting joint success for these laws approaches $\Phi(z_c)\Phi(t)<\gamma$. Choose one sufficiently large **fixed** $L$ before taking $n\to\infty$. This disproves the guarantee for that multiplier. Theorem 2 proves sufficiency.

This is a restricted optimality statement. It concerns constant standardized margins and limiting probabilities. It says nothing about finite-sample optimality, minimax expected length or uniform convergence over distributions. For the same count the gain from tuning the correlation cannot exceed $t_0-\Phi^{-1}(\gamma)$ standard errors in the asymptotic adjustment. At $c=.90,\gamma=.95$ the difference is about $0.0465$.

## 7. Smooth positive contact without a curvature requirement

**Proposition 4.** In the unique-optimizer setting suppose $|d_*|=e>0$, the two endpoints are interior, $Q$ is twice continuously differentiable near both ranks and $W'_c(u_*)=0$. Use deterministic integer $k_n=nc+O(\sqrt n)$ with $\sqrt n(k_n/n-c)\to\kappa$ and $b_n=e+O_p(n^{-1/2})$. Under the exact shortest feasible selector, the mean requirement passes with probability tending to one, so joint success tends to $\Phi(\kappa/s_p)$. This assertion needs no positive lower bound on $W_c''$.

**Proof.** An ordinary feasible $k_n$-block exists with probability tending to one by approximating the population zero-displacement window. The exact integer equivalence therefore reduces selection to whole blocks. Write $W_{nj}=Y_{(j+k_n-1)}-Y_{(j)}$, $D_{nj}$ for that block's empirical displacement, $j_0=1+\lfloor nu_*\rfloor$, $\ell_n=n^{-2/5}$ and $r_n=\sqrt{\ell_n/n}$. Uniformly on a fixed small neighborhood of the optimal rank,

$$
 D_{nj}=d_c(j/n)+O_p(n^{-1/2}).
$$

Indeed, the uniform empirical CDF error is $O_p(n^{-1/2})$, by the signed-sum argument above. Interior quantiles are locally Lipschitz. The block endpoints therefore have this same approximation rate relative to $Q(j/n),Q(j/n+c)$, and uniform errors of truncated sums have the same bound by Section 2. Equivalently use the two actual endpoint ranks to evaluate the population integral and apply the ratio identity. Thus for each fixed $0<\epsilon<1$, the blocks at $j(t)=j_0+s\lfloor n\ell_n t\rfloor$, $\epsilon\le t\le1$, are all feasible with probability tending to one. The inward displacement is $(w/c)\ell_n t+o_p(\ell_n)$ after orientation.

Set $g=Q'(u_*)=Q'(u_*+c)>0$. We claim

$$
 \{(W_{n,j(t)}-W_{n,j_0})/r_n\}_{0\le t\le1}
 \ \Rightarrow\ \{\sqrt{2}\,g B_t\}_{0\le t\le 1} \tag{3}
$$

for a standard Brownian motion. Represent uniform order statistics as cumulative sums of iid mean-one exponentials divided by their total over $n+1$ terms. This follows from changing variables to the total and normalized spacings, whose density is constant on the simplex after integration over the total. For each endpoint the change in uniform rank is a signed sum of $\lfloor n\ell_n t\rfloor$ consecutive exponentials divided by the same total. The two deterministic index ranges are disjoint for large $n$. Subtracting the lower increment from the upper cancels their identical means. The partial-sum invariance principle and total divided by $n$ tending to one give the difference of two independent Brownian motions after scaling by $r_n$. In the reflected direction both signs reverse, leaving the law unchanged. Taylor expansion of $Q$ at the two fixed ranks costs $O_p(\ell_n^2+n^{-1})=o_p(r_n)$ uniformly. This proves (3), with convergence to a continuous process. Applying the argument on both sides also yields

$$
 \sup_{|j-j_0|\le K\sqrt n}|W_{nj}-W_{n,j_0}|/r_n\to_p0
$$

for every finite $K$, by stochastic continuity at time zero and $1/(\sqrt n\ell_n)\to0$.

Brownian motion has a strictly negative minimum on $[0,1]$ almost surely by the reflection principle. For any desired error probability choose first a sufficiently small $\epsilon>0$ and then a sufficiently small $\eta>0$ so that the minimum of the limit in (3) on $[\epsilon,1]$ is below $-\eta$ with at least the desired probability. Comparing with the feasible competitors excludes every fixed $K\sqrt n$ neighborhood of $j_0$ for the selected block with probability tending to one. By consistency, local positivity of $d'_c$, and the root-$n$ approximation for block means, the absolute empirical displacement difference from $d_*$ times $\sqrt n$ must diverge in probability. Feasibility makes the outward difference at most $O_p(n^{-1/2})$, so $\sqrt n(e+s\widehat\delta)\to_p+\infty$. Equation (1) finishes the proof.

This argument proves the pass probability directly. A precise distribution of the selected location requires further conditions. See the [regime analysis](../stage1/regimes.md) for a stronger local law under positive curvature. The contact proof above is for the unmodified exact width objective.

## 8. A separate rule for nonunique population optima

Localization cannot be dropped from the original argument. For example, with a uniform population on $[0,1]$ and $e>1$, every block satisfies the empirical and population mean bounds. The shortest $k_n$-span has mass success exactly $A_n(k_n,c)\to\gamma$, rather than $\Phi(z_c)$. A random limiting location invalidates substitution at a fixed interval. This example demonstrates the mass-law failure, not failure of the joint lower bound for that uniform law.

**Proposition 5.** Allow a compact set $S$ of population minimizing ranks, all strictly interior with the regular density of Section 1. Let $u_L=\min S$. For both pilot and refit, replace shortest width by minimization of

$$
 |H_n(u)|+\lambda_n u,\qquad |\delta_n(u)|\le b_n,\qquad
 \lambda_n>0,\quad \lambda_n\to_p0,\quad \sqrt n\,\lambda_n\to_p\infty.
$$

For example use $n^{-1/4}$ times a consistent positive scale. In each pass assume $q_n=c+O_p(n^{-1/2})$, $b_n=e+O_p(n^{-1/2})$. The selected rank converges to $u_L$. Theorems 1 and 2 apply with this deterministic optimum, including equality for the fitted-correlation margin under strict activity there. This variant changes the estimator and requires its own implementation and numerical study before practical adoption.

**Proof.** The rank is the lower probability fraction of the fractional slice. On the compact feasible set its width is lower semicontinuous since a knot can only drop atoms. Thus a minimum exists. The added objective has oscillation at most $\lambda_n=o_p(1)$. Lemma 1 puts the selected rank in any fixed small compact interior neighborhood of $S$ with probability tending to one. Uniformly there, the empirical widths and tilts differ from $W_c(u)$ and $d_c(u)$ by $O_p(n^{-1/2})$. This follows from the uniform CDF bound, local quantile Lipschitz continuity, and integration over interior ranks. The closed-hull endpoint convention changes ranks by at most $1/n$.

The selected rank can be projected to the population feasible segment by moving at most $O_p(n^{-1/2})$, since $d'_c$ is bounded below locally. The smooth population width is Lipschitz there. Hence its empirical width is at least $\min W_c-O_p(n^{-1/2})$, where the minimum is over the feasible segment. For a competitor at $u_L$, keep $u_L$ if empirically feasible, otherwise move toward the population zero until the tilt becomes feasible. The same uniform tilt approximation and derivative bound give a rank $v_n=u_L+O_p(n^{-1/2})$ and a width at most $\min W_c+O_p(n^{-1/2})$. Comparing penalized objectives gives $\lambda_n(\widehat u-v_n)\le O_p(n^{-1/2})$, so the selected rank exceeds $u_L$ by at most $o_p(1)$. Its distance to $S$ tends to zero, proving localization.

For strict activity let $v_0$ denote the empirical edge comparator in Section 3. Between its rank and the selected rank, the piecewise linear empirical tilt has slope bounded below by a positive constant with probability tending to one, by the local uniform quantile approximation and positive limiting width. Thus $|\widehat u-v_0|\le C(b_n+s\widehat\delta)$ on that event. The extra difference in objectives is at most $C\lambda_n(b_n+s\widehat\delta)$ in absolute value. Absorb this into the strictly positive coefficient in the binding proof. The remaining arguments in Theorems 1 and 2 use only localization and feasibility. Apply the proof first to the pilot and then to its refit since the pilot ensures the required budget rate.

The leftmost convention is deliberate and breaks reflection symmetry under population ties. It is a localization device. Do not attribute exact empirical width optimality to the modified fit or claim Proposition 4 for it.

## 9. Scope, implementation and antecedents

- For a predeclared absolute allowance the sensitivity to the reference mean is already in $\psi_D$. If an estimated scale determines the budget, its extra first-order term generally changes the variance and covariance. For the [sample standard deviation](standardized.md) the oriented correlation remains positive at activity, permitting the same common multiplier with the corrected standard error under the stated assumptions.
- At $e=0$ or with shrinking $e_n$, the other mean inequality can remain relevant. At fixed $e>0$, clipping is asymptotically negligible but can dominate finite samples. Report clipping and both failures jointly.
- Data-dependent choice of allowance after inspecting the fitted frontier requires additional simultaneous arguments. The finite-sample content event alone survives arbitrary choice at the same count.
- The argument grants no uniform error rate under only a second moment. An upper-tail observation can alter the estimated variance and the reference mean together. Empirical diagnostics should compare a known influence scale with its estimate on matched data.
- For generic constrained optimization precedents and the relationship to minimum-volume regions see the [priority review](../stage1/asymptotic_prior.md). For random-index substitution compare [van der Vaart and Wellner (2007)](https://arxiv.org/abs/0709.1013). For uniform spacings see [DasGupta, order statistics notes](https://www.stat.purdue.edu/~dasgupta/orderstats.pdf). For the scan limit see [Pitman (1975)](https://www.cambridge.org/core/journals/advances-in-applied-probability/article/abs/onedimensional-brownian-motion-and-the-threedimensional-bessel-process/E991F73716F6F8AAE36EF6312EAA421F) and the [scan note](../stage1/scan_limit.md). The arguments here are research derivations. No priority claim rests on a standard Gaussian identity or the use of a vanishing rank penalty.

## Appendix. A paired localization diagnostic

For $U[0,1]$, $c=.9$ and $e=.02$, $d_c(u)=u-.05$ and the entire interval $[.03,.07]$ minimizes feasible width. This includes two active points and a continuum of slack points. For the **pilot alone**, compare the exact width fit to the modified objective with $\lambda_n=n^{-1/4}$ in unit-support coordinates. The metric is mean absolute distance to $.03$, the selected target of the modified rule. The original objective is indifferent among population minimizers, so this is a localization diagnostic, not a comparison of decision losses.

| $n$ | $k_n$ | Original distance | Modified distance | Original mass pass | Modified mass pass |
|---:|---:|---:|---:|---:|---:|
| 500 | 467 | .01234 | .01170 | .96875 | .97025 |
| 5,000 | 4,555 | .01626 | .00768 | .97350 | .97800 |
| 50,000 | 45,173 | .01887 | .00370 | .97475 | .98650 |

The modified distance decreases, but even at 50,000 the content pass estimate is below its .99517 limit. With 4,000 paired samples per row, marginal Monte Carlo standard errors for pass probabilities are at most .0028 in these cells. No mean correction or joint assessment was run here. This is a slow-convergence example and does not justify preferring the modified rule in practice. Run in this directory using NumPy and [the exact scan code](scan_check.py).

```python
import numpy as np
from scan_check import required
for n in (500,5000,50000):
    rng = np.random.default_rng(207082+n)
    k = required(n, ".90", ".95")
    all_runs = []
    for _ in range(100):
        x = rng.exponential(size=(40,n+1)).cumsum(1)
        x = x[:,:n] / x[:,[-1]]
        sm = np.c_[np.zeros(40), x.cumsum(1)]
        d = (sm[:,k:]-sm[:,:-k])/k - sm[:,[-1]]/n
        width = x[:,k-1:] - x[:,:n-k+1]
        ii = np.arange(40)
        first = (d >= -.02).argmax(1)
        assert (d[ii,first] <= .02).all()
        u = np.arange(n-k+1)/n
        rep = []
        for lam in (0., n**(-.25)):
            score = np.where(abs(d)<=.02, width + lam*u, np.inf)
            j = score.argmin(1)
            # All interior pieces are dominated by their left knot if it qualifies.
            r = np.maximum(1,first)
            f = (-.02-d[ii,r-1])/(d[ii,r]-d[ii,r-1])
            v = (r-1+f)/n
            w = x[ii,r+k-1] - x[ii,r-1]
            edge = (first>0) & (w+lam*v < score[ii,j])
            selected = np.where(edge, v, u[j])
            mass = np.where(edge, w, width[ii,j])
            rep.extend([abs(selected-.03),mass>=.90])
        all_runs.append(np.asarray(rep))
    print(n,k,np.hstack(all_runs).mean(1))
```
