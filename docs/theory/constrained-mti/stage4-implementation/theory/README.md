# Inference after tightening the empirical mean constraint

This note treats the fixed **absolute** allowance. It derives the limit with finitely many bootstrap draws, quantifies how much external variance error the common margin tolerates and gives counterexamples to uniform inference. The [numerical limits](limits.csv), [rare-component calculations](rare.csv) and [Poisson limits](mixtures.csv) use no simulated samples. These are research derivations. No priority or second-order accuracy claim is made.

## Results and scope

| Statement | Scope |
|---|---|
| Count protection for all closed intervals retaining at least k | Finite sample, iid observations, fixed design. Applies to every valid refit regardless of its budget. |
| Centered pilot-score bootstrap with growing B | Same pointwise first-order joint limit as the common multiplier at strict activity. Lower bound at a general active optimum. |
| Fixed B with the specified order statistic and floor | Explicit mixture limit at strict activity. The floor raises asymptotic joint success and has a width cost at root-n scale. |
| Known or consistently estimated global variance | Same first-order limit as common calibration. At strict activity the known-variance scale estimate has a root-n expansion under a second moment. |
| Misspecified variance | A law-specific threshold separates asymptotic success from undercoverage at strict activity. |
| Exact joint reliability at finite n or uniformly over laws | Unsupported. Section 5 gives explicit failures, including a variance-one example for the bootstrap. |

### Assumptions and notation

Fix $1/2\le c<1$, confidence $1/2<\gamma<1$ and allowance $e>0$ before sampling. Unless specified otherwise the law $P$ is fixed. Observations are iid, atomless, with finite second moment and positive continuous density inside an interval support. Put $\mu=PY$, $\sigma^2=\operatorname{Var}(Y)$, $p(I)=P(I)$ and $D(I)=E[Y\mid Y\in I]-\mu$. Assume a unique finite shortest interval $I_*=[a,b]$ with $p(I_*)\ge c$, $|D(I_*)|\le e$. It has mass c. Set $J=1_{I_*}$, $m=E[Y\mid I_*]$, $d=m-\mu$, $S^2=\operatorname{Var}(Y\mid I_*)$, and

$$
\psi_p=J-c,\qquad \psi=J(Y-m)/c-(Y-\mu),\qquad
s_p=\sqrt{c(1-c)},\quad v^2=P\psi^2.
$$

At activity $|d|=e$ write $s=-\operatorname{sign}(d)$. The slack vulnerable to violation is $e+sD$. Activity is **strict** here if both endpoints are interior and $sW_c'(u_*)>0$, where $W_c(u)=Q(u+c)-Q(u)$, $Q=F^{-1}$ denotes the quantile of the CDF F of P and $u_*=F(a)$. At fixed slack $|d|<e$, no orientation is needed in the limit.

Take the least qualifying [scan count](../../stage2/scan.md) k at $(n,c,\gamma)$, using full support when no such count exists. The scan event ensures content for every returned closed interval containing at least k observations. This statement even allows atoms. The stronger asymptotics below use all the assumptions above. Treat abstention as failure, check count after any rounding and require numerical failures to have vanishing probability and valid count fallback. All formulas describe exact mathematical rules or implementations with vanishing error on the relevant asymptotic scales.

The pilot and refit both minimize width over fractional slices of k sorted observations and report their closed hulls. Use allowance e in the pilot. For the refit take $b_n=(e-L_n/\sqrt n)_+$, $L_n\ge0$. The [Stage 2 theorem](../../stage2/joint.md) gives

$$
\sqrt n(k/n-c)\to s_p z,\qquad
z=F_{T_c}^{-1}(\gamma),\quad
T_c=\sqrt{(2c-1)/(2c)}\,Z+\chi_3/\sqrt{2c},
$$

where $Z$ is standard normal independent of the chi variate. Write $\Phi_2(x,y;\rho)$ for a standard bivariate Gaussian CDF with correlation $\rho$. Since $\Phi(z)>\gamma$, define $q=\gamma/\Phi(z)$ and $t_0=\Phi^{-1}(q)$. Both exceed zero, and $1/2<q<1$.

