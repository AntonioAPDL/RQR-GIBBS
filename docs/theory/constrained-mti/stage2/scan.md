# The scan count, posterior threshold and joint error budget

## 1. What is protected

Fix sample size $n$, required content $c$ and confidence $1-\alpha$ before collecting iid real observations. Take $U_i$ iid uniform and $Y_i=Q(U_i)$ using a generalized quantile. Write

$$
M_n(c)=\sup_{0\le t\le 1-c}\sum_i1\{t<U_i\le t+c\},\quad
A_n(k,c)=\Pr\{M_n(c)<k\}.
$$

**Count lemma.** With probability at least $A_n(k,c)$, every closed interval containing at least $k$ sample observations has population content at least $c$. This covers arbitrary data-dependent selection and simultaneous inspection of all allowances at this fixed content and count. Even atoms are permitted for this *content-only* statement.

**Proof.** The inverse image of a closed response interval under $Q$ is an interval of probability length $F(b)-F(a-)$, with immaterial endpoint conventions on the uniform scale. If this length is strictly below $c$ and it contains $k$ latent uniforms, a window of length $c$ captures those uniforms almost surely. The null event that a uniform hits 0 or 1 can be excluded once. This reasoning is simultaneous. Under continuous $F$, every pair of ordered observations has closed content difference equal almost surely to its uniform spacing. Thus the event of universal protection has probability exactly $A_n(k,c)$, since equality of any sample spacing to the fixed $c$ is null. Under the uniform law, selecting a shortest $k$-point span attains that same probability. This proves sharpness for a guarantee using only the final count over unrestricted selectors. It leaves open better counts under additional constraints.

Use the least $k$ with $A_n(k,c)\ge1-\alpha$ and verify the closed count **after** fitting, averaging, rounding and any subsequent adjustment. This gate is sufficient regardless of the fitting objective. A design computed a priori can be reused across replicate samples of this size. If no count qualifies, the range already fails with probability exceeding $\alpha$ under the uniform law, so no always-returning sample-bounded rule provides that distribution-free guarantee. A known entire support, or the real line, is a valid fallback. For a procedure that sometimes abstains, control of the probability of a returned bad interval gives neither the same conditional-on-return bound nor a bound on the probability of nonproduction. Dependence among observations or inspection of multiple content levels requires further analysis. The atom argument does not by itself justify mean inference, the continuous joint asymptotics or the equality of the ordinary and fractional fits.

## 2. An exact forward calculation for $1/2\le c<1$

Set $L=1-c$, $h=n-k+1$. Let $X,Y$ denote the counts in the left and right strips of length $L$ on the unit interval. They have multinomial probabilities $(L,L,1-2L)$ together with the middle count. This section uses $Y$ only for the strip count.

**Identity.** With $S_h=\Pr(X\ge h,Y\ge h)$,

$$
A_n(k,c)=S_h-E[1\{X=h-1\}(Y-h)_+].
$$

Fold the right strip onto the left by subtracting $c$. Conditional on $m=X+Y$, the signs in increasing folded order are independent fair labels. The count outside the moving window starts at $Y$, ends at $X$ and moves up for left labels and down for right labels. It must remain at least $h$. Given $m$ and a possible left count $x\in[h,m-h]$, reflect paths up to the first visit to $h-1$. The reflected paths start at $2(h-1)-(m-x)$ and end at $x$, using $m-h+1$ positive steps. There are $\binom m{h-1}$ such paths, independent of $x$. Summing the subtracted terms over the $m-2h+1$ admissible counts gives precisely the expectation, since at $X=h-1$ the value of $Y-h$ is $m-2h+1$. If $2h>n$, the answer is zero. This recovers the sign sum in [the earlier joint analysis](../MTI_Joint.tex), with a simpler way to evaluate all thresholds.

**Recursion.** Write $R_j=\Pr(X=j,Y\ge j)$, $D_j=\Pr(X=j,Y=j)$, $B_j=\Pr(X=j,Y=j+1)$. Start at $(S_0,R_0,D_0)=(1,c^n,(2c-1)^n)$. For $h=j+1\le\lfloor n/2\rfloor$, set $b=2c-1$. For $b>0$,

