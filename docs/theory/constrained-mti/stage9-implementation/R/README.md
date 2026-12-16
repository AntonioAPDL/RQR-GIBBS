# Exact R implementation of the centered proposal

From `stage9-implementation`, run the following in R with package `gmp` installed.

~~~r
source("R/mti9.R")
x <- c(0,1,4,7)
z <- mti9_direct(x, k=2, b=0, e="1/2")
c(z$dm, z$dp, z$R, z$T$lower, z$T$upper)
a <- mti9_fit(x, k=2, b=0, e="1/2")
sapply(a[c("E","C","T","T1")], function(v) as.numeric(v$width))
~~~

Both signed edges equal −1/2, so the empirical fit T uses allowance 1/2. The original zero fit E is [1,7], the centered optimizer C is [1,33/5], and T and T1 both return [1,4]. Their widths in the displayed order are 6, 5.6, 3 and 3. This example checks the difference between projection of a root sum and a tight empirical hull. A count of two in this example has no statistical guarantee.

- `mti9_direct` computes T from the two signed edges and one empirical width minimization. It does not evaluate C or fit a policy.
- `mti9_fit` adds the original empirical action E, centered C and one-evaluation T1 for the same supplied b. The proposed allowances R and R1 precede clipping at e. Here C always denotes the centered calculation.
- Both functions require integer $2\le k<n$, with maximum sample multiplicity smaller than k, and $0\le b\le e$. Numeric data and tolerances are the exact binary numbers supplied to R. Use decimal or rational strings for exact rational inputs. The sorted blocks, optimizer, displacements and comparisons are rational. Convert to doubles only for display. Do not round endpoints before counting.
- Each fit gives lower and upper endpoints, width, closed count, closed-sample mean shift, a fractional displacement witness and all tied endpoint pairs. The rule chooses the leftmost narrowest pair. A witness in an open bridge is its feasible midpoint. With multiple witnesses the reported fractional displacement need not minimize its absolute value. For C the fractional displacement can exceed b in magnitude.

## Training-free diagnostic

~~~r
ans <- mti9_infer((seq_len(500)/500)^2, e=.01)
stopifnot(ans$status=="ok")
z <- ans$rules$plugin
c(ans$k, z$T$closed_count)
as.numeric(c(z$b, z$R, z$T$lower, z$T$upper))
~~~

This design has k=467. The adjusted T interval is [0.001936,0.956484], with 468 observations. Each of `zero`, `two` and `plugin` gives the same fields as `mti9_fit` at the chosen allowance. All three are diagnostics. No learning probabilities, resampling or population inputs are used. The simultaneous scan count targets content .90 with confidence .95 under the Stage 2 iid assumptions. It gives no finite-sample joint displacement guarantee.

Check `status` before using any rule. With no admissible count, `fallback` is the full line. With a forced range or ties it is the sample range. In those cases the regular rules are absent. Numerical exceptions are errors. The count, parser and scalar Gaussian margins come from [Stage 2](../../stage2/mti.R). Numerical allowance selection uses centered observations divided by the exact sample span, then evaluates the closed-hull influence SD with divisor n. The fitted correlation uses the nominal content and is clipped at $1-1/n$. The two-sided allowance follows the Stage 7 inward root. R integrates the Plackett derivative while Python uses Owen's T. The normalized inward step is converted to a rational before multiplication by the span and subtraction from e. Thus very near a threshold the two independently calculated budgets can fall on opposite sides.

## Inverse calculation

Let $Z_i$ be the sum of the k consecutive centered observations starting at i. On the bridge between i and i+1 the first and last roots are fixed at $x_i,x_{i+k}$. For $H=5/8$ write
$$
 A_i=Z_i+H(x_i+x_{i+k}-2\bar x),\qquad B_i=A_i+Z_{i+1}-Z_i .
$$
The graph of effective displacement as a function of $y=(k+1/4)d$ is
$$
 \delta(y)=\frac{Z_1+\sum_i[(y-A_i)_+-(y-B_i)_+]}{k}.
$$
It interpolates linearly on each bridge and is constant on the knot interiors, including the two exterior rays. The two values at $y=\pm(k+1/4)b$ determine R. In the independent C calculation the optimizer enumerates the allowable block sums and every open bridge separately. A block sum that falls outside the nominal band requires expanding the nearer feasible endpoint. The implementation uses vectorized rational operations for the scan with storage linear in n. During sorting, the Stage 2 parser uses exact insertion for unresolved near ties, which can have quadratic cost on adversarial inputs.

## Reproduction

Run `python R/check.py` with the repository's Python scientific stack, R with gmp and a C++17 compiler. If MTI9_LIB is unset the check builds the study kernel in temporary storage. To run the exact R fixture suite alone, use `cd R && Rscript check.R`. All commands leave the evidence unchanged. The test environment used R 4.5.0 and gmp 0.7-5 on Linux.

The independent [face optimizer](../validation/fixtures.tsv) provided 1,200 dyadic-input cases. The R comparisons of C, signed edges, T and T1 matched the stored floating projections exactly, including 40 cases with multiple minimizing C pairs. The Stage 2 solver agreed exactly on all empirical actions. Another 688 rational affine transformations tested scale factors −3, 5/4 and powers of two ±250, with a large rational translation. Repeated observations, exact knots, near ties, malformed calls and fallback cases are tested separately.

Reflection acts on the entire set of minimizers before applying the left tie. In particular T1 depends on a tie-broken E pilot. With $x=(0,1,2,5,6)$, $k=3$, $b=23/15$, $e=3$, E ties at [1,5] and [2,6]. The original and reflected R1 equal 157/90 and 389/180, respectively. Even the final T1 width changes from 4 to 2. T has radius 553/360 and width 4 in both orientations.

The cross-language check uses software-only PCG64 keys [31071963, 909, j, n, 0]. The five law indices correspond to normal, exponential, lognormal, bounded match and stretched tail. Each sample at n=500 and 5,000 is also reflected and transformed by $2x+4$. All three versions are evaluated at .05, .10 and .25 generating SD in transformed response units. Only the supplied absolute tolerance reaches the fitting code. These related inputs are numerical checks, with no independent simulation inference implied.

Across the 90 input settings, the zero, fitted-correlation and two-sided allowances yielded 270 comparisons using independently computed budgets and another 270 at common budgets. The maximum absolute floating discrepancy was below $6.62\times 10^{-14}$. The E, T and T1 endpoints in R agreed exactly between the two sets of budgets. These comparisons do not establish parity for floating-point decisions arbitrarily close to a discontinuity.
