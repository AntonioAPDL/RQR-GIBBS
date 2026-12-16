# Stage 6 R interface and independent checks

These research procedures fit all observations with a fixed positive allowance in response units, c = .90 and confidence .95. The learned probabilities are specific to the [simulation design](../study/protocol.md). The scan protects population content under its original assumptions. There is no finite-sample joint guarantee on new populations.

Run from the Stage 6 implementation directory with the [Stage 5 prerequisites](../../stage5-implementation/README.md).

    bash ../stage3/engine/build.sh
    bash ../stage4-implementation/study/build.sh
    python parity/check.py --smoke
    python parity/check.py --deploy

## Example in R

In a fresh session use the following deterministic grid to reproduce one decision.

    source("parity/mti6.R")
    x <- (seq_len(500)/500)^2
    pol <- mti6_policy("out")
    ans <- mti6_select(x, .01, seed=c(12345,0), u=.3, policy=pol)
    ans[c("status","k","code","action","rho","tau","R")]
    c(ans$fit$first,ans$fit$last)

This example gives k = 467, cell 010, the plugin action and inclusive ranks 22 to 489. The closed hull has 468 observations, while the fractional weights sum to 467. These are computational checks. In a repeated-sampling experiment use an independent bootstrap seed and an independent uniform variate u on [0,1) per dataset. Supply the seed as two integers in [0, 2^31), low word first. Read status before using the returned fields. A tied sample, forced range or full pilot can trigger a count-only return. If no count qualifies the inherited fallback is the whole line. A numerical exception is a failed return.

The [frozen export](policies.csv) provides old, plug, rate, out, oldfixed and fixed. These names denote policies. A policy can choose any action with positive probability in its current cell. In particular, selecting the out policy does not force the out endpoint. For direct comparison of fits on the same sample, use

    m <- mti6_menu(x, .01, seed=c(12345,0), a=pol$a)
    if (m$status=="adjusted") {
      print(sapply(m$budgets,as.numeric))
      print(sapply(m$fits,function(f) as.numeric(f$width)))
      print(mti6_choose(m, mti6_policy("rate"), u=.3)$action)
    }

The [R implementation](mti6.R) reuses the [previous menu](../../stage5-implementation/parity/mti5.R) and [GMP optimizer](../../stage3/engine/mti.R). The constant a comes from the pooled screen. For rho the pilot uses closed membership, the retained mean displacement from the full sample mean, score SD with divisor n and the nominal content. R evaluates the Plackett integral and solves for the multiplier. Python uses Owen's T. Each implementation caps it above at the common multiplier. R computes a normalized inward step in floating point, then subtracts it with rational arithmetic. For the relative extension it directly uses the ratio of exact raw to plugin widths converted to a double. Python constructs floating budgets and applies exact comparisons at those inputs. Thus parity near a budget threshold needs a separate check with identical supplied budgets. Fixed numerical tolerances do not establish vanishing error in an asymptotic theorem.

## What was checked

- [check.py](check.py) uses software stream 609. Each of the four Stage 3 populations contributes six samples of each size 500 and 5,000. The scientific allowance is .10, .05, .20, .10, 1e−8 or 2 population SDs. Two additional LN inputs at n = 500 and .10 SD use keys 1024 and 1068. These were chosen by feature code solely to exercise the two unvisited cells 101 and 110. Each sample is also reflected, rescaled by 2^250 and 2^−250 and transformed by 2x+4, scaling the allowance accordingly. These transformations supply checks only.
- The lattice and squared lattice at n = 128 add tied knot magnitudes, tied widths, the nearest binary64 value to each positive knot and both adjacent floats, including reflected inputs. A tie in width uses the lower start. A reflected input with tied minima can choose a different minimizer. The inherited [small-case tests](../../stage5-implementation/parity/README.md) independently enumerate exact rational fractional starts.
- [check.R](check.R) compares all eighteen labels at the supplied budgets and at independently calculated ones. For each of six domains it checks every rational witness exactly, including the first admissible hull at the lower limit. It independently scores every full-path winner on the continuous samples, comparing mass, signed displacement and the three threshold decisions. Counts of witnesses include repeats across domains and transforms. Nine correlation probes include zero and a value within 1e−12 of one. Tests also check identical widths, both extremes of the deterministic discount, malformed constants and fallback behavior.
- The deployment run uses [locked probabilities](../study/locked.json) and the [screen constant](../study/screen.json). It regenerates the export in temporary storage and verifies identical bytes. The command to refresh the CSV intentionally is python parity/export.py. Tests compare feature cells, action probabilities, decisions and physical endpoints, with 24 additional synthetic equality and randomization checks. Python and R share the resampling kernel. The [Stage 4 test](../../stage4-implementation/parity/README.md) covers the kernel independently.
- The smoke test uses a = 2.5 and no trained policy. The deployment check uses the actual screen constant and frozen policies. Rank, witness, indicator and action comparisons require exact agreement. The absolute tolerance for continuous comparisons is 1e−9 after scaling.

**Observed results.** All eight cells were visited. Across 292 transformed and synthetic inputs the two implementations agreed on 5,256 fits using their own budgets, 5,256 fits at shared budgets, 80,757 rational witnesses, 22,300 population scores and 1,752 policy decisions. The largest monitored continuous discrepancy was below 8.22 × 10⁻¹⁵. Agreement on these inputs does not guarantee identical decisions arbitrarily close to a discontinuity.
