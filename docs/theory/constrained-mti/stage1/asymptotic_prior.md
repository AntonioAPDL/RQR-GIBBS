# Prior art on joint mass and retained-mean inference

**Review date** 15 December 2026. This is a targeted priority audit of the asymptotic argument. The proposed method takes one continuous iid sample, uses a common interval for inclusion and mean estimation, and minimizes width over the empirical MTI family at a prescribed rank mass. The inference concerns population properties of the random selected interval. The central case is a unique interior optimum, a positive allowance, and an active mean inequality with strictly positive inward width cost.

## Verdict

A generic claim to the first Gaussian calibration of two binding sample constraints would be incorrect. The corresponding orthant probability, correlation-dependent calibration and the half-probability phenomenon for a single uncorrected active constraint are explicit in earlier stochastic-optimization work. The mass coordinate for shortest tolerance intervals also has a direct predecessor.

The most defensible research contribution is the **specific argument showing that the discrete, adaptively selected MTI interval saturates its empirical mean constraint to first order**, together with its implications for both true slacks when the population mean has to be learned from the same observations. The calculation below identifies what is specific to this problem and what is standard. No exact previous joint result for this constrained interval selector was located in the searches described below. That leaves priority open. A specialist may regard the final normal calculation as a corollary once the saturation argument is available.

## Closest results and their scope

### 1. Adaptive shortest tolerance intervals

