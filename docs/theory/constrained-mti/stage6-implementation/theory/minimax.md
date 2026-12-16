# The cost of reliable outward selection

[Allowance proof](guard.md) · [Equality case](minimax-uniqueness.md) · [Gaussian calculations](../local/README.md) · [Related work](../prior/README.md)

The first question is how much width a selector must spend above the shortest attainable empirical interval. The second is whether it can spend less by responding to the sample. We keep the count fixed and allow every measurable choice on the fractional MTI profile, including independent randomization. The answer depends on the alternatives against which reliability is required.

**Result.** At a strictly active law, the least first-order cost under the local requirement below is the fitted-correlation threshold $\tau$ in normalized units. A regular multiplier incurs at least this cost already at the base law. Without regularity the lower bound concerns worst local risk. Both statements refer to fixed scientific inputs. They do not exclude finite-sample improvement, adaptation to a restricted library, or lower cost at a single exceptional distribution.

## 1. Setup

Use [the fractional empirical fit](../../stage2/empirical.md), the least qualifying [scan count](../../stage2/scan.md), and the pilot in [the allowance proof](guard.md). The iid base law $P$ is atomless with positive continuous density inside an interval support and $P Y^2<\infty$. Fix $1/2\le c<1$, $1/2<\gamma<1$ and $e>0$ in response units. The finite population optimum $I_*$ is unique, has interior endpoints, mass $c$, displacement $d_*=P(Y\mid I_*)-P Y$ with $|d_*|=e$, and satisfies $sW'_c(u_*)>0$. Here $s=-\mathrm{sign}(d_*)$, $u_*$ is its left probability rank, $W_c(u)=Q(u+c)-Q(u)$ for quantile $Q$ and $w_*=W_c(u_*)$. Put

$$
s_p=\sqrt{c(1-c)},\quad E_1=(1_{I_*}-c)/s_p,\quad
\psi_D=1_{I_*}(Y-PY-d_*)/c-(Y-PY),\quad
v^2=P\psi_D^2,\quad E_2=s\psi_D/v.
$$

In $L^2_0(P)$ with inner product $\langle f,h\rangle=P(fh)$, these two $E_i$ are unit vectors with correlation $\rho=ce/(s_p v)\in(0,1)$ by [Stage 2](../../stage2/joint.md). The scan satisfies $\sqrt n(k/n-c)/s_p\to z$ with $\Phi(z)>\gamma$. Write

