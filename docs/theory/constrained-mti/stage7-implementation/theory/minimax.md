# A sharp local limit on joint reliability

The zero-displacement fit maximizes the limiting worst-case probability of satisfying both requirements near mean preservation. Here the worst case ranges over successively richer finite families of local perturbations. The comparison covers selection using the same data, including randomized rules. A count restriction is essential. Without a restriction on what the procedure can return, the whole real line always succeeds.

## 1. Experiment and result

Let $P$ be an atomless law on the line with $PY^2<\infty$. Write $F,Q,\mu$ for its distribution function, quantile and mean. For any law $G$, put $p_G(I)=G(I)$ and $D_G(I)=G(Y1_I)/p_G(I)-GY$ for an interval of positive mass. A procedure succeeds under $G$ if its returned interval has $p_G(I)\ge c$ and $|D_G(I)|\le e_n$. A missing or invalid return fails. Every probability includes the procedure's own randomization.

Fix $0<c<1$. Write $s_p^2=c(1-c)$ and take deterministic integer counts with
$$
 z_n=\sqrt n(k/n-c)/s_p\longrightarrow z\in\mathbb R .
$$
The [simultaneous scan](../../stage2/scan.md) in this project gives such a sequence for $1/2\le c<1$ with $\Phi(z)>\gamma$, where $\gamma$ is the required success probability. The proof only uses the count limit. The exact finite-sample content protection of the scan is a separate result for hulls containing **at least** $k$ observations.

Let $I_0$ be the mean-preserving interval (MPI) of mass $c$. It is unique up to $P$-null sets. Indeed,
$$
 d_c(u)=c^{-1}\int_u^{u+c}Q(v)\,dv-\mu
$$
is continuous and strictly increasing on $[0,1-c]$, with strictly opposite endpoint signs. Strict increase follows from atomlessness, which precludes a flat quantile segment. Thus $d_c$ has a unique interior zero $u_0$. In uniform probability coordinates the MPI is the segment $[u_0,u_0+c]$. This characterization permits support gaps.

Define
$$
 E_1=(1_{I_0}-c)/s_p,\qquad
 \psi=(Y-\mu)(1_{I_0}/c-1),\qquad v^2=P\psi^2,\qquad E_2=\psi/v.
$$
The factor multiplying $Y-\mu$ is nonzero both inside and outside $I_0$, so $v>0$. Both scores are centered. Their covariance vanishes because $P[(Y-\mu)1_{I_0}]=0$. Thus $E_1,E_2$ are orthonormal in $L^2_0(P)$. The deterministic scientific tolerance $e_n\ge0$ satisfies $r_n=\sqrt n e_n/v\to r\in[0,\infty)$. The ratio is for analysis. The same numerical $e_n$ is supplied under every alternative.

For bounded, centered, smooth $h$ let
$$
 dP_{n,h}/dP=\exp(h/\sqrt n)/P\exp(h/\sqrt n).
$$
Use $n$ iid observations from $P_{n,h}$. Denote the resulting expectation by $\mathbb E_{n,h}$ and the success indicator, evaluated using both the retained and overall means of $P_{n,h}$, by $J_{n,h}$. Let $D_m$ be increasing finite sets containing zero whose union is dense in $L^2_0(P)$ and consists of such functions. They exist by smooth approximation and centering. It suffices that the closure contain all multiples of $E_2$. The model must admit the specified paths.

Let $\Pi_n$ consist of all measurable choices among the shortest closed hulls $H_x(b)$ of [fractional empirical slices](../../stage2/empirical.md) of weight $k$ with absolute fractional displacement at most $b$, $0\le b\le e_n$. Break width ties to the left. Randomization is allowed, with a common conditional law given the data. The rule may know the finite list under comparison but has no access to the identity of the generating law. Write
$$
 V_{n,m}=\sup_{\pi\in\Pi_n}\min_{h\in D_m}\mathbb E_{n,h}J_{n,h}(\pi).
$$

**Theorem.** For the full profile,
$$
 \lim_{m\to\infty}\limsup_{n\to\infty} V_{n,m}
 =\lim_{m\to\infty}\liminf_{n\to\infty} V_{n,m}
 =M(r):=\Phi(z)\{2\Phi(r)-1\}.
$$
The single rule $H_x(0)$ attains $M(r)$ along each fixed local alternative. For the upper bound one can permit arbitrary interval rules, even with extended endpoints, provided their empirical counts $N_n$ obey
$$
 \sup_{\pi\in\Pi_n}\Pr_{n,0}\{N_n(\pi)>k+\epsilon\sqrt n\}
 \longrightarrow 0\qquad\text{for each }\epsilon>0 .
