# Joint inference for a sample-dependent budget

The main result below protects an entire set of choices at once. At a fixed law the gain from choosing among these particular budgets is a finite-sample question. At strictly active optima we can also calculate how much changing the action set costs to first order.

## 1. Setup

Use the assumptions and definitions of [Stage 2, Sections 1–5](../../stage2/joint.md). Observations are iid with a fixed atomless law P, positive continuous density in the interior of an interval support, finite second moment, and a unique finite population shortest interval $I_*$ subject to $p(I)\ge c$, $|D(I)|\le e$. Fix $1/2\le c<1$, $1/2<\gamma<1$ and an absolute $e>0$. Let $\mu=PY$, $d_*=D(I_*)$, $m_*=\mu+d_*$ and $J=1_{I_*}$. The optimum has mass c by the sliding-window argument. Put

$$
 \psi_p=J-c,\qquad \psi_D=J(Y-m_*)/c-(Y-\mu),\qquad
 s_p^2=c(1-c),\quad v^2=P\psi_D^2.
$$

Fix the least qualifying [simultaneous count](../../stage2/scan.md) k and write $q_n=k/n$. Assume k exists, as it does eventually. With $G_n=\sqrt n(P_n-P)$ and $\Phi$ the standard normal CDF,

$$
 \sqrt n(q_n-c)\longrightarrow s_p z,\qquad
 z=F_{T_c}^{-1}(\gamma),\qquad
 T_c=\sqrt{(2c-1)/(2c)}\,Z_0+\chi_3/\sqrt{2c},\qquad
 t_0=\Phi^{-1}\{\gamma/\Phi(z)\}.
$$

Here $Z_0$ is standard normal independent of the chi variable. In particular $\Phi(z)>\gamma$. The count is fixed throughout fitting and selection. Let $H_n(b)$ be the empirical winner with fractional tilt $\delta_n(b)$, with the tie conventions in [the path identity](README.md). Estimate v from the empirical score at the closed pilot hull $H_n(e)$, using divisor n and its actual proportion. The fixed-law pilot consistency and the integrability argument in [Stage 4](../../stage4-implementation/theory/README.md) give $\widehat v\to_p v>0$ under these assumptions. All statements concern exact optimization and the stated quantiles. Numerical exceptions with probability tending to zero do not affect probability limits if a valid fallback is used. Expected-width claims below require control of any fallback cost too.

## 2. A simultaneous lower bound

Define the guarded budgets by

$$
 b_L=(e-t_0\widehat v/n^{1/4})_+,\qquad
 b_C=(e-t_0\widehat v/\sqrt n)_+,\qquad
 \mathcal G_n=\{H_n(b):b_L\le b\le b_C\}.
$$

**Theorem 1.** In finite samples, content succeeds for every member of this set simultaneously with probability at least $\gamma$. At slack $|d_*|<e$, both the probability that all members succeed jointly and the probability that any member succeeds jointly tend to $\Phi(z)$. At activity $|d_*|=e$, put $s=-\operatorname{sign}(d_*)$ and $\rho=ce/(s_p v)$. Then

$$
 \liminf_n\Pr(\text{all guarded hulls succeed})\ \ge\
 \Phi_2(z,t_0;\rho)>\gamma,\qquad
 \Pr(\text{some guarded hull succeeds})\longrightarrow\Phi(z).
$$

Here $\Phi_2$ is the bivariate standard normal CDF with correlation $\rho$. If both endpoints are interior and $sW_c'(u_*)>0$, the first lower bound is a limit and equality to the bivariate CDF. Here $u_*$ is the left probability rank and $W_c(u)=Q(u+c)-Q(u)$, with Q the population quantile. The lower bound applies to every measurable selection, including an offline learned policy, a discontinuous function of the data, or an adversarial choice. The statement is pointwise in P.

**Proof.** Each closed action contains at least k observations. The uniform spacing construction in the count lemma is simultaneous over every such interval, proving the first assertion. If k is infeasible the asserted action class is unavailable. A whole-line fallback changes the class.

Both budget bounds converge in probability to e. Consequently the consistency and empirical-process substitutions in Stage 2 Lemmas 1–2 give, uniformly over these budgets,