## 1. Transfer to a random margin

Let $G_n=\sqrt n(P_n-P)$. At activity the standardized pair

$$
(X_n,Z_n)=\left(G_n\psi_p/s_p,\ sG_n\psi/v\right)
\Rightarrow (X,Z_D),\qquad \rho=\frac{ce}{s_p v}\in(0,1).
$$

Indeed $P\psi_p\psi=-cd$. The variance of $\psi$ left after linear projection on $\psi_p$ is $(1-c)^2S^2/c+(1-c)\operatorname{Var}(Y\mid I_*^c)>0$. This also proves $v>0$ at slack.

**Proposition 1.** Suppose $L_n=O_p(1)$ and $(X_n,Z_n,L_n)\Rightarrow (X,Z_D,L)$ with $L$ independent of the Gaussian pair, possibly constant. At activity the probability of joint success satisfies

$$
\liminf_n P\{p(H)\ge c,\ |D(H)|\le e\}
\ \ge\ E\Phi_2(z,L/v;\rho).
$$

At strict activity this is equality and a limit. At slack joint success tends to $\Phi(z)$ and only tightness of $L_n$ is required. At smooth positive contact the same limit holds under [Stage 2 Proposition 4](../../stage2/joint.md), which requires interior endpoints, local twice continuous differentiability of Q, $W'_c(u_*)=0$ and exact width minimization.

**Proof.** Since $b_n\to_p e$, [Stage 2 Lemmas 1–2](../../stage2/joint.md) apply. They require no independence of the selected interval and sample. For refit H with fractional empirical shift $\delta_H$, let $\widehat D_H$ be its observed closed displacement. The scaled mass slack is $s_p(z-X_n)+o_p(1)$. To see the exact decomposition of the other slack, put $R_H=\sqrt n(\widehat D_H-D(H))-G_n\psi$. Then

$$
\sqrt n\{e+sD(H)\}=
\min(L_n,e\sqrt n)+\sqrt n(b_n+s\delta_H)
+s\sqrt n(\widehat D_H-\delta_H)-vZ_n-sR_H.
$$

The third term is $o_p(1)$ since the closed hull adds at most one observation and has tight width. The last term is $o_p(1)$ by substitution at consistent endpoints. The second term is nonnegative. At strict activity compare with the consistent slice of tilt $-sb_n$. Between those two fits the leading empirical process terms cancel. In true mass and displacement coordinates the derivative of width in displacement is $\mathcal W_d=cW_c'(u_*)/(b-a)$. Optimality gives $0\ge (s\mathcal W_d+o_p(1))(b_n+s\delta_H)+o_p(n^{-1/2})$, so the second term vanishes in probability. This comparison uses consistency of $b_n$ and holds with the additional bootstrap randomness. The opposite slack tends to $2e$ and clipping has vanishing probability. Joint weak convergence, zero boundary probability and the nonnegative term give the asserted bound and equality. At slack both mean inequalities pass by consistency. At contact $b_n=e+O_p(n^{-1/2})$ is precisely the budget condition of the cited contact result. A consistent ordinary at-least-k pilot and refit with the same adjustments and tie rules agree with the fractional version with probability tending to one by [Stage 2's whole-block argument](../../stage2/comparisons.md).

## 2. Bootstrap of the centered pilot score

Write $\widehat J,\widehat p,\widehat m$ for closed pilot membership, empirical fraction and retained mean. Form $\widehat\psi_i=\widehat J_i(Y_i-\widehat m)/\widehat p-(Y_i-\bar Y)$, orient by $\widehat s=-\operatorname{sign}(\widehat m-\bar Y)$ with either unit sign at zero and center the values $r_i=\widehat s(\widehat\psi_i-P_n\widehat\psi)$. The centering is zero in exact arithmetic. Put $\widehat v^2=n^{-1}\sum r_i^2$. Given the sample, draw n scores iid uniformly with replacement. The root is $\sqrt n\,\bar r^*/\operatorname{SD}^*(r^*)$ with divisor n in the resampled variance, using $+\infty$ when that variance vanishes. Only the scores are resampled.

