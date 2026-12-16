# A displacement allowance in units of population standard deviation

## Which quantity must be protected?

Write $p(H)=P(Y\in H)$ and $D(H)=E(Y\mid Y\in H)-\mu$. Let $\mu=EY$ and $\sigma^2=\mathrm{Var}(Y)\in(0,\infty)$. Fix $\eta>0$ before sampling. The target event is

$$
p(\widehat I)\ge c,\qquad |D(\widehat I)|\le\eta\sigma .
$$

The threshold is a fixed feature of the unknown population. A simulation supplying the true value $\eta\sigma$ to the algorithm answers the known-absolute-allowance question. Reporting success against the random threshold $\eta\widehat\sigma$ changes the target again. Below, the estimator learns the scale and the evaluator uses the actual population scale.

**Findings.** The unknown scale changes the influence function. A useful simplification survives. At either active boundary, the two appropriately oriented errors still have positive correlation. One common critical value therefore works with the corrected standard error. Section 3 gives a scale-only Winsorization argument requiring just a finite second moment. It can be expensive in width. All joint claims here are pointwise and asymptotic.

## 1. Setup and a shared selection argument

Assume iid scalar data with a continuous distribution, positive continuous density in the interior of an interval support, and a unique finite optimal interval $I_*$ at content $1/2\le c<1$ and allowance $e=\eta\sigma$. Use the exact empirical MTI hull at count $k_n$ chosen by the simultaneous uniform scan, confidence $\gamma=1-\alpha>1/2$. Use the full line if infeasible. At $k_n=n$ use the sample range. Both exceptions disappear for large $n$. Write $\sigma_p=\sqrt{c(1-c)}$ and $\sqrt n(k_n/n-c)\to\sigma_p z$, where $\Phi(z)>\gamma$ by the scan limit. See [the fixed-budget proof](joint.md) and [the count limit](../stage1/scan_limit.md).

Put $J=1\{Y\in I_*\}$, $m=E(Y\mid I_*)$, $d=m-\mu$ and

$$
\psi_p=J-c,\qquad \psi_D=J(Y-m)/c-(Y-\mu).
$$

For a consistent fitted budget $b_n\to_p e$, let $\delta_n$ be the fractional empirical displacement of the optimizing hull. With $\mathbb G_n=\sqrt n(P_n-P)$,

$$
\sqrt n\{p(\widehat I)-c\}=\sigma_p z-\mathbb G_n\psi_p+o_p(1),\qquad
\sqrt n\{D(\widehat I)-\delta_n\}=-\mathbb G_n\psi_D+o_p(1).
\tag{1}
$$

These expansions use consistency, at most one extra observation in an integer-mass hull, and stochastic equicontinuity on intervals. They allow the budget to use the same sample. At activity let $s=-\operatorname{sign}(d)\in\{-1,1\}$. Feasibility gives $-s\delta_n\le b_n$. A **strict** active optimum here means interior endpoints and $sW'_c(u_*)>0$, where $W_c(u)=Q(u+c)-Q(u)$ for population quantile function $Q$ and optimal starting rank $u_*$. In this case the discrete binding argument gives $b_n+s\delta_n=o_p(n^{-1/2})$ by comparison with the exact slice at $-s b_n$. The argument requires only $b_n\to_p e$. The inequality alone suffices for conservative control at a contact or support edge. At $|d|<e$ the true displacement passes with probability tending to one.

## 2. Raw empirical SD with a finite fourth moment

Let $\widehat\sigma$ use divisor $n$. Switching to divisor $n-1$ changes the estimate by $O_p(1/n)$. For $E Y^4<\infty$,

$$
\sqrt n(\widehat\sigma-\sigma)=\mathbb G_n\psi_\sigma+o_p(1),\qquad
\psi_\sigma=\frac{(Y-\mu)^2-\sigma^2}{2\sigma}.
$$

Indeed the estimated variance is $P_n(Y-\mu)^2-(\bar Y-\mu)^2$, with the last term $O_p(1/n)$. Apply the square-root derivative. At activity define

$$
\phi=\eta\psi_\sigma+s\psi_D,\qquad
v^2=E\phi^2=\eta^2 E\psi_\sigma^2+E\psi_D^2+2s\eta E(\psi_\sigma\psi_D).
\tag{2}
$$

The cross term can be substantial. A quadrature check appears in Section 4. The sign follows directly by writing the true slack as

$$
e+sD(\widehat I)=(e-\eta\widehat\sigma)
 +(\eta\widehat\sigma-b_n)+(b_n+s\delta_n)+s(D(\widehat I)-\delta_n).
$$

