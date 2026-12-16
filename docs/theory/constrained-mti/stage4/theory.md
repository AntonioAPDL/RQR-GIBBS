# How the empirical count limits simultaneous success

Stage 4 preparation. All analytic statements concern the stated action space. No assertion of priority. [Stage 3](../stage3/results/envelope.md) supplies the unrestricted span result. This note adds the count and connects two separate sources of error.

## 1. An exact count-restricted ceiling

Take iid observations from an atomless law with interval support, strictly increasing continuous quantile $Q$ on $(0,1)$ and finite mean $\mu$. Fix $n\ge2$, integer $2\le k\le n$, $0<c<1$, $e\ge0$. Restrict attention to intervals inside the sample range containing at least k observations. They may have endpoints between observations. Success means population mass at least c and absolute conditional mean displacement at most e. Let

$$
B(t)=\int_0^t (Q(w)-\mu)\,dw,\qquad
d(l,v)=\frac{B(v)-B(l)}{v-l},\qquad
[a,b]=\{l\in[0,1-c]: |d(l,l+c)|\le e\}.
$$

Use the continuous extension of B at 0 and 1. Both coordinates of d increase strictly. Thus the admissible starts form a nonempty interval. Write the ordered uniform probability ranks as $U_1,\ldots,U_n$ and $L=U_1,V=U_n$.

**Samplewise criterion.** If $V-L<c$ success is impossible. Otherwise define

$$
D_{\max}=d(\min(V-c,U_{n-k+1}),V),\qquad
D_{\min}=d(L,\max(L+c,U_k)).
$$

Success is attainable exactly when $D_{\max}\ge-e$ and $D_{\min}\le e$.

**Proof.** The largest possible right endpoint is V. Increasing it preserves the count and mass. Once there, the largest permissible left endpoint is the stated minimum. Reverse this argument for the minimum. Both extrema can be joined continuously to the full range by expanding one endpoint. The intervening intervals still satisfy both lower bounds. Continuity gives every displacement between the extremes. This construction can be made measurable by monotone inversion, so a law-informed selector attains the probability of this event. Outside it even randomization cannot help. Restricting both endpoints to observations can destroy the intermediate-value step.

**Probability formula.** Let $H=1-(1-b)^n-(a+c)^n+c^n-n(b-a)c^{n-1}$, the unrestricted span probability. For $v\ge c+a$ define $r(v)=0$ if $d(0,v)\ge-e$, otherwise let it solve $d(r,v)=-e$ on $[0,v-c]$. Define

$$
C(F)=\int_{c+a}^1 n v^{n-1}
 \Pr\{\operatorname{Bin}(n-1,r(v)/v)\ge n-k+1\}\,dv .
$$

For $F^-$ the distribution of $-X$ the **sharp probability ceiling** is

$$
H_k=H-C(F)-C(F^-).
$$

**Proof.** Without the count one can fit a successful interval precisely when $[L,V-c]$ meets $[a,b]$. A successful longer interval contains a mass-c window with the same mean by sliding and continuity. Integration over the extremes gives H. Conditional on $V=v$, the other ranks are distributed as the ordered values of $n-1$ independent uniforms on $[0,v]$. When $v<c+a$ even the rightmost mass-c interval fails on the low side. For $v\ge c+a$, an additional low failure occurs if $U_{n-k+1}<r(v)$. This already implies $L\le v-c$. Also $d(L,v)<-e$ and $d(v-c,v)\ge-e$, so without the count the sample admits success. The conditional event has exactly the binomial probability above. Reflection gives the high-side term using $B^-(t)=B(1-t)$ and left boundary $1-c-b$. The two extra events are disjoint because they require opposite failures of the full range. This proves the formula. In particular the count cost is nonnegative and increases weakly in k. At k=n the expression equals the joint probability of the full range.

For a fixed v the root is needed only up to the point $d(0,v)=-e$ when $a>0$. Inversion uses monotonicity of d, without assuming monotonicity of $B(t)+et$ over its whole domain. Numerically integrate separately on this segment. If $a=0$ the contribution is zero.

## 2. Consequences for the article grid

The [computed table](ceiling.csv) uses the actual 12 laws, population-standardized allowance .10, exact Stage 3 counts at .95 confidence and nine designs. Columns span, with_count and full_range mean H, $H_k$ and the probability of using both extremes. The two cost columns isolate the two sides. The largest 48 versus 96 node quadrature discrepancy was $1.09\times10^{-9}$ or less. Agreement with the earlier forced-range formula was within $4.8\times10^{-11}$. These are numerical checks, not certified integration error bounds.

| Design | H below .95 | $H_k$ below .95 | Full range below .95 |
|---|---:|---:|---:|
| 50, .90 | 10 | 12 | 12 |
| 100, .90 | 2 | 6 | 6 |
| 100, .95 | 8 | 9 | 9 |
| Other six designs | 0 | 0 | 0 |
| Total | 20 | 27 | 27 |

The four additions to Stage 3's 23 exclusions are Gamma(.5), both lognormals and Lomax(3.5) at n=100 and c=.90. In all 81 other cells the sample range already achieves .95 under the specified law. Thus the **classification** at this threshold is the same even for endpoints restricted to observations, by squeezing between the full range and $H_k$. The actual probabilities need not agree. The range can be very costly. This argument gives neither a distribution-free mean guarantee nor a certificate of the fitted MTI's performance. It excludes extrapolating or full-support actions. With unrestricted endpoints a trivial full-line solution changes the question entirely.