$$
\begin{aligned}
 S_h &= S_j-2R_j+D_j,\\
 B_j &= (n-2j)L D_j/(hb),\\
 D_h &= (n-2j)(n-2j-1)L^2D_j/(h^2 b^2),\\
 R_h &= \frac{L}{hc}\{(n-j)(R_j-D_j)-hB_j\},\\
 A_n(n-j,c)&= S_h-h(R_h-R_j+D_j+B_j).
\end{aligned}
$$

The first step removes boundary rows and columns. Multinomial cell ratios give the next two. For the fourth, multiply each probability at $(j,y)$, $y\ge h$, by $L(n-j-y)$ and sum. The answer equals $hbR_h$. In the sum, transferring one right label to the left gives $\sum_{y\ge h} y\Pr(X=j,Y=y)=h(R_h+B_j)$. Rearranging yields the displayed recursion. The same transfer for $y\ge h+1$ gives $hR_h$, yielding the last step. At $c=1/2$, $X+Y=n$ almost surely. Use $B_j=0$, $R_h=\binom nh2^{-n}$ and $D_h=R_h1\{2h=n\}$ throughout this range of $h$.

For rational $c$, [scan_check.py](scan_check.py) stores integer numerators over a common denominator $\mathrm{den}(c)^n$, checking each exact division. Arithmetic operation count is linear for all thresholds, with constant many live integers. Integer bit costs grow with $n$ and the denominator. Neither direct subtraction near $b=0$ nor the forward recurrence is recommended in ordinary floating-point arithmetic. All exact guarantees refer to the supplied rational content and confidence. Use decimal strings for intended decimal inputs.

| $n$ | $c$ | Least $k$ at 95% | $A_n(k-1,c)$ | $A_n(k,c)$ |
|---:|---:|---:|---:|---:|
| 100 | .90 | 98 | .944396 | .983305 |
| 500 | .90 | 467 | .934270 | .955251 |
| 1,000 | .99 | 998 | .934976 | .979062 |
| 2,000 | .95 | 1,925 | .945422 | .958002 |
| 5,000 | .90 | 4,555 | .948483 | .954059 |
| 1,000 | .50 | 545 | .948457 | .956080 |

## 3. What survives asymptotically

The [earlier limit calculation](../stage1/scan_limit.md) checks out. Here is a second derivation without using the Gaussian maximum theorem. Given $m$ folded labels, let $W_i$ be the simple symmetric walk from their signs, $W_0=0$. The starting outside count is $(m-W_m)/2$. Thus

$$
 M_n(c)=n-m/2+\tfrac12\{W_m-2\min_{i\le m}W_i\}.
$$

For $V_m=W_m-2\min W_i$, reflection gives

$$
 \Pr(V_m=v)=2^{-m}(v+1)\left[\binom m{(m+v)/2}-\binom m{(m+v)/2+1}\right]
$$

for nonnegative $v$ of the proper parity up to $m$. Indeed for a minimum $-a$, the terminal value is $v-2a$, $a=0,\ldots,v$. Reflecting at $-a$ and $-a-1$ and taking the difference gives the same bracket for every $a$ (for $a=0$ the first term counts all paths ending at $v$). Hence the law of $V_m$ is the law of $|W_m|$ reweighted for $v>0$ by $(v+1)^2/(m+v+2)$ and at zero by $2/(m+2)$. The CLT, negligible zero term and bounded fourth moments of $W_m/\sqrt m$ give a $\chi_3$ limit for $V_m/\sqrt m$, since weighting a half-normal by its square gives that density. The walk can be sampled independently of $m\sim\mathrm{Bin}(n,2L)$. Conditional convergence of its bounded continuous test-function averages as $m\to\infty$ gives independence from the limiting count fluctuation, setting the ratio to zero if $m=0$. Thus with independent standard normal $Z$ and $R\sim\chi_3$,

$$
 \frac{M_n(c)-nc}{\sqrt{ncL}}\Rightarrow
 \sqrt{\frac{2c-1}{2c}} Z+\frac R{\sqrt{2c}}.
$$

