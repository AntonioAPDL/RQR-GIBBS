# Reading the outward allowance experiment

[Protocol before training](protocol.md) · [Frozen rules](locked.json) · [Statistical proof](../dual/README.md) · [Replication](../README.md)

## What a rule can see

The fitting function in [menu6.py](menu6.py) accepts one sample, a fixed count, a positive absolute tolerance, a resampling seed, a screening constant, frozen probabilities and an independent uniform variate. At the primary design n = 500 and k = 467. The supplied e is the largest internal allowance. The reported hull minimizes width subject to a constraint on the fractional window mean. The retained **population** mean is scored on the actual closed hull. See the [R interface and fallback conventions](../parity/README.md). Python's study kernel expects distinct samples with positive finite score SD. An exception stops the simulation at its input key.

The [inherited menu](../../stage5-implementation/study/menu.py) has five named positions and seven interior grid points. Let U and L denote the common and lower allowances. B is the bootstrap allowance before projection, using the larger of the common multiplier and the order statistic of rank 382 among 399 resampled roots. P is the larger of B and L.

| Label | Allowance |
|---|---|
| common, midC, project, midL, lower | U, (U+P)/2, P, (P+L)/2, L |
| grid1 through grid7 | L + j(U−L)/8 for j = 1 through 7 |
| raw, boot, zero | e, B, 0. Diagnostic endpoints only. |
| plugin | Fitted-correlation root applied to the raw pilot |
| rate | Multiply that root by 1 − min(1, a/√n), with a from [screen.json](screen.json) |
| out | Multiply that root by the ratio of raw to plugin width |

The three bits in a feature code indicate relative price (width at L minus width at U, divided by width at U) above .6228297023754852, B equal to zero, and largest absolute centered pilot score divided by the Euclidean norm above .5993941985665675. Six groups use prefixes 00, 010, 011, 100, 101 and 11. Read codes as text to retain leading zeros. Old allows the twelve original labels. Plug adds plugin. Rate and Out each add their own label to Plug. Oldfixed and fixed use one row over the Old and Out menus respectively. C and E are historical policies.

**A policy and its endpoint have different meanings.** In [results.csv](results.csv), out denotes the learned mixture, action_out always takes the relative endpoint, and projected replaces any new endpoint picked by Out with common while retaining the assignment. In the [screen](protocol.md) the movement rates .311 and .524 refer to the optimized .97 rule. The fractions .993 and .989 refer to using the relative endpoint on every draw.

## Numerical record

| Files | Interpretation |
|---|---|
| [Screen](screen.csv), [seeds](seeds.csv), [data generator](data6.py) | The master key is 31071963. Streams 601, 602, 603 and 604 use 1,000, 10,000, 5,000 and 50,000 samples per law. Inputs, bootstrap seed and final draw use distinct keys. Methods share the same observations and bootstrap. The deployment draw is integrated out for scoring. |
| [Validation](validation.csv), [candidates](variants.json), [nonzero probabilities](policies.csv) | Each class trains at four targets plus a fallback. All four six-group classes selected the .97 training target. Both one-row classes selected the same .96 grid mixture. Use the JSON locks for the full precision. |
| [Results](results.csv), [feasibility](feasible.csv), [candidate diagnostics](achieved.csv) | Joint is the probability of passing both tests. Mass measures success on content alone. Above and below are the two signed population displacement failures. Empirical measures how often the unweighted closed sample mean inside the hull exceeds the chosen displacement limit in absolute difference from the full mean. Fractional feasibility is preserved. Clip is the probability the chosen allowance is zero. Width and its quantiles are in population SDs. Lower is a primary one-sided simulation bound on joint reliability. Candidate diagnostics did not drive reselection. |
| [Contrasts](contrasts.csv) | First minus second on the same inputs. Gain and loss use independent label draws conditional on those inputs. Standard errors use integrated paired differences. d10 and d20 cap individual widths at 10 or 20 SD before subtraction. max_delete is the largest absolute change in the mean difference from dropping one dataset. |
| [Cells](cells.csv) | Here gain and loss compare Out against projection on the **same** drawn label. Above is the frequency of allowance above U. Changed records a different hull. Direct is Out minus projection. Reassign is projection minus Old. Contribution weights the conditional net difference by group frequency. |
| [Envelopes](envelope.csv), [protected contrasts](../dual/bounds.csv) | The envelope reoptimizes the class on evaluation data, giving a descriptive estimate. The primary lower limits use [prices](../dual/prices.json) frozen before evaluation. Matched requires Out's separate reliability in each law. Target95 requires .95 in each. Positive gaps favor Out. |
| [Substitutions](substitution.csv), [domain lower bounds](domain.csv), [policy limits](simultaneous.csv), [large-sample extrapolation](transfer_limits.csv) | Retrospective diagnostics. Substitution swaps only the indicated label and leaves its probabilities fixed. The domain comparison uses its own family. The large-sample coefficients use the eventual limiting row and [theory](../theory/deployment.md). The separate 605 [transfer study](../stress/README.md) measures actual performance. |

## Reading the oracle curves

[Oracle results](oracle.csv) and [frontiers](frontier.npz) permit knowledge of success on each sample. The stored arrays have keys formed by joining law and domain with an underscore. Each has two columns for required reliability and minimum empirical mean width. They include a .001 grid up to empirical capacity and the exact capacity point. The temporary full run also creates the corresponding CSV. The calculation adds to mean minimum width the integral of the lower quantiles of the extra cost to achieve success. An impossible success has infinite extra cost. A zero extra cost means that a minimum-width action succeeds.

Guard, plugin, out, rate and outer denote all winning hulls from L through U, the fitted-correlation endpoint, the relative endpoint, the rate endpoint and e, respectively. Full starts at zero and ends at e. The two names ending in _menu use only the named labels. The software verifies that no studied selector beats the corresponding oracle at its own achieved reliability on the same inputs.

The supplementary .95 oracle comparison uses .05/80 per statement across sixteen law-domain pairs. Each pair receives a two-sided empirical CDF band for the increment, two exact binomial capacity bounds and two bounded-mean limits on the capped base width, with an upper-tail allowance. If the CDF band radius is d, integration of empirical increment quantiles over [0,max(0,.95−d)] gives a lower bound. The integral from d to .95+d gives an upper bound when finite. These limits apply to the named oracle values at .95. They do not certify an implementable policy. See [calculation](evaluate6.py) and [checks](audit.py).