Since $E\psi_p\psi_D=-cd$ and $E\psi_p\psi_\sigma=c\{\mathrm{Var}(Y\mid I_*)+d^2-\sigma^2\}/(2\sigma)$, the active relation $sd=-\eta\sigma$ implies

$$
\rho=\frac{E\psi_p\phi}{\sigma_p v}
=\frac{c\eta\{\sigma^2+\mathrm{Var}(Y\mid I_*)+d^2\}}{2\sigma\sigma_p v}>0.
\tag{3}
$$

Strict inequality $\rho<1$ follows because $\phi$ is a nonconstant quadratic on the interval, whereas $\psi_p$ is constant there. In particular $v>0$. Reflection reverses both $s$ and $\psi_D$ and preserves the other terms. The sign result is specific to this scale and population target.

### Feasible calibration

1. Fit a pilot with count $k_n$ and budget $\eta\widehat\sigma$. For each observation compute the empirical versions of $\psi_p,\psi_D,\psi_\sigma$ using the pilot hull, its closed count fraction and mean, and the overall empirical mean and SD. Use the inward sign $\widehat s=-\operatorname{sign}(\widehat D_{\rm pilot})$, with either orientation at zero.
2. Form $\widehat\phi$ by (2), its empirical SD $\widehat v$, and optionally the empirical correlation $\widehat\rho$ of $\widehat\psi_p,\widehat\phi$, clipped to $[0,1-1/n]$.
3. For a common critical value use $t_0=\Phi^{-1}\{\gamma/\Phi(z)\}$. For correlation adjustment solve $\Phi_2(z,t(r);r)=\gamma$ at $r=\widehat\rho$. Here $\Phi_2$ is the standard bivariate normal CDF. Refit at the same count with
$$
b_n=\max(0,\eta\widehat\sigma-t\widehat v/\sqrt n).
$$
   A numerical fallback must retain the required count and have probability tending to zero. A fixed interpolation table approximates the plug-in root. The exact limit statement requires vanishing numerical error, or a certified conservative upper approximation for a lower guarantee.

**Theorem S1.** Under the stated assumptions the content guarantee is finite-sample. Both choices have limiting inferior joint success at least $\gamma$. At strict activity the plug-in rule has limiting success $\gamma$, and the common rule has limit $\Phi_2(z,t_0;\rho)\ge\gamma$.

**Proof.** Pilot consistency, a uniform law of large numbers for intervals weighted by powers through order four (truncate and control the integrable tails), and consistency of the pilot sign at activity give $\widehat v\to_p v$, $\widehat\rho\to_p\rho$. A sign instability at $d=0$ is harmless because either score norm is bounded in probability, so the refit budget still converges to $e$. The Gaussian root exists uniquely since $\Phi(z)>\gamma$. For $r\ge0$ it lies between $\Phi^{-1}(\gamma)$ and $t_0$ by positive association. For instance, conditional on one normal coordinate the two threshold probabilities are both nonincreasing functions of it. Continuity of the root follows from strict monotonicity in $t$ and continuity of the CDF at the limiting $r<1$. Thus clipping vanishes asymptotically. For active $s$, (1) gives

$$
\frac{\sqrt n(e+sD(\widehat I))}{v}
\ \ge\ t_\infty-\frac{\mathbb G_n\phi}{v}+o_p(1),
\tag{4}
$$

with equality up to $o_p(1)$ at strict activity, and $t_\infty=t_0$ or $t(\rho)$. The opposite slack tends to $2e>0$. Apply the bivariate CLT to $(\psi_p/\sigma_p,\phi/v)$ and continuity of the limit at the thresholds. For inactive constraints the limit is $\Phi(z)$. The final count remains unchanged throughout, which gives content protection even when the joint approximation is poor. $\square$

For strict activity the endpoint and width limits follow from the same inversion as for fixed $e$. Use the limiting increments $P_0=\sigma_p z-Z_p$ and $D_0=s(t_\infty v-Z_\phi)$ for mass and signed displacement, where $(Z_p,Z_\phi)$ has the covariance of $(\psi_p,\phi)$. They replace the corresponding unstandardized quantities in the inverse Jacobian. At zero allowance the scale term vanishes and the opposite slack no longer has a positive limit. Theorem S1 does not apply there.

### Sharpness of the common multiplier

A rescaling of $Y$ cannot change its standardized target. A tail perturbation gives the relevant sharpness result instead. Fix $(c,\eta,\gamma)$ for which some law $F$ satisfying Theorem S1 has a strict active optimum. For $T>1$ take

$$
F_T=(1-T^{-3})F+T^{-3}N(T,1).
$$

