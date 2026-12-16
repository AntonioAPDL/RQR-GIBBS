# Checks of the critical tolerance and interval path

From the Stage 7 implementation directory, run

~~~bash
bash ../stage3/engine/build.sh
python parity/check.py
~~~

Use the project versions of Python, NumPy, SciPy, pandas, R with gmp, g++ and the GMP development libraries. Keep Python assertions enabled. Temporary comparison data are removed upon exit. The tests use software stream 709 only. No observation from these checks enters an inference table.

## Exact finite calculations

For each distinct integer sample drawn without replacement from the nine numbers 0 through 8, [the Python checker](check.py) visits all sample sizes from three to nine and all counts from two through n−1. These are optimizer tests. They do not require that the chosen count would meet the scan confidence target.

At an integer slice start j, the displacement is the mean of the k consecutive observations minus the full mean. On the open cell between j and j+1, the displacement sweeps the open interval between the two adjacent displacements. The hull then covers k+1 points. The checker enumerates both types of slice and reoptimizes from scratch at every displacement knot. It compares all effective entries with [the production path](../study/core.py). It repeats the hull comparisons at the rounded binary64 knot and its adjacent nonnegative floats. At zero the lower neighbor is replaced by zero.

Two reference laws make the population calculations rational. On [0,8] the checks use the uniform density and the density y/32. At c = .50 and .90 they compute the critical tolerance B for each full path. A direct search tries the fitted hulls at zero, every knot up through e and e itself, evaluating the population constraints on the closed hull. The checker requires that some such fit succeeds precisely when B ≤ e. Tested values of e include all knots, absolute population displacements, an auxiliary rational value and the finite critical tolerance with its neighboring float probes. It checks monotonicity of existence as e increases, with no monotonicity assumption on individual population labels.

Additional cases include affine transformations of samples and laws, with exact scale factors as large as $2^{700}$ and as small as $2^{-1070}$, and translation by $2^{50}$. Invalid optimizer counts, nonfinite observations, tied observations and invalid allowances exercise rejection paths. R also checks the whole-range and whole-line fallbacks and a tied sample. These checks address the distinct-sample study convention. The more general inherited R optimizer can represent ties.

### A reflection caveat

Take the four observations 0, 1, 4 and 5, k = 3, c = .50 and the uniform population on [0,8]. The zero-tilt hull [0,5] has population displacement −3/2. Two blocks of width 4 become feasible at the same budget 5/6. The left-tie convention picks [0,4] with displacement −2. Hence B = 3/2. Reflect the sample and the law. Now the left block corresponds to [1,5] in the original coordinates, which has displacement −1. The reflected critical tolerance equals 1. Both values are asserted exactly. If every winner is unique, reflecting the sample and population preserves B. A width tie can invalidate this assertion.

## Independent R comparison

[The R program](check.R) computes the entire path with the [inherited C++/GMP optimizer](../../stage3/engine/mti.R), checking ranks and first entry budgets against Python exactly. On every seventeenth grid/count case and all added edge cases it checks the two laws and both content levels with GMP rational arithmetic. This subset includes the reflection counterexample.

On separate continuous inputs, R recomputes population content and retained mean with R distribution functions. It checks the entire path, the resulting B, and the zero, two-sided and fitted-correlation fits at four scientific tolerances in corresponding response units. R solves the bivariate probability equation by integrating the correlation derivative. Python uses Owen's T. Each implementation forms its own adjusted allowance. Endpoints must match exactly on these data. Real-valued comparisons allow absolute differences below $10^{-9}$ after undoing the scale factor. The data use key [31071963, 709, law, n, 0] with law codes 1 through 5 for the exponential, lognormal, bounded match, stretched lognormal and normal. Sizes are 500 and 5,000. Each input is reflected and also rescaled by $2^{250}$ and $2^{-250}$. Transforms are additional test cases only. The bounded-match shape and the original binary64 observations are shared.

At the two-sided threshold $r_0$, implicit inversion is numerically sensitive. Expanding $\Phi(r+h)+\Phi(r-h)-1$ at $(r_0,0)$ gives $h\sim\sqrt{2(r-r_0)/r_0}$ from above. The Python checks exercise both adjacent floats at the cutoff, test this expansion at three small positive offsets and check equation residuals through $r_0+100$. Passing these tests does not certify all floating-point decisions arbitrarily near cutoffs.

## Observed results

| Check | Count |
|---|---:|
| Exhaustive and additional test paths | 1,311 |
| Initial hulls with k+1 observations | 1,197 |
| Exact reference thresholds | 5,244 |
| Infinite thresholds | 2,829 |
| Zero thresholds | 712 |
| Direct feasibility checks | 42,117 |
| Floating-budget hull comparisons | 13,122 |
| R and Python paths | 135 |
| Exact path entries compared across languages | 7,328 |
| Rational threshold comparisons across languages | 380 |
| Continuous-law population scores compared | 7,056 |
| Fitted hull comparisons across languages | 480 |

All assertions passed. The largest monitored continuous discrepancy was below $8.61\times10^{-15}$ in original units. This is an implementation check on the listed inputs. It provides no confidence bound for the Monte Carlo estimates.
