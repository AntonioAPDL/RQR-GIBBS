# What survives at the posterior level?

The matching calculation concerns a **mode in ordered endpoint coordinates**. The corresponding generalized posteriors can still differ. Here their distance is computable to first order, even for the nonsmooth empirical loss. Reindexing a fixed Gaussian prior improves the rate of agreement with the flat update from $n^{-1/2}$ to $n^{-1}$ on regular interior targets. Both updates have the same leading covariance. A separate argument below shows why that covariance can fail to describe sampling variation even for a symmetric distribution.

[Checks](check.py) · [Literature and claim audit](sources.md) · [Decision-set correspondence](../theory/exact.md)

## 1. Sensitivity and variability at a fixed target

Take iid real observations with a finite second moment. The target $(q,d)$ has $0<q<1$, finite distinct endpoints $L<U$ with continuous positive density $f$ near both, event $I=\{L<Y<U\}$ of probability $q$ and $E[Y\mid I]=\mu+d$ where $\mu=EY$. Write $A=1_I$, $w=U-L$, $\theta=(s,v)=(L+U,LU)$ and $z(y)=(y,-1)^T$. The gradient per observation in this chart is

$$
\psi_\theta(Y)=z(Y)(A-q)-(qd,0)^T.
$$

This differentiates the sample-mean term observation by observation. The first component contains $-qY$, even when $d=0$. Treating the empirical mean as a known population mean would alter the variance.

**Proposition 1.** With $m_i,m_o$ and $\sigma_i^2,\sigma_o^2$ the means and variances inside and outside, put $M=(1-q)m_i+q m_o$ and $V=(1-q)\sigma_i^2+q\sigma_o^2$. Then

$$
H=\nabla_\theta E\psi_\theta =
\frac{f(L)z(L)z(L)^T+f(U)z(U)z(U)^T}{w},
\qquad
J=E\psi_\theta\psi_\theta^T
=q(1-q)
\begin{pmatrix}M^2+V&-M\\-M&1\end{pmatrix}.
$$

Indeed $\nabla L=-z(L)/w,\ \nabla U=z(U)/w$, so differentiation of the moving limits gives $H$. The conditional mean of the first score component given $A$ is $M(A-q)$ and its conditional residual has variance $(A-q)^2\operatorname{Var}(Y\mid A)$. This gives $J$. Consequently $\det H=f(L)f(U)$ and $\det J=q^2(1-q)^2 V>0$. The positivity follows from the density assumption. In raw roots the matrices are $D^THD$ and $D^TJD$, with $D=\partial(s,v)/\partial(L,U)$. In particular $D^THD=w\,\mathrm{diag}(f(L),f(U))$. The vanishing population gradient removes the second derivatives of the coordinate map.

## 2. What a scalar learning rate cannot do

The first-order covariance matrices on the $\sqrt n$ scale are $H^{-1}/\omega$ for the conditional Gibbs law and $H^{-1}JH^{-1}$ for the empirical solution. Section 4 proves this assertion for fixed inputs. They match exactly when $J=H/\omega$. Equivalently,

$$
M=\frac{Lf(L)+Uf(U)}{f(L)+f(U)},\qquad
V=(M-L)(U-M),\qquad
\omega=\frac{f(L)+f(U)}{wq(1-q)}.
$$

Divide each matrix by its bottom-right entry. The normalized $H$ is a two-point moment matrix. Matching its first two moments gives the first two equalities. The last matches the scale.

**Theorem 2.** Suppose $d=0$, $f$ is unimodal and $[L,U]$ contains a mode, with $f$ nondecreasing up to this mode and nonincreasing after it. Under Section 1 there is no scalar $\omega>0$ matching the two full covariance matrices.

*Proof.* Rescale the interval to $[0,1]$. The moment conditions are affine equivariant. Use $Y,f,\mu$ for the rescaled quantities. Mean preservation implies $m_i=m_o=M=\mu\in(0,1)$. Suppose the first matching condition holds. With $S=f(0)+f(1)$ this gives $f(0)=S(1-\mu),\ f(1)=S\mu$. If $\mu\ge1/2$, the density throughout $[0,1]$ is at least $f(0)$. Hence

$$
q(1-\mu)=\int_0^1(1-y)f(y)\,dy \ \ge\ f(0)/2.
$$

For $\mu<1/2$ use $y$ and $f(1)$ instead. Thus $S\le2q$. Write $r_0,r_1$ for the exterior tail probabilities. The exterior density on either side is bounded by the density at the corresponding endpoint. For mass $r$ on the positive half-line with density bounded by $b$, its first moment is at least $\int_0^{r/b}(r-bt)\,dt=r^2/(2b)$. Apply this to distance from each endpoint. Outside the interval $Y(Y-1)$ equals this distance plus its square. Therefore