$$
 \sqrt n\{p(H_n(b))-c\}=s_p z-G_n\psi_p+o_p(1),\qquad
 \sqrt n\{D(H_n(b))-\delta_n(b)\}=-G_n\psi_D+o_p(1).
$$

For clarity, take the measurable maximizer of an endpoint error over the finitely many distinct winning hulls, using witness budgets in the guard. Its budget converges to e as well, so consistency applies to that maximizer. This gives uniform localization. The empirical process for nearby intervals has a modulus bounded in expectation by a constant times the square root of the integral of $1+Y^2$ over shrinking endpoint neighborhoods, by symmetrization and a maximal partial-sum inequality as in Lemma 2. The closed-versus-fractional discrepancy is at most width divided by k on distinct samples. Uniform widths are tight by localization. Thus all errors vanish uniformly. This argument does not require a union bound over the number of visited knots or conditioning on the selected budget.

At slack all mean constraints pass with probability tending to one. At activity the opposite mean slack converges uniformly to $2e$. For the binding side,

$$
 \sqrt n(e+sD(H_n(b)))
 =\sqrt n(e-b)+\sqrt n(b+s\delta_n(b))-sG_n\psi_D+o_p(1).
$$

The middle term is nonnegative for every b. The first term is at least $\min(t_0\widehat v,e\sqrt n)\to_p t_0 v$. At the lower endpoint $b_L$ it tends to infinity. The normalized pair $X_n=G_n\psi_p/s_p$, $Z_n=sG_n\psi_D/v$ converges to a standard normal pair $(X,Z)$ with correlation $\rho$, since $P\psi_p\psi_D=-cd_*$. After projecting $\psi_D$ on $\psi_p$ the residual variance is $(1-c)^2\operatorname{Var}(Y\mid I_*)/c+(1-c)\operatorname{Var}(Y\mid I_*^c)>0$. Hence $0<\rho<1$. Requiring $X_n<z-\epsilon$ and $Z_n<t_0-\epsilon$ guarantees all successes except on an event of probability tending to zero. Let $\epsilon$ decrease to zero. Normal boundary probabilities vanish. The bivariate CDF increases strictly with correlation, so the lower bound beats $\Phi(z)\Phi(t_0)=\gamma$. For existence, the hull at $b_L$ meets both mean constraints with probability tending to one, and the common leading content slack bounds success of any guarded hull from above. At strict activity the common action attains the lower bound in the limit by Stage 2 Theorem 1, so the probability of universal success cannot be larger. This proof uses no tightness assumption on the maximum scaled budget correction. $\square$

The specific exponent $1/4$ only ensures convergence of the lower budget to e and divergence of its scaled inward correction. The lower bound survives any lower endpoint converging to e below $b_C$. Existence as stated also needs the diverging correction at activity.

**Corollary 1.** At each fixed law, for all sufficiently large n the common action is **exactly optimal in expected width** for the guarded problem at confidence $\gamma$. This holds even against rules that know the law. The probability of its success eventually exceeds $\gamma$ strictly, by Theorem 1. For every sample its feasible set contains those at all smaller budgets, so no guarded action can be narrower. The same assertion holds for any fixed finite list of such laws and the maximum of their standardized expected widths. There is no asserted numerical threshold n at which this happens. At large n the guard can itself be the source of excess width relative to a larger menu.

**Corollary 2.** For the exact rules, every guarded selector's expected width converges to $W_c(u_*)$. This is an unscaled assertion. To check uniform integrability, choose two fixed interior mass-c rank windows whose displacements are strictly negative and strictly positive. Their endpoints are finite. Approximate each by k consecutive observations starting at the corresponding rounded rank. With probability $1-O(1/n)$ both blocks lie in a fixed compact interval and still bracket zero in displacement. Indeed, use fixed small probability neighborhoods of the four endpoints. Chebyshev bounds on empirical proportions at these and the original endpoints put the rounded block endpoints in those neighborhoods and change membership by at most a chosen small fraction. Inside the compact interval this changes the means by an arbitrarily small fixed amount. Apply Chebyshev also to the four truncated sums needed for those means and to the full mean. The positive displacement gaps absorb these errors and the deterministic $q_n-c$. A zero slice then exists inside that same compact interval, bounding the width of every winner. On the exceptional event the range is bounded by $2\max_i|Y_i|$. Since

$$
 n^{-1}E\max_iY_i^2\le K^2/n+E[Y^2 1\{|Y|>K\}]\longrightarrow 0