**Lemma.** Under these assumptions the conditional CDF of the root converges uniformly on the real line in probability to $\Phi$.

**Proof.** By pilot consistency, $\widehat p\to_p c$, $\widehat m\to_p m$ and $\bar Y\to_p\mu$. For any shrinking endpoint neighborhoods the empirical integral of $1+Y^2$ over them vanishes in probability. Indeed first bound by fixed neighborhoods on a high-probability event, apply the LLN and then shrink them by atomlessness and integrability. This controls the symmetric difference of the memberships. The coefficient errors multiply terms bounded in empirical $L^2$ by a tight multiple of $1+|Y|$. Hence $P_n(\widehat\psi-\psi)^2=o_p(1)$ and $\widehat v\to_p v$. At activity $\widehat s=s$ with probability tending to one. At slack the random sign leaves all required variance and magnitude bounds unchanged.

On $\widehat v>0$ write $w_i=r_i/\widehat v$. The maximal leverage
$\eta_n=\max_i |w_i|/\sqrt n=o_p(1)$
since the pilot coefficients are tight and $nP(|Y|>\epsilon\sqrt n)\le\epsilon^{-2}P[Y^2 1_{\{|Y|>\epsilon\sqrt n\}}]\to0$. Conditional on the data the standardized draws have mean zero and variance one. Every subsequence admits a further subsequence on which the leverage vanishes almost surely and $\widehat v>0$ eventually. Along it the conditional Lindeberg condition holds since no draw exceeds $\epsilon\sqrt n$ in magnitude eventually. Thus the scaled conditional sum is asymptotically normal. For the second moment, conditional on the sample,

$$
\operatorname{Var}^*\left(n^{-1}\sum_i (w_i^*)^2\right)
\le n^{-1}P_n w^4\le\eta_n^2.
$$

This triangular-array bound avoids any population fourth moment. The squared resampled mean is $O_{P^*}(1/n)$, so the resampled variance converges conditionally to one. Zero resampled variance has vanishing conditional probability. Slutsky's theorem, continuity of $\Phi$ and the subsequence principle finish the proof.

**Theorem 2.** Take B independent roots conditional on the data, rank $j=\lceil(B+1)q\rceil$ and multiplier $T_{n,B}=\max(t_0,R^*_{(j)})$. Set $L_n=\widehat v T_{n,B}$. The formulas for fixed B require $j\le B$. When $j>B$ the rule always uses an infinite quantile and the resulting zero budget is a different estimator.

1. For deterministic $B_n\to\infty$, $T_{n,B_n}\to_p t_0$. Thus at strict activity joint success tends to $\Phi_2(z,t_0;\rho)>\gamma$.
2. For fixed B, put $U\sim\mathrm{Beta}(j,B+1-j)$ and $T_B=\max(t_0,\Phi^{-1}(U))$. At strict activity the limit is $E\Phi_2(z,T_B;\rho)$, strictly larger than for the common rule. Both expressions remain lower bounds at general activity.
3. In paired fits at strict activity the bootstrap-minus-common width difference, multiplied by $\sqrt n$, converges in law to $s\mathcal W_d v(T_B-t_0)$ for fixed B and in probability to zero for growing B. In finite samples the floored rule can only weakly increase the width at a common pilot, since the feasible set contracts. Population success need not be monotone.