Let $G_c$ be the resulting CDF and $z_c=G_c^{-1}(1-\alpha)$. Continuity and strict increase near this quantile imply $(k_n-nc)/\sqrt{ncL}\to z_c$, since the lattice step vanishes. The limit dominates a single Gaussian window strictly at its target quantile, so $\Phi(z_c)>1-\alpha$. For example, the normalized counts at the first and last windows have a bivariate normal limit with correlation $1-1/c$ (perfect negative correlation at $c=1/2$). Their maximum already yields the strict inequality there. The selected interval's content pass probability tends to $\Phi(z_c)$ only if empirical mass is $k_n/n+o_p(n^{-1/2})$ and selection localizes in probability to one deterministic interval of mass $c$, or under a separate argument. Equicontinuity of the interval empirical process then replaces the fitted indicator by the limiting one. Shortest uniform spans show why arbitrary selection cannot use that higher probability.

## 4. Exact role of the posterior check

For a Dirichlet process with concentration $a>0$ and fixed base $H$, a closed candidate $I$ with $0<H(I)<1$ has posterior first beta shape $N+aH(I)$, total shape $n+a$, where $N$ includes both endpoints. Conditional on the data, $I$ is fixed for this posterior evaluation. Let $B_a(s)=\Pr\{\mathrm{Beta}(s,n+a-s)\ge c\}$. It increases strictly in $s$ by the monotone likelihood ratio (ratio proportional to a positive power of the odds). The posterior check at threshold $\gamma$ passes precisely if $N+aH(I)\ge B_a^{-1}(\gamma)$.

* For $a=1$ and $\gamma=B_1(k)=\Pr(\mathrm{Bin}(n,c)\le k-1)$, the check is equivalent to $N\ge k$. More generally $0<a\le1$ and $\gamma=B_a(k)$ give the same gate. For $a>1$, a count of $k-1$ with $H(I)\ge1/a$ can pass at that cutoff.
* For $a=1$ and arbitrary $\gamma$, only the floor of $B_1^{-1}(\gamma)$ may be ambiguous, with no ambiguity for integer inverse. For fixed $\gamma$ the binomial identity at adjacent integer shapes gives the standardized floor limit $\Phi^{-1}(\gamma)$. Its limiting simultaneous success bound is $G_c(\Phi^{-1}(\gamma))$. This is a sufficient floor for returned intervals, not an actual attainment calculation for the historical ECM menu.
* With $n=100,c=.90$, the exact scan requires 98. The equivalent DP threshold is about .998055, whereas .995 gives an inverse shape about 97.349. Thus some 97-count candidates can pass the historical cutoff. Posterior averaging or changing endpoints requires its own fresh count check. These frequentist implications use only the gate and say nothing about posterior credibility after model selection.

## 5. A sharper charge for joint bounded-support certificates

This is optional for the bounded companion. It does not alter the asymptotic correction for unbounded data.

The nested rule of [the earlier joint analysis](../MTI_Joint.tex) charges the scan failure $s=1-A_n(k,c)$ and then pays for separate left and right rank failures. Only rank failures *on successful scans* need be added. The following bound uses one further scan per possible first crossing and requires no auxiliary randomization.

Let $h=n-k+1$, $0\le H_1\le\cdots\le H_h\le1$ be predetermined upper rank cutoffs for uniform order statistics in one tail. Define $V_j$ as the unnormalized volume of the subset of $[0,1]^j$ whose first $j$ order statistics pass these cutoffs. Then $V_0=1$ and

$$
 V_m=H_m^m-\sum_{j=0}^{m-1}\binom mj V_j(H_m-H_{j+1})^{m-j}.
$$

**Restricted scan bound.** Let $A$ be full scan success and $C$ any failure of this one-sided rank system. Then

$$
 \Pr(A\cap C)\le T=
 \sum_{j=0}^{h-1}\binom nj V_j(1-H_{j+1})^{n-j}
 A_{n-j}\!\left(k,\frac{c}{1-H_{j+1}}\right),
$$

with a zero term when $1-H_{j+1}\le c$.

**Proof.** At first failure $j+1$, precisely $j$ points satisfy the earlier bounds and the remaining points are above $H_{j+1}$. Integrating the same partition on $[0,H_m]^m$ yields the recurrence for $V_m$. On the unit cube it gives the first three factors in each term. Conditional on that failure and on the identities of the $j$ points, the remaining $n-j$ observations are iid uniform on $(H_{j+1},1)$. Full scan success implies success on every $k$-point span of these remaining observations. Rescaling yields the last factor. If the available length is at most $c$, these $n-j\ge k$ uniforms fail almost surely. Dropping all cross-group spans only enlarges the probability. Summing over disjoint first failures proves the result. Reflection handles the right side.

