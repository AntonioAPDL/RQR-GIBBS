# What the simulation establishes

The primary [protocol](protocol.md) and [policy weights](lock.csv) were saved before stream 903. All uncertainty here concerns independent simulated datasets, conditional on the learned policies and assuming the stated iid generators and correct arithmetic. There is a separate simulation family for transfer. Neither experiment gives a uniform assertion on the unknown population of an application.

## 1. Count and population success

With $c=.90$ choose $k$ by the [uniform scan](../../stage2/scan.md). For iid uniforms let $M_n(c)$ be the maximum number in a moving interval of length $c$. With $P(M_n(c)<k)\ge .95$, every interval containing $k$ observations has content at least $c$ simultaneously with probability at least .95. Indeed a population interval of smaller mass pulls back under the generalized quantile to an interval of length below $c$. It cannot contain $k$ uniforms on that event. This reasoning also explains the need to test the closed count of the actual output. It says nothing about the retained mean. The primary count is $467$ of $500$. Transfer also uses $4555$ of $5000$.

Given a candidate interval $[L,U]$ under a continuous generating distribution, write $F$ for its CDF, $\mu$ for its mean, $\sigma$ for its SD, and $M(x)=E[(X-\mu)1_{\{X\le x\}}]$. Then
$$
 p=F(U)-F(L),\qquad D=\{M(U)-M(L)\}/p,\qquad J=1_{\{p\ge c,\ |D|\le e\}}.
$$
For the two primary laws $X=\exp(h_0 Z)$ with standard normal $Z$ conditioned below $t$. For $x>0$, take $a=\min(t,\log(x)/h_0)$, giving
$$
 F(x)=\Phi(a)/\Phi(t),\qquad M(x)=\exp(h_0^2/2)\Phi(a-h_0)/\Phi(t)-\mu F(x).
$$
Use zero for both functions at $x\le0$. LN has $h_0=1.25,t=\infty$, Matched has $h_0=1.8502121519409156,t=3.5$. The tolerance is a prespecified absolute input in the experiment, numerically equal to $.10\sigma$. Estimating $\sigma$ on each dataset to set $e$ changes the decision.

## 2. Selection and paired comparisons

Condition on the sample and its feature computation, including the 399 bootstrap draws. In each group $g$ assign probabilities $\pi_{ga}$ to the 17 actions, with nonnegative probabilities summing to one in each row. Let $\widehat J_{lga}$ be the training average of $1_{\{G=g\}} J_a$ in law $l$ and $\widehat W_{lga}$ the analogous average for standardized width. The training program minimizes $w$ under
$$
 \sum_{ga}\pi_{ga}\widehat W_{lga}\le w,\qquad
 \sum_{ga}\pi_{ga}\widehat J_{lga}\ge q,\qquad l=1,2.
$$
The primary training level is $q=.96$. The two-law study does not learn a population label at prediction time. The extra EP comparator permits both E and the old projection at each action and hence 34 choices. The training LP is exact up to numerical tolerance within this finite decision class. Feasibility, dual value, normalization and support were checked after clipping tiny negative weights and normalizing. Each of the 18 policies uses eight positive entries across six rows. Assess the attained performance on new datasets. A conditional success contribution is the weighted sum of candidate indicators. The same weighting applied to interval endpoints would define a different rule.

For each scalar statistic let $y_{ij}$ be its mean under selector $i$ and fit $j$, coded 0 for the original empirical choice and 1 for its replacement. Thus
$$
 y_{11}-y_{00}=(y_{10}-y_{00})+(y_{11}-y_{10})=(y_{01}-y_{00})+(y_{11}-y_{01}).
$$
The interaction $y_{11}-y_{10}-y_{01}+y_{00}$ is the change in the fitted effect. All terms are evaluated on the same datasets. Decompose separately by population before taking any maximum. The E and C selectors here are historical. They differ from the new refits. Moving the fit can substantially change the attained reliability at the same allowance. The comparison does not identify a causal fraction attributable to regularization.

## 3. Locked error allocation

For any iid bounded contributions $0\le Y_i\le1$ with mean $p$, convexity gives $E\exp(tY_i)\le 1-p+p\exp(t)$ for all real $t$. Optimizing the exponential bound on either side gives probability at most $\exp[-N\,\mathrm{kl}(x,p)]$ for a tail at $x$, with
$$
 \mathrm{kl}(x,p)=x\log(x/p)+(1-x)\log\{(1-x)/(1-p)\}.
$$
Use the usual continuous endpoint conventions. Invert at the observed mean with cutoff $\log(152/.020)$ on $N\,\mathrm{kl}$. This covers all 76 absolute rates simultaneously except with probability at most .020. For each of 28 paired differences $A$ use the same argument separately for $A_+$ and $(-A)_+$ with cutoff $\log(112/.015)$. Subtract opposite limits. This protects signed means without treating weighted indicators as Bernoulli. The transfer study has a separate cutoff $\log(840/.05)$ for 420 absolute rates.