**Proof.** For diverging B, the conditional probabilities at $t_0-\epsilon,t_0+\epsilon$ eventually bracket $j/B$ with positive gaps in probability. Conditional binomial concentration gives the quantile limit. For fixed B, conditional joint convergence to B iid normals follows by products of the conditional CDFs. The limiting CDF is deterministic. Multiplying by an indicator of a rectangle for the original score pair and taking expectations therefore yields joint convergence with independence of the roots from that pair. Apply the order statistic map and the uniform order statistic law. These arguments also imply vanishing probability of an infinite selected root in either regime. Proposition 1 gives both probability claims. Strict inequality for the common rule follows from positivity of $\rho$ and strict increase of $\Phi_2$ in correlation. For the fixed-B increment use $P(T_B>t_0)>0$. Subtract the two strict-activity expansions in Proposition 1. The mass terms and empirical scores cancel, leaving the stated difference by differentiability of width in true mass and displacement. This weak limit need not imply convergence of means.

Two consequences help interpret the experiments. First, with fixed B the asymptotic probability of using the floor is $P(U\le q)$. Even the *formal* unfloored Gaussian order statistic gives $E\Phi_2(z,\Phi^{-1}(U);\rho)\ge\Phi(z)j/(B+1)\ge\gamma$. This identity does not provide an exact finite-sample guarantee for bootstrap roots. Second, the fixed-B excess above the common strict-activity limit is

$$
\int_{t_0}^\infty
\varphi(t)\Phi\left(\frac{z-\rho t}{\sqrt{1-\rho^2}}\right)
\Pr\{U>\Phi(t)\}\,dt .
$$

This follows by integrating the derivative in the second argument and using Tonelli's theorem. A persistent finite-B gain can therefore come from the simulation randomness and the floor itself. No conclusion about second-order improvement follows.

## 3. External variance, drift and information

Put $\beta(c)=2-1/c\ge0$. Squaring the population and pilot scores gives two exact identities

$$
v^2=\sigma^2-\beta(c)S^2,\qquad
\widehat v^2=\widehat\sigma^2-\beta(\widehat p)\widehat S^2.
$$

Indeed the first term of $\psi$ has variance $S^2/c$ and covariance $S^2$ with Y. Apply that argument to the empirical distribution using the actual closed fraction and conditional variance. All sample moments here use their full counts as divisors. Replacing $\widehat p$ by c in the second identity adds $(1/c-1/\widehat p)\widehat S^2$ to $\widehat v^2$. This is $O_p(n^{-1/2})$ because $\widehat p=k/n+O(1/n)$, and is nonnegative whenever $\widehat p\ge c$. Consequently the change in the common **budget** is $O_p(1/n)$. Endpoints can still change discretely.

**Theorem 3.** Let $A_n$ be a nonnegative variance input converging in probability to a finite constant A. Define
$\widetilde v_n=\sqrt{[A_n-\beta(c)\widehat S^2]_+}$,
$\ell(A)=\sqrt{[v^2+A-\sigma^2]_+}$,
and set $L_n=t_0\widetilde v_n$. Then $\widetilde v_n\to_p\ell(A)$ and Proposition 1 applies with $L=t_0\ell(A)$. For $A\ge\sigma^2$ the asymptotic joint lower bound is at least $\gamma$. In particular, with $A=\sigma^2$ it matches the common limit at strict activity. Supplying the global SD directly as the scale gives $L=t_0\sigma$, also valid to first order since $v\le\sigma$.

At strict activity, define $t_\rho$ by $\Phi_2(z,t_\rho;\rho)=\gamma$. Then asymptotic success of at least $\gamma$ is equivalent to

$$
\frac{\sqrt A}{\sigma}\ \ge\
r_{\min}=\sqrt{1-(v/\sigma)^2\{1-(t_\rho/t_0)^2\}} .
$$

**Proof.** Pilot consistency and integrability of $1+Y^2$ give convergence of the first two conditional moments by the endpoint-neighborhood argument of Section 2. Apply the continuous positive-part square root, including at a limiting zero radicand. At strict activity the limit is $\Phi_2(z,t_0\ell(A)/v;\rho)$. Its unique target threshold satisfies $0<t_\rho<t_0$ by strict monotonicity and $\gamma>1/2$. Solving the inequality yields the criterion. Outside strict activity it is only sufficient.