$$
E[Y(Y-1)1_{I^c}] >
\frac{r_0^2}{2f(0)}+\frac{r_1^2}{2f(1)}
\ \ge\ \frac{(1-q)^2}{2S}\ \ge\ \frac{(1-q)^2}{4q}.
$$

Inside, $E[Y(1-Y)1_I]\le q/4$. Subtraction yields

$$
q(1-q)\{V-\mu(1-\mu)\}
=q^2 E[Y(Y-1)1_{I^c}]-(1-q)^2 E[Y(1-Y)1_I]>0,
$$

contradicting the second moment condition. This proves the result. The assumption on the mode must be checked. The proof does not cover an arbitrary skew distribution with the mode outside the MPI. For $U[-1,1]$, $L=-q,U=q$, and $V=(q+2q^2)/3>q^2$, an elementary example.

A scale can still target a particular contrast or credible level. For direction $a$ the scale matching its variance is $(a^TH^{-1}a)/(a^TH^{-1}JH^{-1}a)$. If $\lambda_1\le\lambda_2$ are the eigenvalues of $H^{-1/2}JH^{-1/2}$, the smallest worst-direction absolute relative error in variance, using sampling variance as denominator, is $(\lambda_2-\lambda_1)/(\lambda_2+\lambda_1)$. The Gibbs-to-sampling variance ratio ranges from $1/(\omega\lambda_2)$ to $1/(\omega\lambda_1)$, so equating its two extreme deviations gives the claim. These are pointwise calculations. A matrix adjustment could address this fixed-input mismatch. It would require estimating both matrices and separately handling selection.

## 3. Reference measures and default priors

**Proposition 3.** The formal Godambe volume $\sqrt{\det(H^TJ^{-1}H)}$ in chart coordinates is $f(L)f(U)/(q(1-q)\sqrt V)$. In ordered roots it acquires the factor $w$ since $|\det D|=w$. Neither expression is determined by the reported interval and tilt alone.

To see this, choose an infinitely differentiable nonnegative bump $g$ with positive integral supported strictly inside the interval where the density is bounded below. Replace $f$ by $f+\epsilon g''$ for sufficiently small $\epsilon$. Twice integrating by parts shows that the zeroth and first moments are unchanged, and the interior unnormalized second moment changes by $2\epsilon\int g$. Endpoint densities, exterior moments, $q$ and $d$ all stay fixed. Thus $V$ changes by $2\epsilon(1-q)\int g/q$. This changes the determinant itself. Smooth perturbations can vary with the endpoint parameter in a working family, for instance by changing the bump amplitude smoothly with location in a location-scale family at $d=0$. Two prior shapes can then differ even up to a normalization constant.

There is an instructive restricted case. At zero tilt embed the target in the family $Y=L+wZ$ with a fixed shape $Z$ whose MPI is $[0,1]$. The formal root volume is proportional to $w^{-2}$ since endpoint densities scale by $w^{-1}$ and $\sqrt V$ by $w$. This coincides with left Haar measure on the positive affine group. Under the law $(a,b)(L,w)=(a+bL,bw)$ the left translation Jacobian is $b^2$. Right translation $(L,w)(a,b)=(L+wa,wb)$ has Jacobian $b$ and right Haar density $w^{-1}$. Both are densities with respect to $dL\,dw=dL\,dU$. The loss changes by a factor $b^2$ under a change of units with $d$ multiplied by $b$. Adjust $\omega$ by $b^{-2}$ and transport any prior accordingly.

**Both Haar updates are improper here, for every finite sample.** On any compact location interval with positive length the loss stays bounded for $0<w\le1$. The Gibbs kernel is bounded below by a positive constant there and the integral of either weight diverges at zero. A positive width floor or taper would supply new information. Ordinary location-scale likelihoods have different small-width behavior. A Godambe-based reference construction for a calibrated parametric scoring-rule posterior therefore cannot simply be used as a prior for this loss update. This argument neither excludes every objective-prior construction nor specifies an optimal prior for a restricted scientific model.

Flat endpoint density, flat chart density and invariant volume are different conventions. A flat endpoint density transforms to $1/w$ relative to $ds\,dv$, which integrates locally because $ds\,dv=w\,dL\,dU$. Maximizing this transformed density can be ill posed at a repeated root. Choosing a flat chart prior instead gives density proportional to $w$ in endpoint coordinates. All mode claims in the decision theory use the original endpoint density.

## 4. Uniform local posterior comparison

