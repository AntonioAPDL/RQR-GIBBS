# An enlarged allowance band and its price in expected width

[Local decision bound](minimax.md) · [Reproducible constants](constants.csv) · [Checks](checks.py)

The count protects content after arbitrary selection. Displacement is more delicate. The outward edge defined below attains the target *in the limit* at a strict active optimum. A random outward movement of lower order preserves this limit. It can still change many fitted hulls at a particular n. Sections 2–4 give the local expansion, the expectation argument and a tail example needed to distinguish reliability from expected cost.

## 1. A simultaneous bound without estimating activity

Take iid real observations with fixed atomless law $P$, continuous positive density on the interior of an interval support, $P Y^2<\infty$, $1/2\le c<1$, $1/2<\gamma<1$ and fixed absolute $e>0$. For an interval $I$ write $p(I)=P(I)$, $D(I)=P(Y1_I)/p(I)-\mu$, $\mu=PY$. Require a unique finite shortest interval $I_*$ satisfying $p\ge c$, $|D|\le e$. Its mass is $c$ by sliding a mass-c subinterval with the same average inside any longer feasible interval. Put $w_*=|I_*|$, $d_*=D(I_*)$, $m_*=\mu+d_*$ and define

$$
 \psi_p=1_{I_*}-c,\qquad
 \psi_D=1_{I_*}(Y-m_*)/c-(Y-\mu),\quad
 s_p^2=c(1-c),\quad v^2=P\psi_D^2.
$$

Use the least qualifying [scan count](../../stage2/scan.md) $k$ and $q_n=k/n$. The count exists eventually. All profile claims presume it exists. For distinct data $H_n(b)$ minimizes closed hull width over empirical quantile slices of weight $k$ whose fractionally weighted displacement $\delta$ from the full sample mean satisfies $|\delta|\le b$. Use the inherited left tie convention and grouped simultaneous thresholds. At $k=n$ take the range. For infeasible counts the whole-support fallback is a separate procedure. These are exact fits. A numerical exception cannot be silently discarded.

From the scan limit, $\sqrt n(q_n-c)\to s_p z$ with $z$ the $\gamma$ quantile of $\sqrt{(2c-1)/(2c)}\,N+\chi_3/\sqrt{2c}$ for independent standard normal and chi variables. In particular $\Phi(z)>\gamma$. Define $t(r)$ by $\Phi_2(z,t(r);r)=\gamma$ and $t_0=t(0)=\Phi^{-1}(\gamma/\Phi(z))$. The derivative in the second threshold is positive and the derivative in correlation is the positive bivariate density. Thus $t$ is continuous and decreasing for $0\le r<1$, between $\Phi^{-1}(\gamma)$ and $t_0$.

Use the [Stage 2 pilot](../../stage2/joint.md), replacing the population membership, mass and means in $\psi_D$ by those of the actual closed pilot hull $H_n(e)$ and sample. Denote the empirical score SD with divisor $n$ by $\widehat v$, the pilot retained mean by $\widehat m$, and set

$$
 \widehat\rho=\min(1-1/n,c|\widehat m-\bar Y|/(s_p\widehat v)),
 \quad\widehat\tau=t(\widehat\rho),\quad
 b_n(t)=(e-t\widehat v/\sqrt n)_+,\quad W_n(t)=|H_n(b_n(t))|.
$$

For a zero score SD take $\widehat\rho=0$ and use the raw fit. Pilot consistency and uniform convergence of the first two truncated sample moments over intervals give $\widehat v\to_p v$ and $\widehat\rho\to_p c|d_*|/(s_p v)<1$. For the second moment truncate, use the bounded interval law of large numbers, then control the removed terms by integrability. Indeed $P\psi_p\psi_D=-cd_*$, with residual variance after projection on $\psi_p$ equal to $(1-c)^2\operatorname{Var}(Y\mid I_*)/c+(1-c)\operatorname{Var}(Y\mid I_*^c)>0$. In particular $v>0$. No sign or activity decision enters the prescription.

For any nonnegative sample-dependent $r_n=o_p(1)$, possibly randomized, set

$$
 T_{\rm lo}=(\widehat\tau-r_n)_+,\quad
 L=b_n(t_0 n^{1/4}),\quad U=b_n(t_0),\quad U^*=b_n(T_{\rm lo}).
$$