$$

in the successive limits $n\to\infty$ then $K\to\infty$, Cauchy–Schwarz bounds the exceptional expected width by $o(1)$. Uniform localization from the preceding proof completes the claim. This calculation gives no root-n expectation rate.

## 3. The law-informed frontier on the root-n scale

This section assumes strict activity as defined above. It compares **two complete paths**, full $[0,e]$ and guarded $[b_L,b_C]$. The five-action discretization is a different menu. Let $t_*=0$ for the full path and $t_*=t_0$ for the guard. Write $b(t)=(e-\widehat v t/\sqrt n)_+$ and $W_n(t)=W(H_n(b(t)))$. The shortest width $W_0$ in [the oracle theorem](README.md) is $W_n(t_*)$. Define $A=s\,c W'_c(u_*)v/W_c(u_*)>0$.

**Theorem 2.** Let $\Delta_n$ be the minimum extra width for success relative to that shortest action, set to infinity when no success exists. For any fixed $x\ge0$ in response units,

$$
 \Pr(\sqrt n\,\Delta_n\le x)\longrightarrow
 F_*(x)=\Phi_2(z,t_*+x/A;\rho).
$$

The limit assigns probability $\Phi_2(z,t_*;\rho)$ to zero and $1-\Phi(z)$ to infinity. For $0\le r<\Phi(z)$ the optimal expected-width cost under known P obeys

$$
 \sqrt n\{V_n(r)-E W_n(t_*)\}
 \longrightarrow \int_0^r Q_{F_*}(u)\,du.
$$

This concerns a difference of expected widths. No rate on the expectation of the baseline itself is needed.

**Proof.** For each fixed $T>t_*$, the path contains every $b(t)$ with $t_*\le t\le T$ for large n. Uniformly on this compact set the mass expansion in Theorem 1 and the uniform limits

$$
 \sqrt n(e+sD(H_n(b(t))))=v(t-Z_n)+o_p(1),\qquad
 \sqrt n\{W_n(t)-W_n(t_*)\}=A(t-t_*)+o_p(1)
$$

hold. To see the first equality, a fractional slice with exact tilt $-s b(t)$ exists near the interior optimum by bracketing that tilt with two nearby fixed ranks. It is consistent uniformly because displacement increases strictly and $b(t)\to_p e$ uniformly. Compare its hull to the selected one. The empirical-process terms in their mass and displacement differences cancel by uniform substitution. Locally the width is differentiable in true mass and displacement, with displacement derivative $\mathcal W_D=cW_c'(u_*)/W_c(u_*)$. Subtracting widths, optimality implies

$$
 0\ge(s\mathcal W_D+o_p(1))(b(t)+s\delta_n(b(t)))+o_p(n^{-1/2}).
$$

All remainder bounds hold uniformly by localization, continuity of the gradient and the empirical-process modulus. Strict positivity forces the empirical fitting slack uniformly to $o_p(n^{-1/2})$. Substitution yields the first equality. Subtract the expansions at t and $t_*$ and apply the same gradient argument for the width equality.

Choose $T$ so $A(T-t_*)>x$. With probability tending to one, every choice affordable at scaled cost x has a representation with $t\le T$, since width increases weakly with t. Thus any affordable success requires $X_n\le z+o_p(1)$ and $Z_n\le t_*+x/A+o_p(1)$. Conversely for $x>0$ take $t=t_*+(x-\epsilon)/A$ with $0<\epsilon<x$. This one choice is affordable with probability tending to one and has limiting success $\Phi_2(z,t;\rho)$. Let $\epsilon\downarrow0$. For $x=0$ use $t=t_*$ itself. This proves the CDF claim, including the atom at zero. On $(0,\infty)$ the limiting CDF is continuous and strictly increasing to $\Phi(z)$. For $r<\Phi(z)$ one finite x has limiting CDF strictly above r. Thus the scaled quantiles on $(0,r)$ are eventually uniformly bounded, and converge almost everywhere there. Apply bounded convergence and the exact integrated-quantile formula. $\square$

For the **full** path the mass escaping to infinity on this scale may include finite successes costing much more than $1/\sqrt n$. Do not equate it with the finite-sample probability of no successful hull. For the guard, Theorem 1 also identifies the existence limit. At $r=\Phi(z)$ a separate tail argument would be needed.

