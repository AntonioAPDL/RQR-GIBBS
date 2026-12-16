# Scalar MTI in R, Stage 3

From the parent directory, with R and its headers, the R package gmp, a C++17 compiler and the GNU MP C/C++ headers and libraries on Linux, run

    bash engine/build.sh
    Rscript --vanilla engine/example.R

The [example](example.R) uses a deterministic grid. It checks that the final fit at count 467 has endpoints at ranks 22 and 489 and therefore includes 468 observations. The fractional weights still add to 467. The script separately evaluates content and displacement under a specified population distribution. It also compares rational results between backends.

## Entry points

Start with `source("engine/mti.R")` in a fresh R session. The file loads the local shared library and the unchanged Stage 2 routines. Pass original observations or a prepared sample. Use `backend="reference"` consistently for the reference path, including preparation. The default is `"fast"`. Both paths use the same count, Gaussian constants and numerical influence calculation. Only the exact optimization paths differ. The test suite also runs the original Stage 2 procedure on its own.

| Call | Meaning |
|---|---|
| `p <- mti_prepare(y)` | Sort and construct prefix sums and tie boundaries once. Prepare in each process. A saved native pointer cannot be restored from disk. |
| `mti_fit(p, mass, epsilon="0.1")` | Narrowest fractional hull with absolute empirical tilt at most epsilon. The mass is measured in observations, with 1 < mass ≤ n. Use Inf to remove the bound. |
| `mti_fit(p, mass, tilt="0")` | Minimum-width fixed-tilt fit. An unattainable tilt raises an error. |
| `mti_ordinary(p, k, "0.1", at_least=TRUE)` | Require the ordinary mean of the inclusive hull to satisfy the allowance. Set at_least to FALSE to require exactly k observations. An infeasible exact count returns NULL. |
| `mti_batch(p, k, c("0","0.1","1/4"))` | Evaluate a few budgets on one prepared sample without building a frontier. |
| `mti_frontier(p, mass)` | Return the zero-budget solution followed by changes at increasing inclusive thresholds. |
| `mti_weights(fit, n)` | Reconstruct positive slice weights, with zeros elsewhere, in sorted order. A tied endpoint includes every copy in the closed count. |
| `mti_count(n, "0.90", "0.95")` | Least qualifying exact scan count or NA. Fix the design before observation. |
| `mti_margin("0.90", "0.95", rho=0)` | Common multiplier at zero correlation, otherwise solve the bivariate Gaussian equation. Use `mti_clear_cache()` to clear design constants and counts. |
| `z <- mti_infer(p, "0.1", content="0.90", level="0.95")` | Common absolute adjustment. Read `z$status`, `z$reason`, `z$k`, `z$fit` and `z$joint` first. |
| `mti_evaluate(z$fit, F, M, mu, content, epsilon)` | For continuous laws supply the CDF and partial first moment E[X 1(X≤x)], the true mean and population thresholds. This convenience method uses double differences. Use separate survival and partial-tail functions when cancellation matters. |

Use finite numeric vectors for the **exact represented binary values**. Supply intended decimals or rational numbers as plain strings, for example "0.90" or "9/10". Scientific notation in strings is unsupported. GMP bigq and bigz inputs also work. The fit returns exact lower and upper endpoints, width, mass, fractional start measured from zero, tilt, closed count and shift. The first and last indices in a simple fit are one-based closed ranks, including all ties. A singleton records the width infimum under a distinct-root formulation. After rounding any endpoint for downstream use, check membership and the required count again.

## Optimization and numerical scope

The kernel represents each observation as an integer over a common denominator, choosing the minimal power of two for binary data and the least common multiple for rationals. It uses arbitrary-precision operations. With mass A/B, the deficit of a block of ceil(A/B) points is (B ceil(A/B) − A)/B. Removing this weight at the right and then at the left generates the two ordered knot grids. Within a piece, the retained moment is affine and the hull is fixed. Compare knots and the interpolated zero, or solve the affine equation for a supplied tilt. Ties favor smaller width, smaller lower endpoint, smaller absolute tilt and earlier start in that order. A frontier merges the two sides of zero in order of absolute tilt. For ordinary means the lower displacement condition becomes easier as either endpoint moves right. The least feasible right index for that condition can fall as the left end advances. The increasing count floor then takes over. The scan visits a linear number of positions after sorting. Costs exclude bit complexity and R materialization. See the [finite-sample optimization argument](../../stage2/empirical.md).

Inference requires 1/2 ≤ content < 1 and 1/2 < level < 1. The default uses the pilot's closed membership and an influence SD with divisor n. Options are `rule="content"` for the raw budget, `"plugin"` for a correlation-specific root, and `"local"` for the experimental two-sided margin. The local rule supports only absolute fractional fitting. It fits zero at or below its numerical threshold and flags strict shortfalls separately. Select `ordinary=TRUE` to enforce observed balance on both passes. `units="sd"` or `"clipped_sd"` interpret the allowance as a multiple of estimated SD, with the scale term included in the score. Clipping restricts the scale calculation only, using radius clip times n to the one-quarter times the IQR around the median. See [absolute](../../stage2/joint.md), [standardized](../../stage2/standardized.md) and [local](../../stage2/local.md) assumptions before interpreting these options.

The exact integer numerator of a deviation is formed before dividing by the sample size and a power of two. GMP converts the normalized ratios toward zero. R uses extended reductions where available, maximum-scaled sums of squares, numerical integration and scalar roots. One computed binary64 inward step in normalized units is treated as exact for subtraction from the budget. The comparison at a local threshold uses the computed binary64 cutoff scaled by the same power of two. There is no arbitrary tolerance in the subsequent hull search. These conventions give an exact decision at the supplied numerical budget. They do not certify correct rounding of analytic Gaussian constants. The pilot, margin, influence SD, orientation, correlation, effective budget and clipping fields apply when computed. The envelope of allowed inputs for exact optimization is wider than for numerical inference.

An unavailable count returns the full real line of infinite width. At k=n the sample range is returned. A tied or full pilot, a zero allowance or the content rule gives count-only status. For a degenerate standardized scale, loss of order on distinct normalized observations, overflow, or invalid roots, the wrapper stops explicitly. Preserve errors in trial denominators. A reference call cannot repair a floating-point limitation common to both wrappers. For any failed sample, preserve its lossless input, model arguments, toolchain and failure message before analysis. The finite-sample protection concerns content under iid sampling. Choosing a budget from the frontier does not transfer any fixed-budget inference for the mean to that choice.
