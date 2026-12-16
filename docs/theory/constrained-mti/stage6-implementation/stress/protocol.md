# Unchanged transfer of the outward rules

Stage 6, stream 605. Freeze before evaluating any transfer samples. The comparison measures sensitivity of the trained procedure to sample size, allowance and population. These experiments cannot authorize a new rule or confer guarantees outside their specified designs.

## Sampling

All twelve cells use iid samples, c = .90 and nominal joint probability .95. Recompute the simultaneous count at each n. No observations are set aside. Keep the learned group thresholds, action probabilities and constant for the deterministic control from the main experiment. Recompute the fitted budgets using the transferred n, absolute allowance and samples. No new training, group pruning or threshold search.

| Law | n | Allowance e |
|---|---:|---|
| LN and Matched, each | 500 | .05, .10 and .20 population SD |
| LN and Matched, each | 5,000 | .10 population SD |
| Untrained lognormal, log SD .95 | 500 | .10 population SD |
| Stretched upper tail | 500 | .10 population SD and absolute .50 |
| Rare shift | 500 | .05 population SD |

Use the [Stage 5 laws and indices](../../stage5-implementation/stress/transfer_laws.py). The stretch triples the LN excess above its 99th percentile. The rare shift adds 12 to a standard normal observation with probability .002. Supply e in response units. The generating law and population SD are confined to simulation design and evaluation.

Draw exactly 2,000 independent samples per law and size using NumPy default_rng at [31071963,605,law index,n,zero-based replication,stream suffix]. Use suffix 0 for sampling and 1 for the 62-bit bootstrap seed as in Stage 5. Reuse samples and seeds across allowances and methods, giving 14,000 distinct samples and 24,000 evaluations of the menu. Store SHA256 over concatenated little-endian binary64 inputs and 8-byte seeds in replication order. Record failing keys and interrupt on any unresolved error. Software checks use a separate stream 608 and synthetic policies.

## Prespecified outputs

Use the six Stage 6 policies old, plug, rate, out, oldfixed and fixed. Carry over any exploratory labels from main selection. Historical C and E are separate controls. Include single fits at U and at each of the three added bounds (plugin, rate, out). Finally project the out policy back inside the old upper limit U **holding its chosen action label fixed**. This gives 13 procedures. For all outcomes analytically average over final randomization, preserving the shared bootstrap draw.

For a common lower bound L, measure oracle capacity and empirical minimum expected width at .95 for upper ends U, plugin, rate, out and e. Also evaluate the full interval [0,e]. The rate and out domains need no ordering relative to one another. Use actual closed hulls at every effective knot and exact population CDF and partial moment formulae. Check that procedures cannot exceed their applicable oracle capacity or fall below the empirical oracle cost at their own achieved success. Treat empty feasible sets as infeasible. Check nesting pointwise.

Protect all two-sided success and capacity intervals in a single 95% Monte Carlo family, **12 × (13 + 6) = 228 intervals**. For each tail spend .05/456. For any independent replicate contribution in [0,1], the secant bound on the exponential gives moment generating function at most 1−p+p exp(t) at mean p. Invert the resulting Bernoulli KL bound exp(−2000 KL(x||p)) with outward numerical padding. No independence across cells is required by the union bound. These intervals are separate from the main tests. Conclusions apply to fixed trained procedures conditional on their locks.

Widths in population SD units, paired differences and standard errors, empirical sorted-cost frontiers at .95, signed misses and branch decompositions are descriptive. Use old as reference. For the out policy, compare its actual choices with their paired projections to U to isolate direct spending of outward permission. Separate events of b > U, changed hull relative to the projection, gaining success and losing success. Decompose the change from old into the direct effect of outward allowances and the remaining change of assignment inside the original guard. Report these contributions by the eight inherited cells. This diagnostic holds chosen labels fixed, so it does not simulate retraining under a different action space.