**Interpretation.** For $r>\Phi_2(z,t_*;\rho)$ below $\Phi(z)$, solve $\Phi_2(z,t_r;\rho)=r$. The limiting oracle increment is

$$
 A\int_{t_*}^{t_r}(t-t_*)\varphi(t)
 \Phi\left(\frac{z-\rho t}{\sqrt{1-\rho^2}}\right)\,dt .
$$

Below or at the initial atom it is zero. [local.csv](local.csv) evaluates these differences divided by the population SD for the four Stage 4 laws. In particular, the guarded increment at .95 vanishes for all four. A full-path oracle can spend its extra width only on the draws that need it, a decision that requires the true law. None of the coefficients is a general approximation guarantee at n=500.

## 4. Boundaries of the results

- **Nonunique optima.** For Uniform(0,1), $c=.90$, $e=.10$, every mass-c population window has width c and displacement at most .05 in absolute value. The empirical whole-block displacements are uniformly within $o_p(1)$ of those limits and the pilot SD is bounded. With probability tending to one every k-block qualifies throughout the guard. The shortest k-span then succeeds on mass exactly when all spans do. Thus joint success tends to $\gamma$ by the continuous limit of the scan, strictly below the unique-slack prediction $\Phi(z)$. The common strict surplus can disappear.
- **Shrinking tolerance.** If $e_n=o(n^{-1/2})$ and $b_n\le e_n$, localization at the unique zero-displacement optimum follows from [Stage 2 Lemma 1](../../stage2/joint.md). The scaled true displacement converges to a nondegenerate centered normal by Lemma 2, since the fractional shift is $o(n^{-1/2})$. Joint success tends to zero. The opposite side of the mean constraint no longer has fixed slack.
- **Changing laws.** The common action belongs to the guard. Its success tends to about .712 in the [variance-one upper-tail sequence](../../stage4-implementation/theory/mixtures.md). The simultaneous bound cannot be made uniform over all finite-variance laws. A sequence of changing targets or population families needs a separate analysis.

## 5. Transferring the frozen policies across n

The following calculation was made **after** the [policy lock](../study/locked.json) and describes a sequence that keeps those numerical cutoffs and action probabilities fixed. It does not analyze a newly trained policy at each n. Fix a strictly active law and design as in Theorem 2.

For the [deployment features](../study/menu.py), the relative price of tightening converges in probability to zero because both widths converge to the same strictly positive limit. The unfettered bootstrap multiplier is tight by [Stage 4 Theorem 2](../../stage4-implementation/theory/README.md) for the 399 draws and specified order rank. Thus its probability of clipping goes to zero. The leverage feature also tends to zero by the maximal-score argument in that theorem. Both frozen thresholds are strictly positive, so the adaptive policy uses cell 000 with probability tending to one. Its limiting row mixes common and midL. Write h for the probability of midL, the midpoint in budget between the projected bootstrap and $b_L$. For the frozen adaptive and fixed policies h is about .378412 and .864187 respectively.

The projected bootstrap correction is $O_p(n^{-1/2})$ and the midL correction is $t_0 v/(2n^{1/4})+o_p(n^{-1/4})$. The midL mean succeeds with probability tending to one by the lower slack bound, so it reaches $\Phi(z)$ jointly. The exact tilt comparison in Theorem 2 also applies at midL: it only requires consistency of the budget for the localization and cancellation steps. Consequently the true mass differs from c by $O_p(n^{-1/2})$, and the displacement changes by $s t_0 v/(2n^{1/4})+o_p(n^{-1/4})$ relative to common. Differentiability and the independent draw for the policy row give

$$
 R_n\to (1-h)\Phi_2(z,t_0;\rho)+h\Phi(z),
 \qquad n^{1/4}(W_n^{\rm chosen}-W_n(t_0))
 \Rightarrow \tfrac12t_0 A\,{\rm Bernoulli}(h).
$$

These joint limits are about .96761 and .98915 for the severe lognormal and .96757 and .98914 for its bounded match, in adaptive then fixed order. Both rows spend extra width at a slower rate than root n. The fixed row spends more and attains higher reliability in this limit. A new fixed mixture copying adaptive row 000 has the same two limits as the transferred adaptive policy. No finite-n comparison follows from these limits alone.