An independent reference of size $m_n\to\infty$ from a fixed law with the same finite variance suffices by the LLN. Neither a rate for $m_n/n$ nor equality of the two means is required for this scale calculation. Pooling requires iid observations from the same law. For a reference of **fixed** size whose variance statistic has law $\mathcal L(A)$ independent of the primary draws, Proposition 1 gives the strict-activity limit $E_A\Phi_2(z,t_0\ell(A)/v;\rho)$. Unbiasedness of A is insufficient. For example, A with mass $1-\epsilon$ at zero and mass $\epsilon$ at $\sigma^2/\epsilon$ has the correct expectation. Its mixture limit is at most $(1-\epsilon)/2+\epsilon$ and can miss the target badly. A variance upper confidence bound with a fixed error probability also needs its own analysis. If the tolerance itself uses an estimated SD, apply [the distinct standardized analysis](../../stage2/standardized.md).

### Why estimating the retained variance can be easier

**Corollary 4.** At strict activity let $\widehat S^2$ be measured on the unadjusted closed pilot. Under just the second-moment assumption,

$$
\begin{aligned}
\sqrt n(\widehat S^2-S^2)
 &= G_n\xi + V_p(s_p z-G_n\psi_p)-V_dG_n\psi+o_p(1),\\
\xi &=J\{(Y-m)^2-S^2\}/c,\\
V_p &= \{(m-a)(b-m)-S^2\}/c,\qquad V_d=a+b-2m .
\end{aligned}
$$

Hence with the true global variance, $\sqrt n(\widetilde v_n-v)= -\beta(c)\sqrt n(\widehat S^2-S^2)/(2v)+o_p(1)$. No fourth moment of the full law is used.

**Proof.** For an interval near $I_*$ let V be its true conditional variance. Use p and displacement as local coordinates, possible since the endpoint densities are positive and $b>a$. Write $dl=-f(a)\,da$ and $dr=f(b)\,db$ for the probability increments at the two ends. Then $dp=dl+dr$, $c\,dD=(a-m)dl+(b-m)dr$ and
$c\,dV=((a-m)^2-S^2)dl+((b-m)^2-S^2)dr$.
Solving gives the displayed derivatives. The pilot converges to finite endpoints and is inside a fixed compact set with probability tending to one. There the first two raw moments restricted to intervals have bounded weights. The interval maximal inequality in [Stage 2 Lemma 2](../../stage2/joint.md) therefore applies to $Y^2$ with this compact truncation. Expanding the empirical variance at the population moments of the same pilot hull gives $\sqrt n(\widehat S^2-V)=G_n\xi+o_p(1)$. The conditional mean derivative cancels under centering. For the remaining change $V-S^2$, apply Proposition 1's unadjusted strict-activity expansions, which give $\sqrt n(p-c)=s_pz-G_n\psi_p+o_p(1)$ and $\sqrt n(D-d)=-G_n\psi+o_p(1)$. The square-root derivative at $v^2>0$ proves the scale result.

In contrast, if $PY^4=\infty$, the empirical global variance typically has substantial tail fluctuations. The expansion isolates the removal of that term. It does not remove the full sample mean from the fit or give a second-order coverage rate. At $c=1/2$, $\beta(c)=0$ and this scale estimate with true input is exactly the global SD.

## 4. Numerical interpretation at fixed laws

The four [pilot laws](../../stage3/pilot/README.md) with $c=.90$, $\gamma=.95$ and $e=.10\sigma$ have strict negative activity. For the exponential this follows from increasing width and $d_c(0)<-e$. For the lognormal with log SD h, including the upper-truncated version, $W_c'$ has the sign of $\log a+\log b+2h^2$, increasing in the start. The [oracle calculation](../../stage2/diagnostic.py) checks this sign is positive at the lowest feasible start and verifies the active equation. The signs and moments are checked numerically. For the fixed confidence and content, $z=2.58754$, $t_0=1.69134$, $q=.954614$. B equal to 399 and 1,999 gives ranks 382 and 1,910. The floor is used with limiting probabilities .45606 and .45391.