$$
Set $N_n=0$ on failure to return. The full profile obeys $k\le N_n\le k+1$ almost surely. A deterministic cap $k+o(\sqrt n)$ or the corresponding stochastic bound for any single sequence suffices for the upper bound. When taking a supremum across a class the cap must hold uniformly as displayed. A condition imposed only asymptotically on each separate sequence would allow arbitrarily large exceptions at the particular $n$ being optimized.

## 2. Localization and the two score errors

Write $\widehat P_n$ for the empirical law, $\mathbb G_n=\sqrt n(\widehat P_n-P)$, $X_n=\mathbb G_n E_1$, $Z_n=\mathbb G_n E_2$ and
$$
 \alpha_h=P(E_1h),\qquad \beta_h=P(E_2h).
$$
All probability approximations below hold under the base experiment and under each fixed finite set of alternatives. For a feasible empirical slice let $\delta_n$ denote its signed fractional mean minus the full sample mean. Uniformly over **all** such slices at budgets through $e_n$ and their hulls $I$,
$$
 \begin{aligned}
 \frac{\sqrt n}{s_p}\{p_{P_{n,h}}(I)-c\}
    &= z_n-X_n+\alpha_h+o_p(1),\\
 \frac{\sqrt n}{v}D_{P_{n,h}}(I)
    &= A_n-Z_n+\beta_h+o_p(1),\qquad
       A_n=\sqrt n\,\delta_n/v,\quad |A_n|\le r_n .
 \end{aligned} \tag{M1}
$$

**Proof.** First, for weights $w=1,Y$, $\sup_I|\mathbb G_n(w1_I)|=O_p(1)$. To see this, symmetrize with independent random signs. Conditional on the sorted sample, each interval sum is a difference of two signed partial sums. The $L^2$ maximal inequality for these sums gives an expectation bound by a constant times $(Pw^2)^{1/2}$ after normalization. The same bound for weights restricted to small fixed probability neighborhoods of the MPI endpoints tends to zero as these neighborhoods shrink. Consequently whenever both endpoint probability ranks converge to the MPI ranks, $\mathbb G_n(w1_I)$ can be replaced by $\mathbb G_n(w1_{I_0})$ up to $o_p(1)$, uniformly over the localizing collection. This argument can be made on the uniform scale using $Y=Q(U)$ with $U$ uniform, so it does not require density regularity.

The profile hull count is $k$ or $k+1$. Its closed empirical displacement $\widehat D_n$ differs from the fractional one by at most the sample range divided by $k$. Since $nP(|Y|>\epsilon\sqrt n)\to0$, this difference is $o_p(n^{-1/2})$. Hence $p_P(I)\to c$ and $D_P(I)\to0$ uniformly in probability by the preceding empirical bounds. Any interval with probability ranks $l,u$ has mass $u-l$ and retained mean $(u-l)^{-1}\int_l^u Q$. Compactness and uniqueness of the zero of $d_c$ force $(l,u)\to(u_0,u_0+c)$ for all these intervals.

For **any** such localizing collection, let $m_P(I)=\mu+D_P(I)$. The exact identity
$$
 \sqrt n\{\widehat D_n(I)-D_P(I)\}
 =\frac{\mathbb G_n[(Y-m_P(I))1_I]}{\widehat P_n(I)}
   -\mathbb G_n Y
$$
reduces to $vZ_n+o_p(1)$. Also $\mathbb G_n1_I=s_pX_n+o_p(1)$. Expanding the bounded density ratio as $1+h/\sqrt n+O(n^{-1})$ uniformly in its argument gives
$$
 \begin{aligned}
 \sqrt n\{p_{P_{n,h}}(I)-p_P(I)\}&=s_p\alpha_h+o_p(1),\\
 \sqrt n\{D_{P_{n,h}}(I)-D_P(I)\}&=v\beta_h+o_p(1).
 \end{aligned} \tag{M2}
$$
In the second line the coefficient before localization is
$P[(Y-m_P(I))1_I h]/p_P(I)-P[(Y-\mu)h]$.
The last term accounts for the change in the overall mean. The remainder in the ratio expansion is uniform for $p_P(I)$ bounded below since $P|Y|<\infty$. Substitution and the count and fractional-mean bounds yield (M1).

