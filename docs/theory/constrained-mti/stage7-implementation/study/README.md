# Reading the feasibility simulations

[Locked protocol](protocol.md) · [Full sample fits](core.py) · [Simulation code](run.py) · [Numerical audit](audit.py) · [Independent R and GMP checks](../parity/README.md)

The target is a joint probability over samples of size n. In the population, the same reported closed interval must contain at least .90 probability and retain a conditional mean within e of the full mean. The nominal target is .95. No part of a sample is withheld. The scientific tolerance is deterministic in response units, including when expressed in generating SDs to specify a simulation design.

## Keys and scoring

| Record | How to use it |
|---|---|
| [Design keys](keys.csv) | Eight law-size pairs, 265,000 independent datasets. The six or seven settings on some laws reuse the same samples. Input fingerprints hash the individual sorted datasets in replicate order. Output hashes include the path threshold, bracket, number of winners, tail count, score diagnostics and rule results. |
| [Capacity](capacity.csv) | C is the fraction of datasets for which a successful winner exists. Lower and upper protect all point comparisons. M and O are limiting analytic values at the displayed ratio under the local interpretation. O is blank for Normal. The two score columns replace the Gaussian errors by the empirical MPI scores in the same inequalities. Mismatch is the frequency of a different binary decision versus the actual zero or oracle event. |
| [Rules](rules.csv) | J is joint reliability. Failures equal mass_fail + below + above − overlap. Below and above pertain to signed population displacement. zero_budget records clipping to zero or a zero fit by construction. Width is in population SD units. Unavoidable = 1−C within this profile. Residual = C−J includes any information loss. Width comparisons here are at each rule's own reliability. |
| [Tail counts](tails.csv) | above_endpoint is the number above the true upper MPI endpoint, top-coded at two. Count gives the stratum size. Clipped and the signed misses refer to the two-sided adjustment. Strata with no observations have no row. The true threshold is unavailable for real decisions. |
| [Entire curves](curves.csv) and [critical values](critical.csv) | The display grid uses steps of .025 in r up to 4. The bands apply to the whole curve. Inversion uses sorted B values before display gridding. e95, low, high are in response units. sd95 divides by the population SD. r95, rlo, rhi use the MPI score SD divided by √n. Infinite minima are retained. |
| [Sample range](range.csv) | Probability of some successful interval inside the observed extremes, with knowledge of the population and freedom over the empirical count and endpoints. This is an additional retrospective analytic comparison. |
| [Graph](limits.tex) | Recreate from the capacity and rule tables with figure.py. The points are EXP at n = 5,000. The lines are limiting probabilities. Vertical limits refer to the empirical points only. |

Settings r1 through r5 use ratios 1.5, 1.69501015, 1.85, 2.00105759 and 2.5. The code calculates both roots at full numerical precision. sd05 and sd10 mean .05 and .10 generating SD. abs050 means .50 in response units. At n = 500, k = 467. At n = 5,000, k = 4555. Use [population scales](../theory/scales.md) for translation. No failed key or unresolved classification at the prespecified numerical margins occurred in the main study.

## Policies

The pilot is the shortest fractional fit at b=e. For the estimated displacement scale, compute the empirical SD of the closed pilot's indicator times the residual from the retained mean divided by retained frequency, minus the residual from the overall sample mean. The zero rule uses b=0. This balances the fractionally weighted sample. Population scoring always uses the closed hull.

The rule labeled two uses the [Stage 2 two-sided adjustment](../../stage2/local.md). Let $\widehat r=\sqrt n e/\widehat v$ and $p_0=\gamma/\Phi(z)$. If $2\Phi(\widehat r)-1\le p_0$, set b to zero and flag uncertainty about feasibility. Otherwise solve $\Phi(\widehat r+h)+\Phi(\widehat r-h)-1=p_0$ for $0<h<\widehat r$ and fit $b=\widehat v h/\sqrt n$. In the code the root is solved for the inward amount. A zero in the budget column can be used to identify this fallback for positive pilot scales.

The plugin row uses the [Stage 6 standalone fitted-correlation multiplier](../../stage6-implementation/theory/guard.md), with the same clipping convention. No Stage 6 learned mixtures are retrained or included in these denominators. The three rules receive only the sample, count, tolerance and prespecified constants. The population scores computed for the path do not enter the choice of action.

## Additional checks

For each sample the list starts at zero, retains strict improvements in width and lower rank at grouped rational thresholds, and ends at the unconstrained winner. The algorithm checks the probability transform at every winning hull, compares B with direct availability, and verifies that each fitted hull belongs to the available set. Additional exact path checks, a serial replay and transformations cover tests distinct from inference data. The independent analytic range formula uses the same distributions. The separate seven-population construction has its own [proof and simulation](../family/README.md).