**Theorem A.** Simultaneously for every $b\in[L,U^*]$, content succeeds with probability at least $\gamma$ at each admissible n. The probability that all these hulls succeed jointly tends to $\Phi(z)$ at slack $|d_*|<e$. At activity $|d_*|=e$ its lower limit is at least $\gamma$. Consequently any measurable selection in the band inherits this asymptotic lower bound. Write $s=-\operatorname{sign}(d_*)$ at activity, $Q$ for the population quantile, $u_*$ for the optimum left rank and $W_c(u)=Q(u+c)-Q(u)$. At strict interior activity, meaning both endpoints are interior and $s W_c'(u_*)>0$, the simultaneous joint probability tends to exactly $\gamma$.

**Proof.** The probability integral transform gives a single event of probability at least $\gamma$ on which every span of k consecutive observations has content at least c. Each reported hull contains such a span, even if one or both outer observations have fractional weights.

The entire band lies in $[L,e]$ with $L\to_p e$. By [Stage 2, Lemmas 1–2](../../stage2/joint.md) all winning hulls localize to $I_*$ and uniformly in these budgets

$$
 \sqrt n(p(H_n(b))-c)=s_p z-G_n\psi_p+o_p(1),\quad
 \sqrt n(D(H_n(b))-\delta_n(b))=-G_n\psi_D+o_p(1),
 \qquad G_n=\sqrt n(P_n-P).
$$

Here $P_n$ is the empirical law. For uniform localization maximize endpoint error over the finitely many winners with witness budgets. Every such random budget tends to e. The empirical interval-process modulus on shrinking endpoint neighborhoods follows by symmetrization, sorting and the maximal inequality for signed partial sums of $1,Y$ restricted to those neighborhoods. Its expectation is bounded by a constant times the square root of the integral of $1+Y^2$ there. The drop from closed to fractional displacement is bounded in absolute value by width divided by k, uniformly $O_p(n^{-1})$. Thus the substitutions need no data split or union bound over knots.

At slack both mean requirements hold uniformly with probability tending to one. The common leading mass term gives the limit $\Phi(z)$. At activity the opposite mean slack tends uniformly to $2e$. Define $E_1=\psi_p/s_p$, $E_2=s\psi_D/v$, $X_n=G_n E_1$, $Z_n=G_n E_2$, $\rho=ce/(s_p v)$ and $\tau=t(\rho)$. The pair $(X_n,Z_n)$ has a standard bivariate normal limit with correlation $\rho$. Uniformly,

$$
 \sqrt n(e+sD(H_n(b)))=
 \sqrt n(e-b)+\sqrt n(b+s\delta_n(b))-v Z_n+o_p(1)
 \ \ge\ \min(\sqrt n e,\widehat v T_{\rm lo})-v Z_n+o_p(1).
$$

Since $T_{\rm lo}\to_p\tau$, requiring $X_n<z-\epsilon$ and $Z_n<\tau-\epsilon$ suffices except on a vanishing event. Let $\epsilon\downarrow0$. This gives $\Phi_2(z,\tau;\rho)=\gamma$. At strict interior activity the outer fit itself attains this probability in the limit by Section 2. The intersection cannot exceed that single probability. At a support edge or stationary contact only the lower bound is asserted. $\square$

At strict interior activity an outer fit with multiplier converging to any fixed $t<\tau$ has limiting success below $\gamma$. This gives sharpness among bands containing such a convergent outer choice. It does not preclude sample-dependent nonconvergent multipliers. There is no universally largest vanishing relaxation $r_n$.

Root calculations must be exact in theory or have $o_p(1)$ error for the limiting equalities. Rounding correlation down and the resulting root up preserves the lower bound when the implemented edge is no farther outward, with the same lower band edge. It need not preserve equality. A fixed numerical error tolerance alone supplies no asymptotic equality proof.

## 2. Compact path and recentering the two slacks

Assume strict interior activity. Let $\mathcal W(p,d)$ be width as a local function of population mass and displacement. A window of probability p starting at rank u has displacement derivative in u equal to its width divided by p. Hence the inverse exists locally and is continuously differentiable, with $\mathcal W_d(c,d_*)=cW'_c(u_*)/w_*$. Put $A=s v\mathcal W_d(c,d_*)>0$.