| Distribution | Common | Fixed B=399 | Fixed B=1,999 | External SD 10% low | Minimum SD ratio |
|---|---:|---:|---:|---:|---:|
| Lognormal 1.25 | .95084 | .95509 | .95286 | .92774 | .99565 |
| Bounded match | .95077 | .95503 | .95279 | .93058 | .99554 |
| Lognormal .65 | .95107 | .95531 | .95309 | .91688 | .99591 |
| Exponential | .95117 | .95541 | .95318 | .91146 | .99599 |

These are limits as sample size grows at each fixed law. All four external-input procedures with a persistent 10% downward SD error remain below .95 asymptotically. Even a persistent error near half a percent can matter in this design. The criterion concerns a probability limit of the supplied SD and does not bound the finite-sample bias or standard error of an otherwise consistent estimate. At fixed B the limiting mean excess multiplier $E(T_B-t_0)$ is .05128 or .02271, respectively. The width coefficients in [limits.csv](limits.csv) multiply this quantity by $s\mathcal W_d v/\sigma$ and describe the mean of the limiting scaled width difference.

## 5. A sequence of regular laws where pointwise theory fails to be uniform

The following construction makes an unobserved tail consequential on the same scale as the proposed correction. It applies directly to these estimators. See [Stage 1 limits](../../stage1/limits.md) for different impossibility results over broader procedures.

Fix $c=.90$, $\gamma=.95$ and $e=.10$. For constants $\lambda,M,h>0$ and $n>\lambda$, take independent draws from $G_n$, the law of $Y=X/h$ with

$$
X=\begin{cases}
X_0\sim \operatorname{Exp}(1)&\text{with probability }1-\pi_n,\\
1+\Delta_n+\sqrt7(2U-1),\quad U\sim\operatorname{Beta}(3,3)&\text{with probability }\pi_n,
\end{cases}
\qquad
\pi_n=\frac{\lambda}{n},\quad \Delta_n=M\sqrt{\frac n{1-\pi_n}} .
$$

Here $G_n$ in this section denotes a law, distinct from the earlier empirical process. Both components have variance one in X units. Thus $E X=1+\pi_n\Delta_n$ and $\sigma_X^2=1+\lambda M^2$ exactly. For all large n the support is the positive half-line and the density is positive and continuous in its interior. Every individual law has moments of all orders. The second moments are bounded along the sequence but the squared responses are not uniformly integrable.

Suppose $he<-(1-c)\log(1-c)/c$. The exponential optimum in X units is strictly active at $-he$. The mixture also has a unique strictly active optimum for large n. To see this, a mass-c interval lying below the bump requires exponential mass $c/(1-\pi_n)$ and conditional mean at least $1+\pi_n\Delta_n-he$. These values converge to the base targets, so the lowest feasible start is interior by continuity and strict monotonicity, producing a bounded width. Every interval retaining mass c has its left endpoint below a fixed finite quantile bound since $\pi_n\to0$. Reaching the bump would force a diverging width. Below the bump the exponential width increases strictly with rank, so the displayed candidate is the unique optimum. Intervals of larger mass cannot be optimal by the [sliding-window argument](../../stage2/joint.md).

**Proposition 5.** In X units let $v,\rho$ be the displacement SD and correlation at the base exponential optimum with allowance he. With probability tending to $e^{-\lambda}$ there are no bump draws. Conditional on that event the joint success limit is

$$
P_0=E\Phi_2\left(z,\frac{L-\lambda M}{v};\rho\right)
$$

for the following limiting X-unit margins.

| Procedure | L |
|---|---|
| Common or growing-B bootstrap | $t_0v$ |
| Fixed B bootstrap | $T_Bv$ |
| True mixture variance with fitted internal variance | $t_0\sqrt{v^2+\lambda M^2}$ |
| True mixture SD used directly | $t_0\sqrt{1+\lambda M^2}$ |