For the inherited nested procedure with known support scaled to $[0,1]$, continuous iid data, $s\le\alpha/2$, fixed directional tests and DKW cost $.2\alpha$, use $t=\min(T,.15\alpha)$ for each direction. The extra per-side budget becomes

$$
 d=\tfrac12(\alpha-s-.2\alpha-2t).
$$

On successful scans, either rank system can fail with total probability at most $2t$. A union bound with the same DKW and directional events as before therefore preserves the joint guarantee. The two directions need no independence. The rank cutoffs of the original rule allocate $.15\alpha/h$ to each rank. For the charge calculation only, round them down on a decimal grid by exact binomial inversion. This only enlarges the crossing event. The new charge is no larger than the original charge with the same rounding, because every extra scan factor is at most one. Holding the other components fixed can therefore only expand the eligible set. Monotonicity of the width optimum follows. A different selected interval may have lower actual content or larger displacement. Design constants and tests must remain fixed, with the same known support and directional validity assumptions. No claim about an unknown support follows.

| $n$ | $c$ | $k$ at .975 | Old rank cost | Restricted cost | Old extra | New extra |
|---:|---:|---:|---:|---:|---:|---:|
| 100 | .90 | 98 | .005424 | .001672 | .006228 | .009981 |
| 200 | .90 | 192 | .003604 | .001381 | .009439 | .011662 |
| 500 | .90 | 469 | .002028 | .000784 | .008575 | .009819 |
| 1,000 | .90 | 927 | .001307 | .000548 | .008452 | .009211 |
| 500 | .95 | 488 | .003058 | .000884 | .005031 | .007205 |
| 1,000 | .99 | 998 | .005383 | .001257 | .004148 | .008274 |

All costs are per direction at $\alpha=.05$. Only the error charges use integer arithmetic. Legacy directional comparisons and beta quantiles inside the numerical pilot use floating point.

**Development pilot.** Rerunning the earlier [nested selector](../methods.py) at the two budgets on the same inputs, 2,000 replicates per cell, seed 951375, $c=.90$, $n=100,200,500$, allowances .025 and .05 on known unit support, Beta(1,5), Beta(2,5) and the [rare mixture](../compare.py), gave weak width improvement in all 36,000 paired fits. For Beta(1,5), $n=100$, allowance .05, mean width fell from .993842 to .630119 (paired MC standard error .001850), with 5 versus 17 observed joint failures. At the sample range the median evidence against excessive negative shift was about 126, between the old and new thresholds of 161 and 100. This explains the isolated large jump. The largest mean saving across the other 17 cells was .015674. More simulations would be required to characterize practical gains. The theorem concerns validity and width monotonicity, not uniformly improved joint success, and the pilot does not establish priority.

## 6. Evidence and scope

Run in this directory with Python 3. The default checks use only the standard library and the independent earlier [scan implementation](../scan.py). They verify 6,027 exact CDF comparisons, including 315 direct folded-path enumerations, 1,148 threshold comparisons, six larger critical pairs through $n=5{,}000$, and 30 exact comparisons of the rank bound with direct joint path enumeration through $n=7$. The optional pilot requires NumPy and SciPy and prints all 18 rows.

    python scan_check.py
    python scan_check.py 500 .90 .95
    python scan_check.py --pilot

The scan problem is classical. [Naus (1965)](https://doi.org/10.1080/01621459.1965.10480810) explicitly treats the large-cluster regime that covers all nontrivial thresholds here. [Di Bucchianico, Einmahl and Mushkudiani (2001)](https://doi.org/10.1214/aos/1013203456) discuss minimum-volume tolerance regions. [Shepp and Slepian (1976)](https://doi.org/10.2307/3212662) study the same Gaussian covariance on the unit interval. [Pitman (1975)](https://doi.org/10.2307/1426125) supplies the Brownian reflection identity underlying the earlier limit proof. [Ferguson (1973)](https://doi.org/10.1214/aos/1176342360) supplies Dirichlet-process conjugacy. The count calculation and the second limit derivation are independent verification of established scan ideas. The restricted-scan charge is a candidate refinement for this procedure. Its priority is unresolved.