If $F$ has a finite support boundary at which its density jumps, first smooth $F$ by convolution with a centered Gaussian of SD $1/T$ in this display. This smoothing can be used in every case. Then densities are positive continuous and converge uniformly near the two interior endpoints, by the approximate-identity argument on compact sets inside the support (the external convolution integral is exponentially small there). Means and variances converge by the first two moment formulas, while fourth moments diverge. The quantiles converge in $L^1$ by the uniform second moment bound and pointwise convergence at interior ranks. Every minimizing rank converges to $u_*$ by the consistency argument of Section 1 applied to these population laws. In particular, interior quantile convergence gives the liminf bound even for a sequence approaching a support edge. The width derivative retains its strict sign near $u_*$ by local uniform density and quantile convergence. Since displacement is strictly increasing and the feasible endpoint converges to $u_*$, there is a unique strictly active optimum for each large $T$.

Along these laws $\|\psi_D\|_2$ stays bounded, whereas $\|\psi_\sigma\|_2\to\infty$. Equation (3) then gives $\rho_T\to0$. Any fixed multiplier $t<t_0$ fails on some sufficiently large **fixed** $T$, since the limiting success probabilities approach $\Phi(z)\Phi(t)<\gamma$. This restricted sharpness concerns a common multiplier of a consistent standard error at the same count. It gives no finite-sample or width optimality. The same construction shows that the limiting joint success of the rule ignoring SD uncertainty in Section 4 can approach $\Phi(z)/2$.

## 3. A scale-only modification under finite variance

The fourth moment enters through estimating the SD. The following construction restores a pointwise lower guarantee with $EY^2<\infty$. The idea is to estimate an inner allowance. The resulting scale converges to $\sigma$ and its downward population bias always favors the target.

Let $m_0$ be the median, $r_0>0$ the interquartile range, and fix $A>0$. Define

$$
h_n(y)=\operatorname{clip}(y,m_0-A n^{1/4}r_0,m_0+A n^{1/4}r_0),\qquad
\lambda_n=E h_n(Y),\quad \sigma_n=\mathrm{SD}\{h_n(Y)\}.
$$

Use $\widehat h_n$ with sample quartiles. In the three calibration steps replace the empirical SD and its score by the empirical SD of $\widehat h_n(Y)$ and its score computed on those transformed data. Use **raw** observations for interval fitting, pilot membership, the full and retained means, and all of $\widehat\psi_D$. The choice of $A$ is prespecified. Symmetrically interpolated quantiles give affine equivariance of the scale.

**Theorem S2.** With the assumptions of Section 1 and only a finite second moment, the scale-only modification retains finite-sample content protection, consistency at the original population target and pointwise limiting inferior joint success at least $\gamma$. With finite fourth moment the first-order strict-activity limits in Theorem S1 are unchanged. With infinite fourth moment no equality or root-$n$ endpoint rate is claimed.

**Proof.**

*Population contraction.* The independent-copy variance identity and the Lipschitz constant one imply $\sigma_n\le\sigma$. Dominated convergence gives $\sigma_n\to\sigma$. For $E Y^4<\infty$,

$$
|\sigma^2-\sigma_n^2|
\le C\,E[(1+Y^2)1\{|Y|>b n^{1/4}\}]=o(n^{-1/2})
$$

for some $C,b>0$, by fourth-moment tail integrability. Under only a second moment the difference can vanish much more slowly.

*Fitted clipping limits.* The sample quartiles have $O_p(n^{-1/2})$ errors by positive interior densities and the binomial order-statistic bound. Thus the thresholds differ from the population thresholds by $O_p(n^{-1/4})$. With probability tending to one, affected observations have $|Y|>b n^{1/4}$ for a fixed $b>0$. Their empirical fraction is $o_p(n^{-1/2})$ by finite second moment and Markov's inequality. On that event the supremum of the difference in $j$th powers of the two transforms is $O_p(n^{(j-2)/4})$ for $j=1,2,3,4$, by the mean value bound. Hence empirical first and second moments change by $o_p(n^{-1/2})$, and third and fourth by $o_p(1)$. In particular the empirical $L^2$ norm of the difference in transformed squares is $o_p(1)$. No independence between the thresholds and observations is needed.

*Triangular score.* Put

$$
U_n=\{(h_n-\lambda_n)^2-\sigma_n^2\}/(2\sigma_n),\quad
\phi_n=\eta U_n+s\psi_D,\quad
v_n^2=E\phi_n^2,\qquad a_n^2=EU_n^2.
$$