For completeness the sample likelihood ratio $L_{n,h}$ relative to $P^n$ satisfies
$$
 \log L_{n,h}=\mathbb G_n h-\tfrac12 Ph^2+O(n^{-1/2}),
 \qquad \mathbb E_{n,0}L_{n,h}^2\to\exp(Ph^2).
$$
These follow by expanding $P\exp(th/\sqrt n)$ at $t=1,2$. The second moment transfers vanishing error probabilities to each fixed alternative by Cauchy–Schwarz. The joint central limit theorem and likelihood weighting shift $(X_n,Z_n)$ to a Gaussian limit with mean $(\alpha_h,\beta_h)$ and covariance the identity. Indeed the exponential weight translates a joint centered Gaussian by its covariance with the log likelihood, and the second moment justifies truncating unbounded weights. $\square$

**Attainment.** The moving fractional average is continuous and spans the sample mean, so the zero fit exists and $A_n=0$ there. Both limiting boundaries have probability zero, including the singleton displacement event when $r=0$. Equation (M1) gives limiting success $M(r)$ under each fixed $h$ and hence for each finite minimum. No conclusion about independence of a general $A_n$ and the two scores was used.

## 3. Upper bound by a finite testing problem

The key observation is that sufficiently separated changes in population displacement require different successful intervals on the very same data. This gives a direct finite-family proof without a regularity assumption on the selected allowance.

**Step 1. Disjoint requirements.** Fix $K\ge2$ bounded centered smooth functions $h_1,\ldots,h_K$ with
$$
 \min_{i\ne j}|\beta_{h_i}-\beta_{h_j}|>2r .
$$
Write $\alpha_*=\max_j\alpha_{h_j}$. Evaluate all $K$ indicators at the same input and the same randomized output under the base law. Except on a set with probability tending to zero, a successful interval for any member has $p_P(I)=c+o_p(1)$ and $D_P(I)=o_p(1)$ on the success event. More precisely, the probability of any success together with a violation of either approximation by any fixed positive amount tends to zero, uniformly over the rules in the theorem.

Indeed $p_P(I)\ge c-O(n^{-1/2})$ on such a success by the bounded density ratios. The count cap and uniform empirical bound give the reverse inequality up to $o_p(1)$. The uniform ratio expansion at masses at least $c/2$ gives $|D_P(I)|\le e_n+O(n^{-1/2})$. Localization in probability ranks and (M2) now hold on the union of success events. No consistency of the returned interval on failures is needed.

Two simultaneous successes for distinct laws would force the difference between their population displacements, scaled by $\sqrt n/v$, to be at most $2r_n$. By (M2) the corresponding absolute difference is $|\beta_{h_i}-\beta_{h_j}|+o_p(1)$. Thus the chance of two or more successes vanishes. Also any success for $h_j$ requires
$$
 X_n\le z_n +\frac{(N_n-k)_+}{s_p\sqrt n}+\alpha_{h_j}+o_p(1)
$$
by the localized empirical mass expansion and (M2). This is a necessary condition even if the interval uses fewer than $k$ sample points. In particular, for each $\epsilon>0$ the probability of any success with $X_n>z+\alpha_*+\epsilon$ tends to zero uniformly.

**Step 2. Pay for identifying the law.** Let $G$ denote the centered Gaussian linear process on the finitely many functions in use, with covariance $P(fg)$ for centered $f,g$. Write $X=G(E_1)$ and $L_h=\exp\{G(h)-Ph^2/2\}$. Averaging success over a uniform prior on the $K$ laws and changing measure to the base gives
$$
 \begin{aligned}
 \limsup_n\sup_{\pi\in\Pi_n}\min_{1\le j\le K}
       \mathbb E_{n,h_j}J_{n,h_j}(\pi)
 &\le \limsup_n\sup_{\pi\in\Pi_n}
    \mathbb E_{n,0}\frac1K\sum_j L_{n,h_j}J_{n,h_j}(\pi)\\
 &\le \frac1K E\!\left[1\{X\le z+\alpha_*\}\max_j L_{h_j}\right].
 \end{aligned} \tag{M3}
$$
For the last inequality, outside the exceptional events in Step 1 at most one summand is positive, and none is positive above the enlarged mass threshold. The expected contribution of exceptional events tends uniformly to zero by the bounded second moments. Joint Gaussian convergence of the scores and log likelihoods gives the limit with the enlarged threshold. Then let $\epsilon\downarrow0$ using continuity of the marginal law of $X$. This bound accommodates a rule placing positive probability exactly on a success boundary in the limit. It only uses strict separation between the requirements for **different** laws.