$$
A=\frac{s c W'_c(u_*)v}{w_*}>0,\qquad
g(t)=\Phi_2(z,t;\rho),\qquad g(\tau)=\gamma .
$$

Since $g(0)\le1/2<\gamma$ and $g(\infty)=\Phi(z)$, the root is positive and finite. With the closed raw pilot score SD $\widehat v$, write $b_n(t)=(e-\widehat v t/\sqrt n)_+$, $W_n(t)=|H_n(b_n(t))|$. The raw fit uses $t=0$. A procedure chooses $0\le b\le e$ and has effective multiplier and realized cost

$$
T_n=\sqrt n(e-b)/\widehat v,\qquad C_n=C_n(T_n),\qquad
C_n(t)=\frac{\sqrt n}{A}\{W_n(t)-W_n(0)\}\ge0.
$$

All comparisons are against raw on the same observations. Integrals of $C_n$ are differences of expected widths on this scale. The count exists with $1<k<n-1$ eventually. With distinct data the pilot then leaves at least two observations outside, giving strictly positive score variance. Finite initial exceptions are irrelevant to the limits. Theorems concern exact fits. A rule returning any available hull can use a measurable budget witness [from the path construction](../../stage5-implementation/theory/README.md).

Let $\mathcal D$ be a countable dense subset of $L^2_0(P)$ consisting of bounded smooth functions and containing zero. Such sets exist by smooth approximation of continuous compactly supported functions followed by centering and separability. In fact, the proofs need only zero and approximations of every vector in the two-score span. Exhaust $\mathcal D$ by increasing finite sets $D_m$, each containing zero. For fixed $h\in\mathcal D$ use one-observation laws

$$
dP_{n,h}/dP=\exp(h/\sqrt n)/P\exp(h/\sqrt n).
$$

Write $\mathbb P_{n,h}$, $\mathbb E_{n,h}$ for the joint experiment with $n$ iid draws from this law and the same randomization mechanism. Let $J_{n,h}$ indicate at least $c$ population content and absolute population displacement at most $e$ under **that** law. Denote $R_n(h)=\mathbb E_{n,h}J_{n,h}$ and $K_n(h)=\mathbb E_{n,h}C_n$. No change of the supplied $e$, scan count or algorithm by $h$ is allowed. The reference constant $A$ is evaluated at $P$. As a fixed conversion of units it need not be known to the selector.

These perturbations preserve the support, moment conditions and interior density assumptions. Strict activity persists at each fixed $h$ for large $n$. Indeed the density ratio converges uniformly to one, so the quantiles converge in $L^1$ and uniformly on compact interior probability ranges. The window displacements converge uniformly. The nearby active edge exists by strict monotonicity, and its width tends to $w_*$. Compactness of the rank domain, lower semicontinuity at the support edges and uniqueness localize all perturbed minimizers at $u_*$. Locally the quantile derivatives converge uniformly by the positive continuous density, so $sW'_c$ remains strictly positive there. The feasible local minimum is uniquely the active edge. This argument also gives convergence of the corresponding width derivative and score variance by dominated convergence. No uniformity over an unbounded tangent set is needed.

## 2. Limit inequalities for a moving choice

Under the base experiment let $G_nf=\sqrt n(\widehat P_n-P)f$ and $(X_n,Z_n)=(G_nE_1,G_nE_2)$. For fixed bounded $h$ the sample likelihood ratio $L_{n,h}$ satisfies

$$
\log L_{n,h}=G_nh-\|h\|^2/2+o(1),\qquad
\sup_n \mathbb E_{n,0} L_{n,h}^2<\infty.
$$

Both follow by Taylor expansion of the log normalizer at zero. Cauchy–Schwarz gives contiguity. Joint base convergence with $G_nh$ thus transfers by likelihood weighting to the corresponding tilted limit, using truncation of the likelihood for bounded continuous tests.

Uniformly for $0\le t\le M$ for any fixed finite $M$, [the compact expansion and its proof](guard.md) give, writing $I_n(t)=H_n(b_n(t))$,

$$
\begin{aligned}
C_n(t)&=t+o_p(1),\\
\sqrt n\{p_{P_{n,h}}(I_n(t))-c\}/s_p
 &= z-X_n+\langle E_1,h\rangle+o_p(1),\\
\sqrt n\{e+sD_{P_{n,h}}(I_n(t))\}/v
 &= t-Z_n+\langle E_2,h\rangle+o_p(1).
\end{aligned}
$$

The other mean slack tends to $2e$. The local shifts follow by integrating $dP_{n,h}/dP=1+h/\sqrt n+O(n^{-1})$ over the consistent hulls. In the displacement ratio the shift is $P[1_{I_*}(Y-PY-d_*)h]/c-P[Yh]$ before normalization and orientation. The subtraction accounts for the change in the overall mean. No estimate of a tangent or of a population label is used to fit the interval.

If $K_n(0)$ stays bounded along a subsequence then $T_n$ is tight there. Indeed width is nondecreasing in $t$, so $\Pr(T_n>M)\le\Pr(C_n(M)<M/2)+2K_n(0)/M$ at the base law. Tightness transfers to each fixed tilt. More generally the next argument only assumes tightness at the base. Extract a joint subsequential limit of $T_n,X_n,Z_n$ and $\{G_nh:h\in\mathcal D\}$. Tightness in the countable product follows by choosing compact sets for the coordinates with summable tail bounds. The Gaussian coordinates have the isonormal law $G$ with covariance $\langle f,h\rangle$ by the multivariate CLT. Denote the other limit by $T\ge0$. It can be dependent on all Gaussian coordinates. Extend $G$ by mean-square continuity to the closed linear span. Put $X=G E_1$, $Z=G E_2$ and $L_h=\exp(Gh-\|h\|^2/2)$.

Along this same subsequence, for each fixed $h\in\mathcal D$,

$$
\begin{aligned}
\liminf K_n(h)&\ \ge E[L_hT],\\
\limsup R_n(h)&\ \le E[L_h 1\{X-\langle E_1,h\rangle\le z,\ Z-\langle E_2,h\rangle\le T\}].
\end{aligned}\tag{1}
$$

To see this, localize $T_n$ on compacts and then increase $M$. The scaled cost differs from $T_n$ by $o_p(1)$, so lower semicontinuity for nonnegative costs applies. The two slacks converge jointly with the multiplier under the tilted law. The nonnegative quadrant is closed, giving the upper bound on success. A reverse inequality uses strict inequalities. Equality follows when both limiting boundary probabilities vanish. Continuity of the marginal law of $Z$ alone would not exclude $T=Z$ with positive probability.

## 3. Regular multipliers

The derivative
$$
g'(t)=\varphi(t)\Phi\!\left(\frac{z-\rho t}{\sqrt{1-\rho^2}}\right)
$$
is strictly decreasing on $[0,\infty)$, since both factors are positive and decreasing there. This covers every design under these assumptions. In particular, for $\lambda=1/g'(\tau)>0$,

$$
t+\lambda\{\gamma-g(t)\}\ \ge\ \tau
\quad(t\ge0),\qquad\text{with equality only for }t=\tau. \tag{2}
$$

A finite limit $T$ independent of $(X,Z)$ has limiting success $E g(T)$ at zero tilt. If this reaches $\gamma$, then $E T\ge\tau$ and equality requires $T=\tau$ almost surely. This establishes the randomization benchmark without any concave-envelope approximation.

**Regularity statement.** Assume the law of $T_n$ converges weakly to the same finite law under every fixed tilt in $\mathcal D$, including zero. If $\liminf_n R_n(0)\ge\gamma$, then $\liminf_n K_n(0)\ge\tau$. If this latter lower limit is $\tau$, then $T_n\to_p\tau$.

**Proof.** In every extracted joint limit, for bounded continuous $f$, $E[f(T)L_h]=E f(T)$ by the regularity condition. Gaussian exponential moments imply $\|L_h-L_{h'}\|_2^2=\exp(\|h\|^2)+\exp(\|h'\|^2)-2\exp(\langle h,h'\rangle)$. Extend the identity to every $h$ in the two-score span. The Laplace transform of the measure induced on $(X,Z)$ by weighting with $f(T)$ is then its Gaussian transform times $E f(T)$. Uniqueness of the Laplace transform gives independence. Apply (1) and (2) on a subsequence realizing the cost lower limit. Equality implies a point mass, and by hypothesis the marginal weak limit is the same for the full sequence. $\square$

The condition concerns the effective multiplier. Marginal convergence just at $P$ does not imply it. No regularity condition of this kind is imposed in the next result.

## 4. Local minimax cost without regularity

**Theorem.** Let $\Pi_n$ be all measurable, possibly randomized choices on $[0,e]$ using the same experiment under all alternatives. Scoring uses $C_n$ and $J_{n,h}$ after fitting. The selector is common to all local alternatives and cannot access the unknown $h$. Write superscript $\pi$ for a choice. Then

$$
\lim_{m\to\infty}\liminf_{n\to\infty}
\inf_{\pi\in\Pi_n}\max_{h\in D_m}
\left[K_n^\pi(h)+\lambda\{\gamma-R_n^\pi(h)\}\right]\ \ge\ \tau . \tag{3}
$$

Consequently, for every sequence of choices with $\liminf_n R_n(h)\ge\gamma$ for each $h\in\mathcal D$,

$$
\lim_{m\to\infty}\liminf_{n\to\infty}
\max_{h\in D_m} K_n(h)\ \ge\ \tau . \tag{4}
$$

The limits in $m$ exist by monotonicity. With the range fallback below, (3) and (4) are sharp under a second moment. The ordinary fitted-correlation choice attains the bounds under the additional moment condition in Section 5.

**Proof of (3).** Suppose the left side is strictly below $\tau$. Choose $B<\tau$, a sequence $n_m\uparrow\infty$ and procedures with penalized risks at most $B$ for all $h\in D_m$ at $n_m$. This is possible by leaving a strict gap between $B$ and the hypothesized value. Since zero is in every set, $K_{n_m}(0)\le B+\lambda(1-\gamma)$. Use the single joint extraction of Section 2. By (1), for each $h\in\mathcal D$,

$$
 E\!\left[L_h\left(T+\lambda\{\gamma-
 1\{X-\langle E_1,h\rangle\le z,\ Z-\langle E_2,h\rangle\le T\}\}\right)\right]\le B. \tag{5}
$$

The same inequality holds for all $h$ in the two-score span. Indeed approximate $h$ by $h_j$ from $\mathcal D$. Likelihoods converge in $L^2$ as in Section 3, so replacing the likelihood in the bounded success term incurs vanishing error. The event uses weak inequalities and its indicator is upper semicontinuous in $h$. Reverse Fatou gives the required upper bound on the success term. For costs, first replace $T$ by $T\wedge M$, use likelihood convergence and then monotone convergence. These steps only concern the Gaussian limit. There is no exponential tilt of the observations by an unbounded lognormal score.

Write $a_1=E_1$, $a_2=(E_2-\rho E_1)/\sqrt{1-\rho^2}$, $h=\theta_1 a_1+\theta_2 a_2$, $Y_G=(G a_1,G a_2)$. Weighting by $L_h$ makes $Y_G=\theta+\xi$ with $\xi\sim N_2(0,I)$. The conditional distribution $K(dt\mid Y_G)$ of $T$ is unchanged, since the likelihood depends on $Y_G$ alone. Thus one and the same kernel meets (5) for every $\theta\in\mathbb R^2$. In this experiment the success indicator is

$$
 H(t,\xi)=1\{\xi_1\le z,\ \rho\xi_1+\sqrt{1-\rho^2}\xi_2\le t\}.
$$

The rule observes $Y_G$ and has no direct access to $\xi$. Any other randomness, including dependence on scores orthogonal to this span in the original experiment, has already been integrated into the kernel.

Average (5) over independent $\theta\sim N_2(0,a^2I)$ for $a>0$. This use of a continuous prior occurs **after** establishing all shift inequalities in a common limit. It requires no approximation of a continuous prior by a discrete one in total variation. The conditional law of $\xi$ given $Y_G$ is

$$
N_2\left(\frac{Y_G}{1+a^2},\frac{a^2}{1+a^2}I\right).
$$

Its expected total variation distance from $N_2(0,I)$ tends to zero. For example, write $Y_G=\sqrt{1+a^2}\,U$ for standard bivariate $U$ and use convergence of normal densities in $L^1$ for fixed $U$, followed by dominated convergence. Given $Y_G$, the kernel draw is independent of $\xi$. Thus average success is at most $E g(T)+o(1)$ uniformly over kernels, even if individual actions concentrate on unusual thresholds. The integrated expected cost is finite by (5). Applying (2) to this mixture shows $B\ge E[T+\lambda\{\gamma-g(T)\}]-o(1)\ge\tau-o(1)$, a contradiction.

For (4) the maximum shortfall over each fixed finite $D_m$ has positive part tending to zero. Bound the maximum in (3) by the maximum cost plus $\lambda$ times that positive part. Take $n$ first and then $m$. $\square$

This proof uses only the first two scores in the final Gaussian experiment. The action loss depends on the error and a moving threshold. A general estimation theorem for a symmetric loss in parameter error does not by itself establish (3).

## 5. Attainment and scope

Take $\widehat\tau=t(\widehat\rho)$ from [Stage 2, Theorem 2](../../stage2/joint.md), with multiplier bounded by $t_0=\Phi^{-1}(\gamma/\Phi(z))$. For the **range fallback**, set the multiplier to zero instead when the range exceeds $K e\sqrt n$, with any fixed $0<K<\infty$. The fallback uses the raw fit and preserves the count. It is a theoretical option to control expectations under weak moments. For a fixed law with finite second moment its probability vanishes since $n P(|Y|>K e\sqrt n/2)=o(1)$.

Under each fixed bounded tilt, contiguity and pilot consistency give $T_n\to_p\tau$ with either rule. Clipping at zero allowance has probability tending to zero. Under the tilted limit the two centered errors in (1) have the original bivariate normal law, with no mass on the boundary at constant $\tau$. Hence $R_n(h)\to\gamma$ and $C_n\to_p\tau$. [The uniform integrability argument in Section 3 of the allowance proof](guard.md) applies under $P|Y|^{5/2}<\infty$ for the ordinary rule, or under a second moment for the version with range fallback. Thus $K_n(h)\to\tau$ under the respective assumptions. Convergence is simultaneous on every fixed finite set, proving sharpness, including in (3) with the inner liminf replaced by limsup. These are statements about exact fits. An approximation error rare enough for probability limits still needs separate expectation control.

The same reasoning gives a local reliability–width frontier **at the unchanged count**. For a required reliability $r$ with $g(0)<r<\Phi(z)$ replace $\gamma$ in the loss and reliability requirement by $r$, $\tau$ by $g^{-1}(r)$ and $\lambda$ by the corresponding reciprocal derivative. Keep $z$ fixed. If $r\le1/2$, use zero when the fitted root would be negative. Use an upper cap $\Phi^{-1}(r/\Phi(z))$ when $r>g(0)$, which is positive since $g(0)\ge\Phi(z)/2$. For $r\le g(0)$ raw is optimal at zero incremental cost. For $r\ge\Phi(z)$ no bounded local cost is possible, by the lower bounds as $r'\uparrow\Phi(z)$. This last statement concerns expected incremental cost on the stated scale.

At $r=\gamma$, in original units the best attainable leading cost above raw is $A\tau/\sqrt n$ in this local sense. The common adjustment spends $A t_0/\sqrt n$ under the attainment conditions for a bounded multiplier. A law-informed oracle can do better because it can condition on success. For example, in the Gaussian experiment at the single known shift zero, choose $t=Z$ on $\{X\le z,\ 0<Z\le\tau\}$ and zero elsewhere. With closed success this gives probability $\gamma$ at cost strictly below $\tau$. Adding any small positive buffer on the selected set avoids a tie and preserves a strict cost advantage. This rule treats the observation as the error. It cannot guarantee the same risk across unknown shifts. A fixed pair of named laws, or knowledge of a moment varying under these tilts, can also violate the information assumptions of (3).

**Equality under local control.** The [separate uniqueness proof](minimax-uniqueness.md) shows more if, for every fixed tangent, reliability has lower limit at least $\gamma$ and expected cost has **upper** limit at most $\tau$. Then $T_n\to_p\tau$ at the base and at each fixed tilt. Equality merely in the iterated lower limit of (4) is weaker and does not imply this conclusion.

## 6. A pointwise counterexample

A stronger claim replacing local reliability by reliability separately for each fixed population would be false. Fix in advance a reference distribution $P_0$ satisfying strict activity and $P_0|Y|^{5/2}<\infty$ with its associated score $E_2$ and root $\tau$. The example is intentionally anchored to that numerical distribution. It is a mathematical stress test, outside the equivariant policy study.

When $\|\widehat F_n-F_0\|_\infty\le n^{-1/4}$ use the budget at multiplier
$$
 T_n^{\rm anchor}=(Z_n+d)1\{-d<Z_n\le\tau\},
 \qquad Z_n=n^{-1/2}\sum_i E_2(Y_i).
$$
Here $d>0$ is a small fixed buffer. Extend the reference score measurably outside its support if needed. Elsewhere use the ordinary fitted-correlation multiplier. This is a sample-only rule once the reference is specified. Its multiplier stays bounded. The Dvoretzky–Kiefer–Wolfowitz inequality at $P_0$ gives selection of the anchored branch with probability tending to one. The same holds under each fixed contiguous tilt of $P_0$. Under every other fixed distribution the empirical CDF is eventually separated from $F_0$ almost surely, so the fitted-correlation rule governs pointwise reliability there.

At $P_0$ the anchored branch tends to $(Z+d)1\{-d<Z\le\tau\}$. Discontinuities of this function have probability zero. The limiting mean inequality passes precisely for $Z\le\tau$ up to null sets. The buffer ensures a zero boundary probability, so success tends to $\gamma$. Its normalized expected incremental width tends to
$$
 \int_{-d}^{\tau}(u+d)\varphi(u)\,du < \tau
$$
for small enough $d$ by Section 5's compact uniform integrability and continuity at $d=0$. However, under a tilt with $\langle E_2,h\rangle<-d$, the observed second score has limit $Z+\langle E_2,h\rangle$ with $Z$ the true centered error. Any positive error exceeds the chosen threshold, even on the branch paying positive cost. Reliability therefore tends to $g(0)<\gamma$. Such a direction exists by density. The [Gaussian table](../local/README.md) evaluates this construction for $d=1/8$. Pointwise lower bounds need an extra premise such as the regularity in Section 3.

## 7. Methodological references

The likelihood argument follows the local experiment framework in A. W. van der Vaart (1998), [Asymptotic Statistics](https://doi.org/10.1017/CBO9780511802256), chapters 6–9 and 25. The [review of Le Cam's work](https://research.vu.nl/ws/files/2413633/219785.pdf), Theorems 4.1–4.2, distinguishes the local minimax and regularity routes. The specific transfers above are proved directly, including the closed-event direction, fixed numerical allowance and expected-width normalization. See the [literature audit](../prior/README.md) for related work.