At finite fourth moment $U_n\to\psi_\sigma$ in $L^2$, so $v_n\to v$ at activity. For infinite fourth moment $a_n\to\infty$ by Fatou's lemma and $v_n/a_n\to\eta$ since $\psi_D\in L^2$. Also $a_n^2=O(\sqrt n)$ because $|h_n|\le C n^{1/4}$ and $E h_n^2$ stays bounded. The clipped-scale variance expansion about $\sigma_n^2$ has linear term $2\sigma_n \mathbb G_n U_n/\sqrt n$ and a squared-mean remainder $O_p(1/n)$. The empirical SD $\widehat\sigma_h$ therefore satisfies

$$
\sqrt n(\widehat\sigma_h-\sigma_n)=\mathbb G_n U_n+o_p(1+a_n).
$$

Indeed the square-root Taylor error after multiplying by $\sqrt n$ is $O_p((1+a_n)^2/\sqrt n)=o_p(1+a_n)$, and estimated clipping limits have the negligible effect proved above.

*Studentization.* With finite fourth moment empirical score norms and covariances converge using domination by $C(1+|Y|^4)$, the preceding threshold bounds and pilot consistency. With infinite fourth moment the deterministic transforms obey $|U_n|\le C\sqrt n$, hence

$$
\mathrm{Var}(P_n U_n^2)\le E U_n^4/n\le C^2 a_n^2.
$$

It follows that $P_n U_n^2/a_n^2\to_p1$. Replacing $\lambda_n,\sigma_n$ by empirical values changes the score by $o_p(1+a_n)$ in empirical $L^2$ by consistency and the bound on $P_n U_n^2$. The same holds for fitted clip limits. Either sign of the pilot displacement contributes only $O_p(1)$ in empirical $L^2$ through $\widehat\psi_D$. Thus $\widehat v/v_n\to_p1$ at activity. The empirical correlation tends to zero in the infinite-fourth-moment case because the membership score is bounded, $P_n|\widehat\phi|=O_p(1)$ and $\widehat v$ diverges. The same order bounds yield $\widehat v/\sqrt n\to_p0$ even under inactivity. This proves budget consistency and the negligibility of zero clipping.

*Joint limit.* At finite fourth moment use $L^2$ convergence of the scores in (4) and the negligible contraction bias. Otherwise the pair $(\mathbb G_n\psi_p/\sigma_p,\mathbb G_n\phi_n/v_n)$ converges to independent standard normals. Indeed $\mathbb G_n\psi_D/v_n=o_p(1)$ and the remaining standardized summands, including the $1/\sqrt n$ factor, are bounded by $C/\sqrt n+C/v_n\to0$. The covariance vanishes since $E|U_n|$ stays bounded. Apply Lindeberg–Feller to each linear combination. In the active slack expansion the additional term

$$
\sqrt n\,\eta(\sigma-\sigma_n)/v_n\ge0
$$

can be dropped for a lower bound. Both critical values converge to $t_0$ in this case. Apply (1) and the same threshold argument as in Theorem S1. $\square$

**Interpretation.** The argument relies on contraction of the population scale. Winsorizing the overall mean, or replacing the target by a different robust scale, would require a new analysis. The construction does not protect against arbitrary contamination, give a uniform rate, or justify choosing $A$ for favorable results on the fitted data. The [stronger-count certificate](../stage1/limits.md) remains a separate option for genuine finite-sample joint protection. It uses $p\ge\max(c,1/(1+\eta^2))$ and the covariance inequality, without estimating any SD.

## 4. Independent checks and counterexamples

Take $c=.90,\ \eta=.10,\ \gamma=.95$, with $z=2.58754$ and $t_0=1.69134$. Consider a rule fitting at $\eta\widehat\sigma$ but subtracting $t_0\widehat{\mathrm{SD}}(\psi_D)/\sqrt n$. Under strict activity its limiting joint probability is

$$
\Phi_2\left(z,t_0\,\frac{\mathrm{SD}(\psi_D)}{v};\rho\right).
$$

The error can go in either direction. Each example below has a strictly active lower boundary. The code solves $D=-\eta\sigma$ at rank $u$, verifies $f(Q(u))>f(Q(u+c))$, and uses unimodality or a decreasing density. For $X=Y-\mu$, put $V=\mathrm{Var}(Y\mid I_*)$. Direct multiplication gives

$$
E\psi_D^2=\sigma^2+(1/c-2)V,\quad
E\psi_\sigma^2=\{EX^4-\sigma^4\}/(4\sigma^2),\quad
E\psi_\sigma\psi_D=\{E[(Y-m)X^2\mid I_*]-EX^3\}/(2\sigma).
$$