For any fixed M and all $0\le t\le M$, write $I_n(t)=H_n(b_n(t))$. For bounded mean-zero h put $dP_{n,h}/dP=\exp(h/\sqrt n)/P\exp(h/\sqrt n)$. Subscripts $n,h$ on content and displacement mean evaluation under this population, including its own overall mean. The zero tilt of the population law ($h=0$) gives P. The *scientific* inputs are held numerically fixed.

**Lemma B.** Under the product sample law of $P_{n,h}$, uniformly on the compact t range,

$$
 \begin{aligned}
 \sqrt n\{p_{n,h}(I_n(t))-c\}/s_p &= z-X_n+P(E_1 h)+o_p(1),\\
 \sqrt n\{e+sD_{n,h}(I_n(t))\}/v &= t-Z_n+P(E_2 h)+o_p(1),\\
 \sqrt n\{W_n(t)-W_n(0)\}/A &= t+o_p(1).
 \end{aligned}
$$

The opposite mean slack converges uniformly to $2e$. Each assertion holds over any fixed finite set of such h. At $h=0$ this is the compact expansion underlying [Stage 5, Theorem 2](../../stage5-implementation/theory/guard.md).

**Proof.** Work under P first. Clipping disappears with probability tending to one on compact t ranges. A fractional window with displacement exactly $-s b_n(t)$ exists with probability tending to one simultaneously for all t. Two fixed nearby interior ranks bracket the target by strict monotonicity of the population displacement and convergence of fractional averages. Uniform consistency of those comparison hulls follows by taking the bracketing ranks arbitrarily close to $u_*$. Subtract the uniform expansions of Section 1 for the winning and comparison hulls, respectively. The mass difference is $o_p(n^{-1/2})$ and the displacement difference is $s(b_n(t)+s\delta_n(b_n(t)))+o_p(n^{-1/2})$. Integrate the local width gradient between the two population parameter pairs. The winner is no wider, so
$$
 0\ge (s\mathcal W_d(c,d_*)+o_p(1))(b_n(t)+s\delta_n(b_n(t)))+o_p(n^{-1/2}).
$$
Strict positivity forces uniform fitting slack $o_p(n^{-1/2})$. This gives the second expansion at h zero. Subtract the expansions at t and zero and integrate the same gradient for the third.

For bounded h the product likelihood ratio has bounded second moment since its second moment tends to $\exp(P h^2)$. Cauchy–Schwarz transfers the preceding probability approximations. Uniformly for intervals of mass bounded away from zero the population perturbation gives
$$
 \sqrt n(D_{n,h}(I)-D(I))=
 P\left[\left\{\frac{1_I(Y-\mu-D(I))}{p(I)}-(Y-\mu)\right\}h\right]+O(n^{-1/2}).
$$
This follows from the uniform density-ratio expansion $1+h/\sqrt n+O(n^{-1})$ and the ratio identity. Localization and integrability give the second line including its global-mean term. The mass shift follows directly by integrating the density ratio. The width difference uses no population evaluation. $\square$

For a random threshold, both inequalities hold up to a common vanishing error. When a limiting threshold coincides with a score with positive probability one must retain the weak inequalities for upper bounds. The deterministic limit $t$ has no boundary atom. Under each fixed local alternative the scores centered by $P(E_i h)$ have their original Gaussian limit, by the triangular-array CLT with bounded density ratios. Thus a multiplier converging to t has success tending to $g(t)=\Phi_2(z,t;\rho)$.

**Two relaxations.** The width-based rule uses $R_n=1-W_n(0)/W_n(\widehat\tau)$ and $T_{\rm lo}=\widehat\tau(1-R_n)$. On any of the Section 1 laws both widths converge to the same positive number, so $0\le R_n\le1$ and $R_n=o_p(1)$. Set $R_n=0$ in a degenerate zero-width case. At strict activity Lemma B gives $\sqrt n R_n\to_p A\tau/w_*$. The deterministic comparison uses $R_n=\min(1,a/\sqrt n)$ with a fixed finite nonnegative a, including one frozen by independent screening. Both have the plug-in first-order limit. The lemma gives no second-order expansion for their difference, and neither choice promises finite-sample joint success.

## 3. Expected width under bounded tilts

A probability approximation alone need not control expectation on rare samples. The following argument weakens the fourth-moment condition used in [Stage 5](../../stage5-implementation/theory/guard.md) for bounded multipliers.