Fix the data law and a compact set $\mathcal K$ of target pairs $(q,d)$ with $0<q<1$, interior population solutions $\theta_0$ as in Section 1, bounded endpoints, widths bounded away from zero, and a continuous positive density on open neighborhoods of the two compact sets of endpoint values. Let $F$ be the summed empirical loss in the chart, $\hat\theta$ any empirical minimizer, and $\omega>0$ fixed. Denote the normalized Gibbs updates in endpoint measure as follows.

- $\Pi_0$ uses the flat endpoint weight at $l=nq,d$. This is an improper prior. Posterior existence holds simultaneously with probability tending to one.
- $\Pi_G$ multiplies that kernel by $\exp\{-\omega P\}$ for fixed $P=h(s)-tv$, with $h$ strictly convex quadratic and the resulting root penalty positive definite in its quadratic part. This includes correlated Gaussian penalties of the specified midpoint-width form.
- $\Pi_R$ uses that Gaussian weight at $l'=l+t$ and $d'=(ld+h'(\hat s)-t\bar Y)/(l+t)$. These inputs use the observed solution. Since $q$ ranges inside $(0,1)$ the adjusted content is admissible for large $n$. Write $\kappa=h''$.

**Theorem 4.** Uniformly on $\mathcal K$ in probability, the conditional distribution of $Z_n=\sqrt n(\theta-\hat\theta)$ for each update approaches $N(0,H^{-1}/\omega)$ in total variation, with convergence of arbitrary fixed polynomial moments. Moreover, letting $\phi$ denote standard normal density,

$$
\begin{aligned}
n\,\mathrm{TV}(\Pi_R,\Pi_0)
&=\kappa (H^{-1})_{11}\phi(1)+o_p(1),\\
\sqrt n\,\mathrm{TV}(\Pi_G,\Pi_0)
&=\sqrt{\frac{\omega}{2\pi}\nabla P(\theta_0)^TH^{-1}\nabla P(\theta_0)}+o_p(1).
\end{aligned}
$$

The matrices and the centering on the right depend on the input pair. Uniform means the supremum of absolute remainders over $\mathcal K$ tends to zero in probability. This allows comparisons at a sample-selected pair lying in $\mathcal K$ with high probability. The covariance of the sampling distribution of the **selected** estimator is a different question.

*Proof, local expansion.* Write $B_n=n^{-1/2}\sum_i\psi_{\theta_0}(Y_i)$. Its supremum norm over the targets is $O_p(1)$. Indeed the terms for intervals and their first moments on a bounded set are controlled by the empirical CDF supremum via integration by parts, and the sample mean by finite variance. For each fixed $R$, uniformly in $\|u\|\le R$ and the target pairs,

$$
F(\theta_0+u/\sqrt n)-F(\theta_0)
= B_n^Tu+u^THu/2+o_p(1).
$$

For the expectation this follows from uniform continuity of the population Hessian. For the random remainder integrate the empirical gradient difference along the segment. The piecewise linear summands are absolutely continuous there. At a tie take the indicator of the open interval. A residual identically zero along a segment has zero directional derivative. A changed indicator is the signed sum of at most two strips of length $C_R/\sqrt n$ around the endpoints, by bounded derivatives of the root map. For all such strips $B$,

$$
\sup_B\sqrt n\,|(P_n-P_{\rm law})1_B|=o_p(1).
$$

For detail, bracket by intervals on a grid of mesh $n^{-2}$ within the bounded density neighborhoods. At most $O(n^4)$ bracket intervals occur, each having probability $O(n^{-1/2})$. Bernstein's inequality and the union bound give $O_p(n^{-1/4}\sqrt{\log n}+n^{-1/2}\log n)$ for the scaled fluctuations. The bracketing probability gaps are $O(n^{-2})$. Integration by parts on subintervals gives the same conclusion with the factor $Y$. This also controls targets passing through observations.

*Proof, localization and tails.* The smallest eigenvalue of $H$ is bounded below uniformly. Given any small failure probability, first bound $\sup\|B_n\|$ by a fixed constant with that failure probability. Then take a sufficiently large fixed $R_0$. The expansion implies an increase of at least $aR_0^2$ on the entire local sphere of radius $R_0$ for some $a>0$. Convexity of the loss on the **whole** affine chart gives an increase of at least $aR_0\|u\|$ outside this sphere, including across the part of the chart without distinct real roots. For large $n$ the sphere and ball are inside the ordered-root image. This proves existence and localization of all minima. The quadratic comparison and strong convexity of its leading term now give

$$
\sqrt n(\hat\theta-\theta_0)=-H^{-1}B_n+o_p(1)
$$

uniformly for all minimizers. At a fixed pair the ordinary central limit theorem gives the sampling sandwich of Section 2.

In local coordinates the flat endpoint measure has density $n^{-1}/w(\theta)$ relative to $du$. It is bounded above and below by positive multiples of $n^{-1}$ in a fixed small chart neighborhood of the targets. The kernel integral after removing the value at $\theta_0$ is thus at least a positive multiple of $n^{-1}$ from the unit ball. The linear bound controls all polynomially weighted tails within the neighborhood. Outside the neighborhood, $\|u\|\ge c\sqrt n$. Use raw roots directly to avoid the chart singularity. The endpoint area with $\|u\|\le j+1$ is at most $C(1+j/\sqrt n)^2$, because $L^2+U^2=s^2-2v$. Summing polynomial factors times $\exp(-\omega aR_0 j)$ over integer shells beyond $c\sqrt n-1$ gives $o(n^{-1})$. This proves flat propriety on the high probability events, together with negligible tails after normalization. For $\Pi_G$ the added weight is bounded above globally and bounded away from zero locally. For $\Pi_R$ the exact remainder relative to the flat kernel is a multiplier $\exp\{-\omega\kappa(s-\hat s)^2/2\}$ up to constants, also bounded and converging locally to one on the $u$ scale. Normalizing the local quadratic expansion, changing center to $\hat\theta$ and letting the truncation radius grow proves the claimed conditional normal limit and moment convergence. The failure probability was arbitrary.

*Proof, leading constants.* If a distribution is reweighted by $W$, its total variation distance from the original law is $E|W-EW|/(2EW)$ with all expectations under that original law. For $R$ use $W=\exp\{-\omega\kappa Z_{n,1}^2/(2n)\}$. The fourth moment controls the integrated Taylor remainder at order $n^{-2}$. For standard normal $N$, $E|N^2-1|=4\phi(1)$ by one integration by parts. For $G$ use $W=\exp\{-\omega(P(\theta)-P(\hat\theta))\}$. The resulting expansion is

$$
W=1-\omega\nabla P(\theta_0)^T Z_n/\sqrt n+O_{L^1(\Pi_0)}(n^{-1})
$$

with a stochastically bounded remainder constant, by bounded local second derivatives, root-$n$ localization, the global upper bound and the tail estimates. The normal absolute first moment gives the second constant. This proves both formulas.

There is also a useful comparison with **mass compensation alone**, using $l+t,d$ and the same Gaussian penalty. Relative to the flat kernel the negative log multiplier divided by $\omega$ is $h(s)-t(\bar Y+d)s$ up to a constant. The same proof gives the second formula with $\nabla P$ replaced by $(h'(s_0)-t(\mu+d),0)^T$. On targets where this vector vanishes the distance is $O_p(n^{-1})$ by the second-order remainder and $\bar Y-\mu=O_p(n^{-1/2})$.

These conditional comparisons require common learning rates, fixed prior parameters, the stated interior conditions and matched inputs. The formula for $R$ is a data-dependent reweighting. It gives no posterior over the optimizing tilt. It also supplies no automatic credible-region calibration or population tolerance guarantee.

## 5. Deterministic verification

Run `python check.py` in this directory with NumPy. The script checks the Hessian by finite differences of the integrated risk for an exponential example with nonzero tilt. It integrates the score moments separately and perturbs a uniform density by a compact second derivative. At $q=1/2$ the root volume in the example falls to 0.988028 times the original value with the same endpoints.

For the TV calculation take $Y_i=(2i-1-n)/n$ for $i=1,\ldots,n$ on $[-1,1]$, $q=1/2$, zero tilt, $\omega=1$, centered iid Gaussian penalty with $t=1/4$. The uniform grid is a deterministic diagnostic. Its CDF error is $O(n^{-1})$ and the same local calculations apply. Take the centered narrowest solution. Here $H=\mathrm{diag}(1/4,1)$, $\hat s=0$. The check independently integrates the unnormalized densities in roots by tensor Gauss quadrature inside knot cells. It compares orders 3 and 5 on boxes of radii $7/\sqrt n$ and $8/\sqrt n$ around each endpoint. The scaled results agree to relative error $2\times10^{-4}$ or better. This is a numerical sensitivity check, without a certified quadrature error bound.

| $n$ | $n\,\mathrm{TV}(R,0)$ | $\sqrt n\,\mathrm{TV}(G,0)$ |
|---:|---:|---:|
| 1,024 | .24185045 | .09994158 |
| 4,096 | .24194049 | .09978565 |
| limit | .24197072 | .09973557 |