**Step 3. A grid with known classification probability.** Fix $d>2r$ and put $t_j=d(j-(K+1)/2)$ for $1\le j\le K$. Approximate each $t_j E_2$ in $L^2(P)$ by a sequence $h_{j,l}$ from $\bigcup_m D_m$. Then $\alpha_{h_{j,l}}\to0$, $\beta_{h_{j,l}}\to t_j$. For each sufficiently large fixed $l$ the grid is separated and all its functions belong to some finite $D_m$. Formula (M3) bounds the limiting value for every larger $m$. Thus one may first take the $n$ upper limit, then the $m$ limit, and then approximate the grid arbitrarily closely. Gaussian likelihoods vary continuously in $L^2$ since $E(L_f L_g)=\exp(Pfg)$. Consequently the expected maximum converges, and the indicator threshold has a null boundary. This approximation takes place in the Gaussian experiment. The original law need not possess exponential moments of $E_2$.

Write $Z=G(E_2)$, independent of $X$. With $\phi$ the standard normal density, the resulting upper bound is
$$
 \begin{aligned}
 \frac{\Phi(z)}{K}E\max_{1\le j\le K}
       \exp(t_jZ-t_j^2/2)
 &=\frac{\Phi(z)}{K}\int_{\mathbb R}\max_j\phi(y-t_j)\,dy\\
 &=\Phi(z)\{1-2(1-1/K)\Phi(-d/2)\}.
 \end{aligned} \tag{M4}
$$
The largest density is the one whose center is nearest to $y$. Each interior center contributes $2\Phi(d/2)-1$ to the integral and each extreme center contributes $\Phi(d/2)$. Send $K\to\infty$ and $d\downarrow2r$ **after** the preceding limits. This yields $M(r)$, also for $r=0$, and proves the upper bound. Together with attainment it gives the theorem. $\square$

## 4. A finite family where individual feasibility is insufficient

The [oracle theorem](oracle.md) assumes additional endpoint regularity and a nonzero derivative of population width with respect to the starting probability at the MPI. Under those conditions it gives, at every fixed local alternative, the limiting probability of some successful profile choice as
$$
 O(r)=\Phi(z)\{\Phi(r)+\Phi(2r)-1\}.
$$
If $M(r)<\gamma<O(r)$, choose $K$ large and $d>2r$ close enough to $2r$ that (M4) is strictly below $\gamma$. Choose the smooth approximations in Step 3 sufficiently close to retain this strict inequality in (M3). These are now **fixed** tangent functions. For all sufficiently large $n$ every one of the $K$ laws individually has profile capacity greater than $\gamma$, yet no common rule on the profile reaches $\gamma$ on all of them. The upper bound also holds for the specified larger classes subject to the count cap. The laws vary with $n$ and the proof gives no threshold sample size.

A simple choice dispenses with the approximation of (M3) if the smooth paths can be selected freely. Take a bounded smooth centered unit function $g$ orthogonal to $E_1$ with $P(gE_2)>2r/d$. To construct it, approximate $E_2$ by bounded smooth centered functions. Subtract from each a multiple of a fixed bounded smooth centered function having nonzero inner product with $E_1$ to enforce exact orthogonality. Such a function exists by density. The multiples tend to zero, so normalization preserves convergence to $E_2$. Set $h_j=t_jg$. The mass shifts vanish and $G(g)$ is standard normal independent of $X$, giving (M4) directly. At $z=2.58754169$ and $r=1.85$, $K=5$ and $d=3.74$ give an upper bound approximately $0.94622$ provided $P(gE_2)>3.70/3.74$. This is a calculation in the limit experiment.

**Interpretation.** For $0<\gamma<\Phi(z)$ the smallest standardized local tolerance attaining the target in this minimax sense is
$$
 r_0=\Phi^{-1}\!\left(\frac{1+\gamma/\Phi(z)}{2}\right).
$$
The [two-sided correction](../../stage2/local.md) already identified this root among convergent scaled fitting allowances. The upper bound here allows arbitrary sample dependence. It does not constrain a rule tailored to one isolated population or to a smaller model that excludes the perturbations. Adding order $\sqrt n$ observations beyond the prescribed count changes the necessary mass inequality. The result supplies no finite-sample joint guarantee and does not address fixed positive tolerances, for which the [strict-activity width problem](../../stage6-implementation/theory/minimax.md) is different.