**Mean excess width under a fourth moment.** The last weak limit also gives the limiting scaled mean excess $h t_0 A/2$ under $P Y^4<\infty$, which holds on both primary laws. Here are details because rare broad intervals can otherwise obstruct this interpretation.

Let R be the sum of the suprema of absolute empirical errors over intervals for the functions $1,Y$, plus $|\bar Y-\mu|$. The signed partial-sum proof of Stage 2 Lemma 2 gives $E R^2=O(1/n)$: use Jensen with an independent sample, symmetrize, square the two maximal partial-sum bounds and apply Doob's squared inequality conditionally. Therefore on intervals with mass bounded below by $c/2$ and R small, $|\widehat D-D|\le K R$ for a deterministic K, by the ratio identity and $P|Y|<\infty$. Set $\delta=t_0\widehat v/n^{1/4}$. The empirical variance identity in Stage 4 and the pilot closed fraction exceeding $1/2$ eventually give $E\widehat v^4=O(1)$ by Jensen. The probability that R or $\delta$ exceeds a sufficiently small fixed threshold is $O(1/n)$.

On the complementary event the largest guarded width is at most $w_*+C(\delta+R+n^{-1/2})$, with $w_*=W_c(u_*)$. Indeed use the local inverse in true mass and displacement to form a candidate at mass $q_n+2R$ and displacement $-s(e-\delta-2K R)$. It contains at least k observations and satisfies the ordinary empirical band at $b_L$. The sliding-slice argument in [Stage 2](../../stage2/empirical.md) bounds the minimum fractional width by that candidate's width, which has the asserted bound by local differentiability.

The smallest guarded width is at least $w_*-C'(R+n^{-1/2})$. It has true mass at least $c-R$ for large n and absolute displacement at most $e+KR$ plus its bounded width divided by k. Slide a subinterval of mass $c-R$ with the same mean inside it. The population optimum at this smaller mass and expanded band stays near the original optimum as the perturbations vanish: bounded-width competitors of mass at least $c/2$ lie in a compact region, limiting minimizers are feasible, and interior perturbed competitors given by the local inverse attain widths tending to $w_*$. Uniqueness localizes the minimum. Strict positivity of the inward width derivative forces the optimum in that neighborhood onto the perturbed active edge. Local differentiability in both parameters gives the required lower bound for all sufficiently small perturbations.

Thus on this good event the scaled spread of all guarded widths is bounded by a constant times $\widehat v+n^{1/4}R+n^{-1/4}$, bounded in second mean. On the exceptional event Hölder bounds its expectation by a constant times
$n^{1/4}(nP|Y|^4)^{1/4}O(n^{-3/4})=o(1)$
using the sample range. This proves the needed uniform integrability. The argument assumes exact feasible fits without whole-line exceptions. It establishes neither a finite-sample ordering nor any rate uniform in the law.

**Cost of the guard itself.** Under the same fourth moment we can measure the absolute cost of excluding outward moves, at matched $\gamma$, in the law-informed problem. In the preceding mean calculation replace $\delta$ by $t_0\widehat v/\sqrt n$ and consider the two endpoint actions common and raw. Their width spread on the good event, now multiplied by $\sqrt n$, is bounded by a constant times $\widehat v+\sqrt n R+1$, still bounded in second mean. For the exceptional event use the sharper $E\max_i |Y_i|^4=o(n)$ by truncation as in Corollary 2. Its expected scaled contribution is $\sqrt n\,o(n^{1/4}) O(n^{-3/4})=o(1)$. Hence the compact-path expansion in Theorem 2 gives $\sqrt n\, E(W_n(t_0)-W_n(0))\to A t_0$. Corollary 1 and Theorem 2 now yield

$$
 \sqrt n\{V_{\rm guard}(\gamma)-V_{\rm full}(\gamma)\}
 \longrightarrow A t_0-\int_0^\gamma Q_{F_{\rm full}}(u)\,du>0.
$$

Indeed $F_{\rm full}(A t_0)=\Phi_2(z,t_0;\rho)>\gamma$ and $\gamma<1$. This cost is real for an oracle. It is an upper benchmark for what a data-only method might recover relative to common while respecting joint reliability. To attain any of it requires going beyond the guarded set. The calculation does not establish that the required direction of movement is inferable.