[Di Bucchianico, Einmahl and Mushkudiani (2001), *Smallest nonparametric tolerance regions*](https://doi.org/10.1214/aos/1013203456), [author copy](https://pure.tue.nl/ws/files/2400572/623412.pdf). Theorems 1 and 2, pp. 1322–1323, equations (2.1) and (2.2). See also Theorem 4 on p. 1325 and the proof of Theorem 1 in section 4.

For a minimum-volume empirical set with probability target $c+C/\sqrt n$, their centered mass discrepancy has a Gaussian limit with variance $c(1-c)$ under the Donsker, empirical mass approximation and consistency conditions they state. Theorem 2 converts this to asymptotic tolerance confidence. The result includes adaptive placement. Their Theorem 3 concerns expected probability content, a different use of the word *mean* from the conditional expectation of retained response values.

The MTI mass expansion has this same structure. One should repeat the short random-index argument after verifying the modified selector's properties. The constrained problem can involve a random feasible class through the observed mean. Quoting the original theorem for a fixed geometric class alone does not establish this step. The additional contribution is analysis of a second random functional of the same selected interval.

### 2. Joint confidence for active sample constraints

[Xue, Sun and Yurochkin (NeurIPS 2022), *Calibrated Data-Dependent Constraints with Exact Satisfaction Guarantees*](https://arxiv.org/pdf/2301.06195). See the single-constraint Theorem 2.1 and Corollary 2.2 including the discussion immediately afterward on PDF p. 4. For multiple constraints see section 3, Theorem 3.1 and Corollary 3.2 on PDF p. 6, including equation (3.3). Section 5.1 considers the active set.

They study data-dependent expected-value constraints via distributionally robust optimization. They derive a multivariate Gaussian limit for the true active constraints at a fitted optimizer. The limiting joint satisfaction probability is a multivariate normal orthant probability with component-specific margins and the correlation matrix of the constraint values. They explicitly discuss correlation estimation and the one-half limiting violation rate for an unadjusted single active constraint. Their title's exactness refers to an asymptotically exact probability.

Their theorem assumes, among other conditions, twice continuously differentiable sample functions with respect to the parameters, sub-Gaussian quantities, a unique primal-dual solution, positive multipliers, and a positive definite Lagrangian Hessian. Interval membership is discontinuous in the endpoints. Further, the empirical displacement contains both a ratio and the sample mean. The usual MTI procedure is a discrete block optimization, not their divergence-ball program. Even though one could augment an optimization with nuisance moment equations, a direct citation of their theorem would not verify these nonregular features. The main analogy is between first-order binding of the empirical constraints and the resulting Gaussian probability calculation.

[Lam (2019), *Recovering Best Statistical Guarantees via the Empirical Divergence-Based Distributionally Robust Optimization*](https://arxiv.org/pdf/1605.09349), Theorem 4 following Assumptions 1–4, and Theorems 5–7. The comparison here is with simultaneous protection over a whole decision class via a Gaussian-process excursion probability and empirical likelihood. The fixed regular MTI target instead permits localization at one population interval. Simultaneous validity for a post hoc choice of allowance would require an additional argument.

### 3. Ordinary shorth asymptotics and the change of regime

[Kim and Pollard (1990), *Cube Root Asymptotics*](https://www.stat.yale.edu/~pollard/Papers/KimPollard90AS.pdf), Example 6.1. The shorth location example analyzes a mean over the shortest half-sample interval. The width and location have different asymptotics. The location calculation involves local empirical fluctuations and quadratic drift. See [Grübel (1988), *The Length of the Shorth*](https://doi.org/10.1214/aos/1176350823), 16, 619–628, for length. The latter citation was cross-checked through Kim and Pollard and the introduction of the following article.

[Einmahl, Gantner and Sawitzki (2010), *Asymptotics of the shorth plot*](https://doi.org/10.1016/j.jspi.2010.03.041). Their indexed interval must contain a specified point, a geometric restriction. Their length process can have a non-Gaussian limit. The abstract and introduction were checked for the distinction between point inclusion and retained-mean control.

For an inactive mean constraint with strict slack, the unconstrained shortest block is eligible with probability tending to one under consistency. The unconditional shorth literature then becomes directly relevant. A strictly active empirical displacement constraint with nonzero width slope has a different geometry. The first feasible rank is effectively pinned to first order by a mean equation. Assertions that every shorth endpoint is asymptotically Gaussian would fail to distinguish these cases. At tangency, the first-order binding argument using nonzero slope breaks down. Neither the ordinary shorth rate nor the regular two-constraint calibration should be asserted there without a separate proof.

### 4. Integrated quantiles and data-selected empirical-process indices

[Gribkova, Wang and Zitikis (2026), *Fundamentals of non-parametric statistical inference for integrated quantiles*](https://doi.org/10.1016/j.risk.2025.100026), [preprint](https://arxiv.org/pdf/2501.17722), section 6, especially Corollary 6.3, Example 6.4 and equation (6.13). Their middle-layer integral is the area under the quantile curve between two fixed probabilities. This is close to the numerator of a fixed trimmed mean, including fractional contributions at empirical quantile cuts. A CLT for a trimmed mean at fixed trimming proportions does not by itself describe the displacement error of a data-selected interval. The influence function of a fixed-trimming estimator typically involves Winsorization. The calculation for the selected interval compares empirical and true conditional means on *the same realized set*, a different comparison.

[Van der Vaart and Wellner (2007), *Empirical processes indexed by estimated functions*](https://arxiv.org/pdf/0709.1013), Theorem 2.1 and the preceding conditions. A standard Donsker substitution handles the empirical process at estimated endpoints when the index functions are close in $L^2(P)$. For a continuous law and square-integrable response, the indicators of converging intervals and their products with the response have this property. A VC entropy bound for interval indicators also controls the weighted class by changing the measure in the covering metric to one proportional to $y^2\,dP$. This machinery is established. The MTI-specific work is proving localization and empirical binding of the selected block.

### 5. Distinguishing the authors' earlier work and neighboring questions

[De Leon, Prado and Sansó, *Mean-Tilted Intervals: Short Tolerance Intervals*](https://arxiv.org/pdf/2607.26098), especially PDF pp. 6–7. The public version develops population identification and explicitly points out the need for a separate empirical-process analysis when estimating endpoints. [The regression and dynamic models paper](https://arxiv.org/pdf/2610.13960) treats fixed target computation in broader models. Do not describe those contributions as new to the present extension. The manuscript and supplement in the repository are the appropriate baseline for distinguishing earlier internal results from the current theorem.

[Wang, *Asymptotic length of conformal prediction intervals under different tail allocations*](https://arxiv.org/pdf/2604.25202), abstract and introduction. This asks how left/right allocation affects calibrated prediction length as coverage tends to one. Here the allocation is between two standardized confidence margins and $c$ is fixed. The work is a useful contrast for a referee interested in conformal efficiency. It need not be a central citation.

## What the proposed theorem actually adds

Write $J=1\{Y\in I_*\}$, $P J=c$, $m=E[Y\mid I_*]$, $\mu=EY$ and $D=m-\mu$. For the lower active case $D=-e$, $e>0$, the two empirical-process scores are

$$
\psi_p=J-c,\qquad
\psi_D=J(Y-m)/c-(Y-\mu).
$$

The first term in $\psi_D$ is the ordinary ratio influence at the limiting interval. The second is essential because the unknown full-population mean is estimated from the same data. Direct multiplication gives

$$
E(\psi_p\psi_D)=-cD=ce,\qquad
E\psi_D^2=\operatorname{Var}(Y)+(1/c-2)\operatorname{Var}(Y\mid I_*).
$$

The variance can also be written as $(1-c)^2\operatorname{Var}(Y\mid I_*)/c+(1-c)\operatorname{Var}(Y\mid I_*^c)+cD^2/(1-c)$. Thus with nondegenerate conditional variation the correlation lies strictly below one. If the upper bound is active, orient the slack toward feasibility by using $-\psi_D$ in place of $\psi_D$ and the covariance is again $ce$. If the full mean is externally known, its sample fluctuation disappears and the covariance is zero. If a sample SD determines an allowance relative to the population SD, its own influence generally enters the slack. The fixed-allowance covariance cannot simply be carried over.

Once the selected empirical mass and signed displacement bind up to $o_p(n^{-1/2})$, a bivariate CLT yields a joint success probability tending to $\Phi_2(z,t;\rho)$ for standardized margins $z,t$. **The hard part is verifying those binding and localization statements for the actual loss selector.** The generic Gaussian orthant logic is already in the literature. The unadjusted mean requirement alone has limiting success $1/2$. With both margins zero the joint limit is $1/4+\arcsin(\rho)/(2\pi)$. Neither calculation justifies a finite-sample claim.

The local increment $s_p W_p z+s_D W_D t$ in the lower-active orientation offers an MTI interpretation of unequal margins. Report optimization only within that first-order class of designs. A centered stochastic expansion alone does not justify minimizing expected width when scaled width errors lack uniform integrability. Correlation, empirical binding and density-based cost derivatives must be estimated consistently, with an explicit fallback outside the regular regime.

## Priority assessment and search limitations

Searches combined web and arXiv full-text retrieval. Representative leads included “smallest nonparametric tolerance regions”, “shorth” with “asymptotic width” or “retained mean”, “middle-layer integral” with “trimmed mean”, and “multiple constraints” with “asymptotic constraint satisfaction”, “expected value”, “exact feasibility”, “calibrated data-dependent constraints” and “empirical divergence”. The general optimization literature supplied the closest prior statement of the joint calibration principle. Broader searches on conditional means, tolerance, shortest intervals and mean preservation returned the authors' existing work and neighboring, differently targeted procedures. This is a targeted search of accessible sources, not an exhaustive citation or priority certification. For two papers only the cited front matter or secondary pointers were needed and their scope of verification is described above.

A cautious manuscript formulation would be as follows.

> Earlier work establishes asymptotic content calibration for minimum-volume tolerance regions and joint calibration of smooth sample constraints. We study an interval selected by a nonsmooth empirical width criterion under a bound on the retained mean. At a strictly active interior solution we derive the joint limit of the two population slacks, accounting for estimation of the reference mean on the same sample. The resulting covariance and derivatives of width specify how to allocate the two calibration margins.