**Lemma C.** Under strict interior activity and $P|Y|^{5/2}<\infty$, the variables
$$
 B_n(M)=\sqrt n\{W_n(M)-W_n(0)\}
$$
are uniformly integrable for each fixed $0<M<\infty$ under any finite collection of the bounded local tilts of Section 2. Under only $P Y^2<\infty$ the same holds for $B_n(M)1\{\text{sample range}\le K e\sqrt n\}$ for any finite $K>0$.

**Proof.** Write $m=5/2$ for the first assertion and $m=2$ for the second. In both cases $P|Y|^m<\infty$. Define
$$
 V_n=\sum_{f\in\{1,Y\}}\sup_I |(P_n-P)(f1_I)|+|\bar Y-\mu|,\qquad
 \eta_n=M\widehat v/\sqrt n.
$$
All probabilities and expectations below use the actual tilted row law. The constants may depend on the fixed finite family of tilts. Its individual observation density ratios are bounded and differ from 1 by $O(n^{-1/2})$. These bounds do not require a moment of $Y$ beyond the one stated.

First, $E V_n^2=O(1/n)$ and $E\widehat v^2=O(1)$. For the first use symmetrization at the row law, the squared signed partial-sum inequality of Section 1 and the deterministic $O(n^{-1/2})$ shift to P. For the second use $\widehat v^2\le C P_n Y^2$ by the pilot fraction bounded below and the empirical sum of squares identity.

For every fixed $\epsilon>0$ we need the sharper tail estimate
$$
 \Pr(V_n+\eta_n>\epsilon)=o(n^{1-m}). \tag{1}
$$
The event $\max_i |Y_i|>n$ already has this order by $P|Y|^m<\infty$. Truncate $Y$ to $Y1_{\{|Y|\le n\}}$. The omitted means tend uniformly to zero, and the fourth truncated moment is $o(n^{4-m})$ by dominated convergence after division by $n^{4-m}$. Center a truncated empirical process at the row law. Its supremum over intervals has fourth moment at most
$$
 C n^{-4}\{ n E|f|^4+n^2(E f^2)^2\}
 =o(n^{1-m})+O(n^{-2})
$$
for each retained weight f. Indeed Jensen with an independent sample and exchangeable sign flips reduces the fourth moment to signed interval sums. Sorting and Doob's fourth-moment inequality reduce these sums to the terminal signed sum, whose conditional fourth moment is bounded by $3(\sum_i f_i^2)^2$. This covers the whole line as well. Since $m<3$, Markov's inequality proves (1) for $V_n$. For $\eta_n$, bounding $\widehat v^2$ by the empirical second moment reduces the exceptional probability to that of $\sum_i Y_i^2$ exceeding a constant times $n^2$ on the truncated sample. The expectation of the squared truncated sum divided by $n^4$ has the same bound just displayed. This proves (1).

On $V_n+\eta_n\le\epsilon$ for sufficiently small fixed $\epsilon$,
$$
 0\le B_n(M)\le C(1+\sqrt n V_n+ M\widehat v). \tag{2}
$$
Here are deterministic details for all large n. On intervals of mass bounded below by $c/2$, the empirical displacement using closed membership differs from the population displacement by at most $C_1 V_n$, by the ratio identity. The local inverse $(p,d)\mapsto I$ gives a competitor at mass $q_n+2V_n$ and displacement $-s(e-\eta_n-2C_1V_n)$, both close to the original active pair. It contains at least k observations and its ordinary empirical displacement satisfies the budget $e-\eta_n$. Slide a window of weight k within its retained observations. The first and last averages bracket the closed empirical average, so a fractional window matches it. This gives $W_n(M)\le w_*+C_2(n^{-1/2}+V_n+\eta_n)$ by local differentiability.

The same upper bound applies to $W_n(0)$ by monotonicity. Its true mass differs from c by at most $|q_n-c|+1/n+V_n$, and its absolute displacement is at most $e+C_1 V_n+C_3/n$ by the closed-versus-fractional bound. For small enough $\epsilon$ and large n its endpoints must lie in the local inverse neighborhood. Otherwise take $\epsilon\downarrow0$ and $n\to\infty$ along a contradictory sequence. Bounded widths and mass at least $c/2$ force bounded endpoints, because P is tight. A subsequential limit would be feasible, of width at most $w_*$, contradicting uniqueness. In that neighborhood $\mathcal W$ increases in the inward displacement direction $s$. Thus its value is bounded below by the width at the same true mass and displacement $-s(e+C_1V_n+C_3/n)$. Local boundedness of the gradient gives $W_n(0)\ge w_*-C_4(n^{-1/2}+V_n)$ and proves (2). The right side of (2) has bounded second moments.