Consequently the unconditional failure probability has lower limit at least $\exp(-\lambda)(1-P_0)$.

**Proof.** Conditional on no bump, the primary observations in X units are iid exponential. The external input, when used, is the actual mixture variance. Each fitted hull is consistent for the base optimum under this conditioning since its budget converges to he, so with conditional probability tending to one it lies below the bump. For such a hull the mixture mass equals $(1-\pi_n)p_0(H)$ and its displacement in X units equals $D_0(H)-\pi_n\Delta_n$, where subscript zero indicates the population exponential. The scaled mass correction vanishes, whereas $\sqrt n\pi_n\Delta_n\to\lambda M$. Apply the strict-activity limit to the base law and subtract this constant from its scaled lower slack. The Gaussian pair and fixed-B quantile remain independent in the limit under this conditioning. The upper slack converges to $2he$. Multiplication by the no-bump probability proves the bound. There is no assumption about the procedure's performance when the bump is seen.

**Variance-one counterexample.** With $(\lambda,M,h)=(1,2,\sqrt5)$ every $G_n$ has variance one, so the same absolute allowance equals .10 population SD. Since $v\le1$, $P_0\le\Phi(t_0-2)$ for the common and growing-B rules. Hence their failure lower limit is at least $\exp(-1)\Phi(2-t_0)>.228$. For fixed B restrict to the event $T_B=t_0$, independent of the Gaussian pair in the limit. Multiplying the preceding bound by the corresponding floor probability gives a lower bound above .103 for both B values. Direct integration gives the stronger numbers below. This example concerns the data-only rules.

**Known-variance counterexample.** Take $(\lambda,M,h)=(2.92,100,1)$, which has a much larger constant SD, about 170.88. Keep $e=.10$ in absolute units. On no bump, the true-variance refit and the true-SD upper-scale refit both have $L\le t_0\sqrt{1+2.92\cdot100^2}$. The scaled mean shift is 292. As $v\le1$, their Gaussian displacement threshold $(L-292)/v$ is at most $-2.97$. Thus $P_0\le\Phi(-2.97)$, giving $\liminf P(\text{failure})\ge\exp(-2.92)\Phi(2.97)>.0538$. This calculation explicitly accounts for Gaussian sampling variation even conditional on the missing component. It does not establish failure of the known-variance rule when $e=.10\sigma$.

| Sequence and method | Joint limit given no bump | Lower bound on unconditional failure liminf |
|---|---:|---:|
| Variance one, common or growing B | .22519 | .28504 |
| Variance one, B=399 | .24140 | .27907 |
| Variance one, B=1,999 | .23216 | .28247 |
| Variance one, true variance | .97712 | .00842 |
| Large variance, true variance | .00003 | .05393 |

These results do not contradict pointwise validity at any one fixed law. They rule out a uniform claim over the indicated collections of laws. In particular a resampling correction cannot learn the presence of the omitted component from the conditional sample. An external variance can improve the first example and still fail on the second. No general finite-sample repair follows from these calculations.

## 6. Known variance at the standardized design

The [two-sided stress analysis](mixtures.md) derives exact limiting probabilities by conditioning on each fixed number of rare observations and mixing over Poisson weights. It shows failure of the known-variance rule even with variance one and allowance .10, using a low bump and a full-support central law. In the upper-bump example the common rule attains .71191 and the known-variance rule .98853. In the lower-bump example the common rule reaches .97911 while the known-variance rule reaches only .91853. A correct external variance can change which of the two tails is hardest.

## Reproduction

Run `python limits.py` in this directory to compare fresh calculations against all three tables. Use `python limits.py --write` to regenerate. The script reuses the Stage 3 law definitions, independently integrates the conditional variance, verifies the critical external ratio and compares two Gaussian/Beta integrals for the fixed-B mixture. It uses SciPy floating-point quadrature. The rows for the large-variance case with negligible Gaussian tails round to zero in some fields. The elementary one-sided bounds in Section 5 avoid relying on those underflowed entries.
