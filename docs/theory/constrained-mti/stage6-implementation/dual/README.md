# Comparing Out with a class of competing policies

[Protocol](../study/protocol.md) · [Frozen validation prices](prices.json) · [Paired limits](bounds.csv) · [Contributions](components.csv) · [Code](compare.py)

The comparisons concern expected width in population SD units on two specific simulation laws. Condition on the training, validation and test-design records. Out is the single frozen policy P. An action is a mapping from a sample and bootstrap seed to an interval. A competing policy can randomize differently in each of G fixed groups. G is six for Old, Plug and Rate, one for Fixed. Within each group the weights on the eligible labels are the same under both laws.

## A simultaneous lower bound on the cost difference

Write $w_{\ell a}$ and $J_{\ell a}$ for standardized width and joint success on a random sample from law $\ell$ under label a. Use conditional averages for the final label draw under P. For reliability targets $r_\ell$ let $V(r)$ be the infimum of maximum expected width over the feasible competitors, with value infinity if none qualify. Let $C_P=\max_j E w_{jP}$. Use $T_\ell=J_{\ell P}$ to match the two true success probabilities of P, or $T_\ell=.95$ for the common target. Thus $E T_\ell=r_\ell$ in either case.

Pair independent draws across the two laws by replicate index. Let $G_\ell$ be the observed group under the comparator partition. For any nonnegative prices $\lambda_\ell$ and simplex weights $\alpha_\ell$, define
$$
 D_{gja}=\sum_\ell 1\{G_\ell=g\}
 [\alpha_\ell w_{\ell a}+\lambda_\ell(T_\ell-J_{\ell a})]
 -1\{G_j=g\}w_{jP}.
$$
Then
$$
 V(r)-C_P\ \ge\ \min_j\sum_g\min_a E D_{gja}.
$$
For a feasible row mixture, weight its costs by $\alpha$ and add its nonpositive average penalty. Subtract P's cost under its most expensive law. Each group contributes a weighted mean of its expected action contrasts, bounded below by the smallest one. Taking the minimum over j and then the infimum over feasible policies proves the inequality. In particular, population optimization chooses an action after taking expectations within a cell. Allowing an action to depend on unseen success labels at each draw would change the bound.

On validation data maximize the empirical dual by an LP with one auxiliary minimum per group and prices in [0,300]. Any admissible prices suffice. At evaluation the estimated envelope in [envelope.csv](../study/envelope.csv) optimizes on evaluation means and gives a descriptive comparison. The validation witness in bounds.csv evaluates the displayed inequality, which can be weaker. All eight empirical witness values were no greater than the corresponding descriptive differences.

## Finite Monte Carlo inference

For j = LN or Matched take $H_j=150$ or 34. Let $B_j=H_j+\sum_\ell\lambda_\ell$, $Y_{gja}=\max(D_{gja},-B_j)$. Then
$$
 0\le Y_{gja}-D_{gja}\le 1\{G_j=g\}(w_{jP}-H_j)_+ .
$$
Sum this error across groups **once** at the minimizing j. The generating support bound for Matched is below 34 SD. For LN, nonnegativity implies width at most the largest observation. Bounding expected excess by 500 times the single-response expected excess gives .002623 SD rounded up. Use .003 SD. See [proof](../../stage5-implementation/dual/README.md) and [rational verification](../../stage5-implementation/dual/tail_bounds.py).

For fixed g, j, a and fixed validation fraction $0<f<1$, test $E Y\le m$ with $m>-B_j$ using
$$
 K(m)=\prod_{i=1}^N\left(1+f\frac{Y_i-m}{m+B_j}\right).
$$
Each factor is nonnegative and under the null has expectation at most one. The independent product therefore exceeds $1/\delta$ with probability at most $\delta$. The product is nonincreasing in m, so inverting yields a one-sided lower limit. Inactive observations with both group indicators zero still contribute their log factor at Y = 0. Validation selects fractions separately by contrast using an estimated noise scale. Neither that approximation nor the validation dual optimization needs to be statistically accurate for the bound to hold.

For each of the eight scalar comparisons let $\delta=.03/(8G)$. Take a fixed minimizing j and an action minimizing the population expectation of the original D in each group. By a union bound the G limits for those indices hold simultaneously at error at most .03/8. The computed minimum over j of sums of within-group minimum limits, after subtracting the appropriate tail deduction, can only be smaller than the expression at these indices. This proves the claimed coverage for the scalar minimum. It gives no simultaneous interval for a data-chosen component or its optimizing identity.

The other .02 of the primary family covers twelve policy lower limits and four feasibility statements by bounded-mean KL inversion. In particular, the shared L action's two lower limits exceed both .994 and the corresponding upper limits on P's reliability. The comparator classes really can meet the targets at the resolution of these simulation checks.

## A separate retrospective comparison with every old-band rule

After seeing the primary results we checked a stronger benchmark with an elementary argument. For each law any interval in the old band is at least as wide as the common endpoint on every sample, by nesting of feasible sets. This includes law-informed, arbitrary sample-dependent choices on that band. The analogous lower bound for the plug-in band uses its outer endpoint. It requires no reliability constraint at all.

Use one additional family of .05 over 28 one-sided statements. These are the success lower and cost upper limits of all six frozen policies in each law and the cost lower limits of both band endpoints in each law. For any variable with range [0,1], convexity of the exponential bounds its moment-generating function by that of a Bernoulli variable with equal mean. Invert the optimized Chernoff bound at .05/28. Apply this to success and to the conditional mean of action costs capped individually at H and divided by H. Add the preceding tail deduction to upper limits only. This fixed finite collection covers all the frozen policies; the choice of comparison after inspection makes this a supplementary analysis, separate from the primary protocol.

For any old-band selector the maximum mean width is at least 9.2851 SD using the bounded-match lower limit. Out's maximum upper limit is 7.6799 SD, implying a difference above 1.60 SD. Rate has upper limit 7.5246 SD. The same comparison with the plug-in band starts at 9.2532 SD. This conclusion concerns the two named laws, their specified allowances and n = 500. The comparator may even know the generating law, provided it returns a winning hull inside the stated band. See [lower limits](../study/domain.csv), [upper limits and reliability](../study/simultaneous.csv) and [code](../study/audit.py).