On the exceptional event in (1), first take $m=5/2$. When $\max_i |Y_i|\le n$, the spread is at most $2n^{3/2}$ after scaling. Its contribution to expectation is $o(1)$ by (1). Otherwise it contributes at most
$$
 C n^{3/2} P(|Y|1_{\{|Y|>n\}})=o(1).
$$
For $m=2$ with the range condition imposed the scaled spread is at most $K e n$, so (1) again gives $o(1)$. Integrability for the finitely many initial n follows from domination by a fixed multiple of the sample range. This proves both claims. $\square$

**Consequence.** For the ordinary outer rule of Theorem A with $P|Y|^{5/2}<\infty$, including the fitted root itself, the common-to-raw spread dominates the saving, and uniformly over fixed finite collections of local alternatives
$$
 \sqrt n E[W_n(t_0)-W_n(T_{\rm lo})]\longrightarrow A(t_0-\tau),\qquad
 \sqrt n E[W_n(T_{\rm lo})-W_n(0)]\longrightarrow A\tau .
$$
The bounded multipliers and Lemma B give convergence in probability of the integrands after scaling. Lemma C gives the expectation step. No rate follows for the two lower-order relaxations compared with the fitted root beyond $o(n^{-1/2})$ in expected width.

**Range fallback for weak moments.** Set the outer multiplier to zero on samples whose range exceeds $K e\sqrt n$. This returns the raw profile fit. The exceptional probability is $o(1)$ under the second moment by $nP(|Y|>K e\sqrt n/2)\to0$. The rule remains in Theorem A by replacing $r_n$ on this event by $\widehat\tau$. Lemma C now gives the second displayed limit with only finite variance, and the first if the same fallback is applied to the common comparator. This is a device for proving attainability in [the local minimax problem](minimax.md). On finite samples the switch can be frequent and costly in reliability. It is outside the fitted policy comparison.

## 4. Why a second moment alone can fail for the ordinary fitted root

**Counterexample.** Take $P(Y>y)=y^{-\alpha}$ for $y\ge1$, $2<\alpha\le 5/2$, $c=.90,\gamma=.95,e=.10$ in absolute units. The quantile is strictly convex, so width increases strictly with start rank. The extreme displacements are
$$
 d_-=\mu[1-(1-c)^{1-1/\alpha}]/c-\mu,\quad
 d_+=\mu(c^{-1/\alpha}-1),\qquad \mu=\alpha/(\alpha-1).
$$
Here $d_-<-e<0<d_+$ throughout the stated range (use $1-1/\alpha\le .6$). The optimum is unique, interior and strictly active.

Choose $a_-<a_+$ strictly inside $(d_+,d_++e)$ with $a_->e/\Phi^{-1}(\gamma)$. Consider samples with exactly one observation $n a$ in $[n a_-,n a_+]$ and all other observations less than $n a_-$. Their probability is
$$
 n^{1-\alpha}(a_-^{-\alpha}-a_+^{-\alpha})(1-(n a_-)^{-\alpha})^{n-1}.
$$
Conditionally on this event and on the outlier, the ordinary observations are iid truncated below the threshold in the sense that all lie in $[1,n a_-)$. Their joint law is within $o(1)$ in total variation of the original product law for $n-1$ draws since the probability of a single exceedance among them tends to zero. Thus their mean converges to $\mu$, their maximum is $o_p(n)$ and their largest k-slice mean tends to $\mu+d_+$ by quantile integral consistency. The overall sample mean is $\mu+a+o_p(1)$ uniformly in a.

The raw allowance e admits a bounded-width ordinary-data slice with high conditional probability. Choose a fixed interior start with displacement strictly between $a_+-e$ and $d_+$, possible by monotonicity and continuity. Its empirical k-block average has displacement in $(-e,0)$ relative to the contaminated sample mean, uniformly with probability tending to one. Hence the raw winner has bounded width and excludes the outlier, whose distance to every other observation is of order n. Conversely, every zero-displacement slice must include the outlier because even the largest ordinary-data slice average falls short of the full mean by a fixed margin.

