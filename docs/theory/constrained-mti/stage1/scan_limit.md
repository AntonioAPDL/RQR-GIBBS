# Why a 95% scan can give about 99.5% attainment at a localized optimum

The following calculation concerns iid continuous samples, fixed content \(1/2\le c<1\), and fixed failure probability \(0<\alpha<1\). It distinguishes three probabilities. One protects the entire search, one describes the selected interval, and one is a posterior tail probability at a prescribed count.

## The simultaneous count

Write \(U_i=F(Y_i)\), \(L=1-c\), \(s_p=\sqrt{cL}\) and
\[
M_n=\sup_{0\le u\le L}\sum_{i=1}^n1\{u<U_i\le u+c\},
\qquad A_n(k,c)=P(M_n<k).
\]
With probability one no pair of observations is separated by exactly \(c\). Thus \(A_n(k,c)\) is the probability that all \(k\)-point spans have probability length at least \(c\). On this event every closed interval containing at least \(k\) observations has content at least \(c\).

Let \(Z\) be standard normal, \(R\) be chi distributed with three degrees of freedom, independent of \(Z\), and \(G_c\) the distribution function of
\[
T_c=\sqrt{\frac{2c-1}{2c}}\, Z+\frac{R}{\sqrt{2c}}.
\]
Then \((M_n-nc)/(s_p\sqrt n)\Rightarrow T_c\).

**Derivation.** The empirical process convergence to a Brownian bridge \(B\) and the continuous mapping theorem give the supremum on \([0,1]\) of
\[
X(t)=\{B(Lt+c)-B(Lt)\}/s_p.
\]
Because \(L\le c\), the covariance of this centered continuous Gaussian process is \(1-|t-s|/c\). Let \(W\) be a standard Brownian motion independent of \(Z\). Matching covariances gives
\[
X(t)\stackrel{d}{=}\sqrt{\frac{2c-1}{2c}}Z+
 \frac{2W(t)-W(1)}{\sqrt{2c}}
\]
as processes. Pitman's theorem gives \(2\sup_{t\le1}W(t)-W(1)\stackrel{d}{=}R\). The condition \(c\ge1/2\) is needed for this covariance representation.

Let \(k_n\) be the least integer for which \(A_n(k_n,c)\ge1-\alpha\). Such an integer exists eventually since the sample range on the uniform scale tends to one. The limit distribution is continuous and strictly increasing at its target quantile \(z_c=G_c^{-1}(1-\alpha)\). By quantile convergence and the negligible lattice increment,
\[
 k_n=nc+s_p z_c\sqrt n+o(\sqrt n).
\]

## What happens after selecting a location

Suppose the fitted interval \(I_n\) satisfies \(P_n(I_n)=k_n/n+o_p(n^{-1/2})\) and \(P(I_n\triangle I_*)\to_p0\) for a deterministic interval of content \(c\). The empirical process on intervals is stochastically equicontinuous in the probability metric. Hence
\[
 \sqrt n\{P(I_n)-c\}=s_p z_c-\sqrt n(P_n-P)1_{I_*}+o_p(1),
 \qquad P\{P(I_n)\ge c\}\to\Phi(z_c).
\]
This is a marginal **content** statement. For a regular active lower mean constraint with an inward adjustment of \(t\) standard errors, insert \(z_c\) into the joint limit \(\Phi_2(z_c,t;\rho)\) instead. No finite-sample mean guarantee follows. A nonunique population optimizer selected at random may violate localization. For instance, under a uniform law the shortest unrestricted \(k_n\)-point span has attainment exactly \(A_n(k_n,c)\), tending to \(1-\alpha\).

## Link with the historical posterior threshold

Under DP concentration one and a continuous base with \(0<H(I)<1\) at finite, nondegenerate candidate intervals, the posterior cutoff \(\gamma_n=B_n(k_n)\), where
\[
 B_n(k)=P\{\mathrm{Beta}(k,n+1-k)\ge c\}
       =P\{\mathrm{Bin}(n,c)\le k-1\},
\]
selects exactly the count criterion \(N(I)\ge k_n\). The binomial CLT implies \(\gamma_n\to\Phi(z_c)\). This limit is close to the manuscript's historical threshold. There is no inference about the intentions behind that historical choice.

Conversely fix \(\gamma\in(0,1)\) and let \(h_n=\lfloor B_n^{-1}(\gamma)\rfloor\), taking the beta definition for real shape. The binomial identity at adjacent integer counts sandwiches the rescaled floor at \(\Phi^{-1}(\gamma)+o(1)\). Thus \(A_n(h_n,c)\to G_c(\Phi^{-1}(\gamma))\). This is a simultaneous floor for a count rule. It need not be the attainment of the historical ECM procedure, which also allows nonproduction.

| Content | 95% scan coefficient \(z_c\) | Localized content limit and implied DP threshold | Simultaneous floor limit at fixed .995 |
|---|---:|---:|---:|
| .90 | 2.587542 | .995167 | .948616 |
| .95 | 2.568941 | .994900 | .950795 |
| .99 | 2.554851 | .994688 | .952380 |

The table concerns fixed \(c\) and growing \(n\). For a specific design use the finite scan calculation. The approximation can be poor when \(n(1-c)\) is small.

## Reproduction

```python
import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq
from scipy.stats import chi, norm

for c in (.90, .95, .99):
    def G(z):
        def integrand(r):
            return chi.pdf(r, 3)*norm.cdf((np.sqrt(2*c)*z-r)/np.sqrt(2*c-1))
        return quad(integrand, 0, np.inf, epsabs=1e-11, epsrel=1e-11)[0]
    z = brentq(lambda u: G(u)-.95, 0, 6)
    print(c, z, norm.cdf(z), G(norm.ppf(.995)))
```

## Priority and sources

- [Shepp and Slepian (1976), *First-passage time for a particular stationary periodic Gaussian process*](https://doi.org/10.2307/3212662), equation (1) on the unit interval with slope \(1/c\), studies the same Gaussian covariance and the associated level-crossing problem.
- [Pitman (1975), *One-dimensional Brownian motion and the three-dimensional Bessel process*](https://www.cambridge.org/core/journals/advances-in-applied-probability/article/abs/onedimensional-brownian-motion-and-the-threedimensional-bessel-process/E991F73716F6F8AAE36EF6312EAA421F) gives the Brownian maximum identity used here.
- [Di Bucchianico, Einmahl and Mushkudiani (2001), *Smallest nonparametric tolerance regions*](https://doi.org/10.1214/aos/1013203456), especially Theorem 1 and Remark 5, provide the localized minimum-volume context. Their asymptotic coverage approach and simultaneous protection over every span are distinct calibrations.

Treat the calculation as an application of existing Gaussian and empirical-process theory to comparing the MTI scan and posterior thresholds. Priority for the convolution representation itself has not been established.
