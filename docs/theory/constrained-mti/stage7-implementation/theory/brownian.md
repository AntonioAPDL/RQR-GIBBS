# Checking the stationary oracle numerically

[Stationary theorem](stationary.md) · [Bridge simulation](brownian.py) · [Results](brownian.csv)

For a zero width derivative the oracle searches over winning intervals on **both sides** of the MPI. The last time the positive branch sets a joint record is K. Discretizing the paths and taking only the final maximizer misses earlier records on the opposite side. We use simultaneous upper and lower approximations to K.

## Simulation with continuous-time maxima

Use two independent Brownian motions on [0,1]. On a segment of length h with endpoint values a,b, the reflection principle gives the conditional tail probability for the maximum above m as $\exp\{-2(m-a)(m-b)/h\}$ for $m\ge\max(a,b)$. Thus generate the segment maximum as
$$
 (a+b+\sqrt{(a-b)^2+2hE})/2,\qquad E\sim{\rm Exp}(1).
$$
Conditional on the skeleton, bridges on distinct segments and branches are independent. This gives exact segment maxima in distribution, up to numerical arithmetic. Let x be the positive segment maximum, y the negative maximum through the end of that segment, and p the maximum of both paths before the segment. Start with zero for both bounds.

* If $x>\max(p,y)$ the positive branch sets a joint record in the segment. Its left endpoint gives a lower bound for K.
* If the positive branch sets a joint record in the segment, $x\ge p$. With probability one equality does not occur for any of the finitely many comparisons, by the continuous conditional law of the segment maximum. The last segment with $x>p$ therefore gives an upper bound by its right endpoint.

Take the latest lower bound L and the latest upper bound U. Check nesting on the same paths at 64, 256 and 2,048 segments. Use the final pair to bracket each expectation under the stationary formula by monotonicity. The numerical check uses 32,000 independent pairs on stream 708, separate from the data experiments. The seven ratios and the expectation of K receive a separate 99% simultaneous numerical error assessment. For each lower or upper sample mean, subtract or add the summand range times $\sqrt{\log(1600)/(2N)}$ by Hoeffding's inequality and the union bound over 16 tails. The range for a ratio is $2\Phi(z)[\Phi(2r)-\Phi(r)]$. These limits cover both simulation error and the possible discrepancy between the continuous path and its segment bracket. They do not concern sampling distributions of fitted MTIs.

The mean endpoints for K are .37327 and .37388. At r = 1.85 the stationary limiting success lies between .96599 and .96745 at this resolution, compared with .96306 under a nonzero slope. Inverting the average of the two empirical limiting curves gives a descriptive .95 root near 1.662. The root has no assigned confidence level. Neither asymptotic formula is a finite-n certificate for a symmetric distribution. Related work on [ordering Brownian maxima](https://doi.org/10.1103/PhysRevLett.113.030604) studies the probability of preserving the ordering up to a time. Here the positive branch can fall behind and then regain the lead.