In the raw pilot the outlier's score is $-(n a-\bar Y)$, so $\widehat v/\sqrt n\ge a-o_p(1)$. Since $\widehat\tau\ge\Phi^{-1}(\gamma)$, the fitted-root allowance clips to zero with conditional probability tending to one. Its width exceeds the raw width by at least $n a_-/2$ on a conditional event of probability tending to one. Consequently the contribution of these rare samples to the expected **scaled** excess width is bounded below by a positive constant times $n^{5/2-\alpha}$. For $\alpha<5/2$ the expectation diverges. At equality it has a positive excess in the liminf above $A\tau$ because on the complementary event the nonnegative scaled excess still converges in probability to $A\tau$.

All these laws have finite variance. This establishes the boundary for a general guarantee based only on a finite absolute moment of specified order for the ordinary rule. It is not a necessary moment condition for each individual law. The example concerns the fitted-root versus raw width, with no implication that the common-to-fitted-root difference must diverge.

Other exclusions still apply. With nonunique optima, a uniform law at $c=.90,e=.10$ gives limiting simultaneous success $\gamma$ even under slack. If $e_n=o(n^{-1/2})$ near a unique zero-displacement solution, the limiting success of the mean test can be zero. The changing upper-tail sequence in [Stage 4](../../stage4-implementation/theory/mixtures.md) rules out uniform reliability for the whole enlarged band, which still contains common. See [Stage 5, Section 4](../../stage5-implementation/theory/guard.md) for these arguments. Local alternatives in Section 2 above have bounded tangent perturbations and do not subsume those changing laws.

## 5. How much of the oracle gap is recovered?

For the full path the [Stage 5 local frontier](../../stage5-implementation/theory/guard.md) gives the oracle's excess above raw in root-n units as
$$
 B=A\int_0^\tau t\,g'(t)\,dt
   =A\left(\tau\gamma-\int_0^\tau g(t)\,dt\right),\qquad
 g'(t)=\varphi(t)\Phi((z-\rho t)/\sqrt{1-\rho^2}).
$$
This integral counts zero-cost successes automatically. The common action is shortest in the old guard and eventually achieves the target pointwise. The gap between old guard and full oracle therefore has coefficient $At_0-B$. The fraction recovered by replacing common with the fitted root is $A(t_0-\tau)/(At_0-B)$. This compares limits, without claiming that the fitted rule meets the nominal requirement for every sufficiently large n.

For the two primary laws, at $c=.90$, $\gamma=.95$, $e=.10\sigma$, we obtain $z=2.587541689$, $t_0=1.691337462$. The three width columns give coefficients in population SD units, before division by $\sqrt n$.

| Law | $\rho$ | $\tau$ | Old guard minus full oracle | Common minus fitted root | Fitted root minus full oracle | Fraction recovered |
|---|---:|---:|---:|---:|---:|---:|
| LN | .329735 | 1.682446 | 20.1991 | .1290 | 20.0701 | .639% |
| Matched | .312183 | 1.683172 | 38.2499 | .2244 | 38.0254 | .587% |

The bound $t_0-\tau\le t_0-\Phi^{-1}(.95)=.04648$ yields loose upper fractions of 3.340% and 3.341%, rounded up. The coefficients $\sqrt n R_n\to A\tau/w_*$ are 10.31 and 23.60. In the second case dividing the limit by $\sqrt{500}$ would exceed one, impossible for the actual statistic. This is one reason to separate the finite experiment from the local calculation.

**Verification.** From the Stage 6 implementation directory use the following.

    python -B theory/checks.py

The script verifies [constants.csv](constants.csv) and prints checks without overwriting the file. Pass --write to regenerate. It integrates the scan convolution in both orders, brackets each root, checks the bivariate CDF by both conditional-normal integrals and the inherited Owen T calculation, checks the width derivative using the ratio of two numerical differences, and compares direct and dual integrals for the oracle. The four population laws and skewness match follow [the earlier population calculations](../../stage4-implementation/theory/limits.py). The program checks the supporting line at 12 correlations including near-singularity and evaluates 18 reflected deterministic Pareto fixtures at $n=5000$, $k=4555$. Fixtures use central midpoint quantiles with one remote observation to verify the clipping mechanism. They do not estimate probabilities. The quadrature checks measure numerical agreement and do not provide certified interval arithmetic.