The numerical script verifies the implied variance and covariance against a second integration of the scores on the three membership regions. The lognormal uses standard normal coordinates and a numerical cutoff at 17 SD. These are numerical evaluations of the exact limiting expression.

| Law | Optimal $u$ | $\mathrm{SD}(\psi_D)/\sigma$ | $v/\sigma$ | $\rho$ | Joint limit ignoring scale uncertainty |
|---|---:|---:|---:|---:|---:|
| Beta(1,8) | .04849 | .70189 | .62034 | .38224 | .96827 |
| Exponential, mean 1 | .05371 | .74084 | .62833 | .36228 | .97286 |
| Lognormal, log SD 1.25 | .06840 | .90982 | 1.23477 | .14623 | .88981 |

### Paired development experiment

The [script](standardized.py) reproduces the quadrature checks and the [48-row results file](standardized.csv). Each law and size uses 4,096 samples, shared across six procedures. All use the same exact scan count, 467 at $n=500$ and 4,555 at $n=5{,}000$. The empirical selector uses floating point on continuous samples. The optional plug-in calculation interpolates 201 correlations and is a numerical approximation. The table reports joint success for the common multiplier. The $A=4$ sensitivity check was added after inspecting $A=1$ on the same observations.

| Law | $n$ | Ignore SD error | Raw corrected | Scale cap $A=1$ | Scale cap $A=4$ |
|---|---:|---:|---:|---:|---:|
| Beta(1,8) | 500 | .9592 | .9417 | .9417 | .9417 |
| Beta(1,8) | 5,000 | .9685 | .9482 | .9482 | .9482 |
| Exponential | 500 | .9675 | .9485 | .9534 | .9485 |
| Exponential | 5,000 | .9700 | .9502 | .9512 | .9502 |
| Lognormal | 500 | .9871 | .9451 | .9900 | .9648 |
| Lognormal | 5,000 | .9827 | .9734 | .9956 | .9922 |
| Lomax, shape 3.2 | 500 | .9817 | .9475 | .9844 | .9587 |
| Lomax, shape 3.2 | 5,000 | .9783 | .9731 | .9939 | .9846 |

The pointwise Monte Carlo standard errors in this table are below .0038. The CSV includes paired differences and their standard errors against the raw common rule. Widths and scale estimates are in units of true SD. The column named *clipped* refers to an inward budget truncated at zero. The scale cap is a separate operation.

Three cautions follow.

- **Slow convergence.** The uncorrected-scale lognormal experiment at 5,000 observations exceeds .98 despite a limit below .90. Median raw estimated influence SD at this size was .539 population SD versus 1.235 in the limit for the corrected rule. The variance calculation depends strongly on rare tail observations. Small Monte Carlo error does not measure distance to an asymptotic limit.
- **Width cost.** At $n=500$ under lognormal sampling, the raw corrected mean width was 3.832 SD. Capping at $A=1$ gave 8.928 SD and clipped 37.35% of budgets to zero. At $A=4$ mean width was 6.165 SD, a paired increase of 2.333 with Monte Carlo SE .115. At $n=5{,}000$ that increase was .146 with SE .0033. Any recommendation of a specific cap requires a separate comparison.
- **Moment conditions.** The Lomax survival function is $(1+y)^{-3.2}$ for $y\ge0$. It has finite variance and infinite fourth moment. Only the scale-capped version here has the stated asymptotic theorem for this case. Moderate sample performance of a raw-SD correction cannot justify extrapolation.

Keep fixed absolute tolerances as the simpler primary analysis unless the scientific question genuinely involves the population SD. The stronger-count finite-sample rule, the pointwise raw-SD procedure and the scale-capped extension answer different inferential needs. None of these experiments validates a data-chosen tolerance.

## 5. Relation to prior work

The [Stage 1 review](../stage1/asymptotic_prior.md) gives antecedents for the estimated-set empirical process and Gaussian calibration of active constraints. [Van der Vaart and Wellner, Theorem 2.1](https://arxiv.org/pdf/0709.1013) supplies the substitution principle in (1). The triangular central limit step in Section 3 is the classical [Lindeberg–Feller theorem, Durrett, Theorem 3.4.10](https://sites.math.duke.edu/~rtd/PTE/PTE5_011119.pdf#page=156). Growing robustification thresholds have a broad literature, including [Wang, Zheng, Zhou and Zhou](https://doi.org/10.5705/ss.202019.0045) on Huber methods. That work concerns robust estimation with its own tuning principle. The scale-contraction argument above is a proposed derivation for this MTI target. No priority claim is made for clipping, the delta method or the combination.