[Direct simulation](check.py) at n=100, k=98 and log SD 1.25 used 200,000 independent uniform spacing vectors. Counts of successes were 182,985 for the continuous-endpoint criterion, 182,881 for enumeration of the six observed endpoint pairs, and 177,036 for the full range. Analytic values for the outer two were .914302 and .884264. Reflection reproduced every decision. A first test mistakenly included the unit boundary among the six ranks. It failed the probability check. The corrected generator takes cumulative spacings 1 through 6 out of 7, aggregates 95 spacings into the central gap and checks the expected ranks individually.

## 3. What an external variance can change

For the fixed positive absolute budget and unique mass-c population optimum $I_*$ define $m=E(X\mid I_*)$, $S^2=\operatorname{Var}(X\mid I_*)$, and $\sigma^2=\operatorname{Var}(X)$. At the fixed interval the displacement score is
$\psi=1_{I_*}(X-m)/c-(X-\mu)$.
The first term has variance $S^2/c$ and covariance $S^2$ with X. Thus the [Stage 2 identity](../stage2/joint.md) is

$$
v^2=\operatorname{Var}(\psi)=\sigma^2-(2-1/c)S^2.
$$

**Consequence for implementation.** At $c\ge1/2$ suppose an externally supplied variance $A_n$ converges in probability to $A\ge\sigma^2$ finite. Estimate $S^2$ by the closed pilot conditional variance with divisor equal to its count. Use
$\tilde v=\sqrt{[A_n-(2-1/c)\widehat S^2]_+}$
in the common margin. Under Stage 2 Theorem 2 assumptions, the fixed-budget joint lower limit remains at least the design confidence. Indeed the consistent pilot and uniform LLN for indicator-weighted moments through order two give $\widehat S^2\to_p S^2$ by integrability of $1+X^2$ (truncate and apply the bounded interval-class LLN). Hence $\tilde v\to_p\sqrt{v^2+A-\sigma^2}\ge v$. At activity the limiting displacement threshold in the bivariate Gaussian lower bound increases weakly. Under slack, consistency suffices. Fixed positive e makes clipping asymptotically negligible. This proof uses the common multiplier. It makes no statement of finite-sample monotonicity, and an upper confidence bound with fixed failure probability alone does not imply the assumed convergence.

With a known variance the potentially unstable full-sample second moment disappears from scale estimation. The overall sample mean and random pilot still depend on the tails. A same-sample variance substituted at the **observed** closed mass fraction instead of c exactly reconstructs the original pilot variance by the same algebra. Treat this as a software control. Changing the fraction to c by itself does not create outside information. If an independent reference sample grows and has the same variance, its consistent variance suffices asymptotically, even if smaller than n. With fixed reference size or population drift the argument can fail. Never infer $\sigma$ from the simulation convention $e=.10\sigma$ in a data-only rule.

## 4. Development checks

[frontier.py](frontier.py) reuses the independent exact Python hull solver from Stage 3. The fresh seed vector is [31071963,402,law index,n,replicate], in the original four-law order, 0 to 999. Observations are shared by all methods within a row. The analytic law evaluates retained means and generating uniform ranks evaluate content. The count is 467 or 4,555. The fitted budget ranges from zero to .10 population SD. Every whole-block absolute shift within that budget is examined in order, with the zero-crossing hull included. There were no tied whole-block absolute shifts. The code stops on such a tie. General code must group ties. The analytic score scale and known variance diagnostics are different interventions.

In [frontier.csv](frontier.csv) raw, common, scale, zero, range and anchor report joint rates for unadjusted, common, oracle influence SD, zero fractional tilt, full range and external true variance fits. The last still estimates within-interval variance. Minus10 and plus10 perturb the supplied SD only. External_upper uses the true response SD directly. Any asks whether at least one frontier fit succeeded, rescue counts common failures recoverable somewhere on the path, lost_zero counts common successes lost at zero. Nonmonotone records a transition from failure to success as the budget increases, contradicting the assertion that tightening always helps. Widths are in population SD units. Gain and dw compare anchor minus common with paired SEs. Diff and se compare zero minus common. The median ratio is over individual paired width ratios.

| Law | n | Common | Known variance | SD 10% low | Zero tilt | Any fit |
|---|---:|---:|---:|---:|---:|---:|
| Lognormal 1.25 | 500 | .893 | .984 | .967 | .996 | .998 |
| | 5000 | .930 | .957 | .935 | .994 | .999 |
| Bounded skewness match | 500 | .853 | .981 | .971 | .997 | .999 |
| | 5000 | .926 | .958 | .938 | .993 | .999 |
| Lognormal .65 | 500 | .946 | .983 | .952 | .996 | .999 |
| | 5000 | .943 | .954 | .930 | .995 | 1 |
| Exponential | 500 | .946 | .977 | .941 | .995 | .998 |
| | 5000 | .941 | .951 | .920 | .996 | .998 |

At log SD 1.25 and n=500 the known-variance change was +.091 (SE .00921) and mean width changed by −.841 SD (SE .130). Zero tilt cost 9.30 SD on average against 6.55 for common. At 5,000 its mean width was 6.30 against 2.86. On the bounded match the corresponding widths at 5,000 were 12.73 and 2.91. Zero here means fitting fractional balance exactly and evaluating against the positive population allowance. It generally targets a different interval. The oracle over the entire frontier uses true population outcomes and is unavailable. Failure-to-success transitions occurred in .7% to 2.3% of draws depending on cell. Thus a binary search for a smallest successful tightening is unsafe.

These 8,000 samples are exploratory. The external variance arm was added after inspecting the frontier results on the same draws. Rates near .95 have pointwise Monte Carlo SE about .007. No threshold was tuned, no optimality is established and no result on these draws counts as confirmation.