For each of six prespecified paired width differences, use sample mean plus and minus $\Phi^{-1}(1-.015/12)$ empirical standard errors of the sample-level contrast. This part uses a normal approximation. Inspect 20 disjoint batches and extreme values. Width quantiles instead integrate the weights over *realized candidate widths*. The expected width of any mixture is linear, whereas its upper quantile need not resemble a quantile of conditional means.

A rule qualifies in a design if the lower success limit reaches .95. Require both T and C to qualify, the lower T minus C reliability limit to exceed $-.003$, and the upper width limit to be below $.05$ SD. Require these inequalities in both laws separately for each of the fixed and refitted comparisons. For material gain require E and T to qualify and both upper T minus E width limits to be at most $-.20$. If $w_{Tl}\le w_{El}-.20$ for each law, taking maxima preserves this inequality. These margins were research choices. They express neither equality nor a preference elicited from a practitioner.

## 4. Additional finite-simulation width check

This sensitivity analysis was added after the primary evaluation. It leaves the locked comparisons unchanged. It asks whether a rare lognormal draw could defeat the width decision if the normal approximation were poor.

Let $X$ now be a sample's conditional mean standardized width for T minus that for the comparator. Since T always uses sample endpoints and both populations have positive support, $X\le\max_{i\le n}Y_i/\sigma$ for observations $Y_i$. Write $X_B=\min(B,\max(-B,X))$. Then
$$
 E X \le E X_B+n E[(Y/\sigma-B)_+].
$$
Only the numerator method T needs the sample-span bound. With $B\ge64$, Matched contributes zero since its upper support is below $34\sigma$. For LN a conservative upper bound on the remainder, obtained by dropping the subtracted threshold in the truncated first moment, is
$$
 A(B)=n\exp(h_0^2/2)\,\bar\Phi(\log(B\sigma)/h_0-h_0)/\sigma.
$$
Apply [Maurer and Pontil (2009), Theorem 4](https://arxiv.org/pdf/0907.3740) to $(X_B+B)/(2B)$. For each $j\ge1$, use $B_j=2^{5+j}$ and $\eta_j=.015/[6j(j+1)]$. With $a_j=\log(2/\eta_j)$ and unbiased sample variance $S_B^2$, the resulting upper bounds are
$$
 E X \le \bar X_B+\sqrt{2 S_B^2 a_j/N}+\frac{14 B a_j}{3(N-1)}+ A(B).
$$
The right sides hold simultaneously over all six comparisons and the scale grid except with probability at most .015, by summing $1/[j(j+1)]$. Thus one may take the smallest calculated upper bound. In the [audit](audit.py) we use only $64$ to $2^{19}$ and require $B$ to exceed the observed maximum absolute contrast. Then the clipped statistics equal the saved statistics. The computation adds small cushions to the printed means and standard errors. With the original two probability families this alternative set of inequalities has a .05 union bound under ideal simulation. The normal and sensitivity families do not have a combined .05 guarantee, and rounding checks are not interval arithmetic.

The additional upper limits for T minus E were $-.5971$ and $-.3236$ SD. For T minus C after refitting they were $-.1114$ and $+.0034$ SD. Both comparisons still meet the respective research margins. Strict width superiority over C on LN is less secure. These limits concern simulation uncertainty only.

## 5. Planning and verification

The pilot precision calculation preceded evaluation. The joint pass-frequency check was completed retrospectively on independent pilot outputs. It resampled four thousand paired pilot rows per law with multinomial frequencies summing to 500,000, retaining the within-law dependence of every gate. Across 1,000 such repetitions all gates passed in every repetition. This estimates performance conditional on the optimistic empirical pilot distribution, including its own training fits. It does not estimate power at a decision boundary or account for retraining. No threshold or sample size changed. The largest planned and attained half-widths for a paired width comparison were .00996 and .00796 SD.

The numerical checks distinguish preservation of an observed rank from a genuinely exact optimization. A [small adversarial example](../validation/precision/README.md) demonstrates that even a valid closed count can conceal a wrong choice. The [direct implementation](apply9.py) compares integer-scaled nominal targets and knots, obtains each edge by binary search, and applies the cap before division. It returns observed ranks exactly at the given binary inputs. Data-dependent feature calculations remain numerical.

The [integer replay](exact_replay.py) regenerated the 903 sample hashes and checked all 18 direct actions on each of the one million primary datasets. There were zero endpoint disagreements. It also checked the trained interface on 800 datasets, including its probabilities and supplied allowances. This extra pass saved the 28 pairs of positive and negative contributions, which were independently inverted by bisection to verify the locked paired probability limits. A [separate precision comparison](../validation/precision/README.md) covered all seven methods on a deterministic 2% subset. It found rounding differences for extended roots, with zero changes in the population success decisions on those samples.
