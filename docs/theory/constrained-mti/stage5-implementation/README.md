# Selecting a constrained mean-tilted interval

Stage 5 development record · 15 December 2026 · [Eight-page report source](MTI_Stage5.tex) · [Original assignment](../stage5/MTI_Stage5_Pro.txt) · [Numerical record](study/README.md) · [R example](parity/README.md)

**Decision.** Choosing an allowance from observable sample features reduced expected width at matched joint reliability in the two-law design at n = 500. Keep the learned policy as a worked example. Its larger-sample behavior and held-out failures argue against using this policy as a general default. This branch changes no manuscript, application, production protocol or earlier-stage record.

## What was compared

Use one iid sample to estimate every interval. Require the returned closed hull to retain at least 90% population mass and displace the retained population mean from the overall mean by at most a fixed absolute e. Both must hold in the same experiment. In the primary evaluation e was supplied in response units at 0.10 generating SD. Cost is the larger of the two mean widths, each standardized by its own population SD.

A fixed mixture chooses the **name of a fitting rule** independently of the observations and bootstrap seed. That rule still uses all the data. C selects among five such rules using relative width, bootstrap clipping and pilot-score leverage. The trained mapping is shared across both laws. Population information is confined to offline training, design and scoring. None of the selectors observes the success labels or recovers the SD from e. A scientific e must be specified independently in an application.

| Stream 504, 20,000 fresh samples per law | Severe lognormal | Bounded skewness match |
|---|---:|---:|
| Adaptive C joint success | .96807 | .97156 |
| Simultaneous Monte Carlo lower limit, rounded down | .96323 | .96697 |
| C mean width | 7.510 | 10.640 |
| Fixed A mean width at its own achieved reliability | 8.530 | 12.269 |
| Best five-action mixture at C's reliability, optimizing each law separately | 8.428 | 12.580 |
| Best twelve-action mixture at C's reliability, optimizing each law separately | 7.422 | 11.470 |

The last two rows allow different weights by law. The common-weight optimizations give the same **maximum** in this experiment. Against all fixed five-action mixtures required to attain C's two success probabilities, the estimated worst-law saving is 1.940 SD (15.4%). With twelve actions it falls to 0.830 SD (7.2%). The corresponding simultaneous lower limits on the population savings are 1.773 and 0.584 SD, rounded down. The LN comparison alone does not support dominance over the denser family. See [envelopes](study/envelope.csv), [paired inference](dual/README.md) and [individual-law costs](study/mechanism.csv).

**Stronger comparison.** In [40,000 further samples per law](continuum/README.md) C retained a 0.638 SD lower limit against every fixed distribution over relative positions in the guarded allowance interval plus all twelve named rules. At a flat .95 requirement the lower limit was 0.086 SD. This comparison has its own 95% Monte Carlo family. The finite and continuous experiments bound gains for these populations and comparator classes only. E, a denser adaptive rule, also passed the continuous comparison. Its lower estimated width is insufficient to establish superiority to C at equal reliability.

## Theoretical results

| Question | Result and assumptions |
|---|---|
| Which intervals were available? | [Exact path](theory/README.md) groups equal absolute displacements, initializes at the lower bound and tracks improvements in the width and start pair. The fractional zero window may span k+1 observations. No ordering of population success is assumed. |
| How short could the procedure be with knowledge of the law? | [Sharp oracle and dual](theory/README.md) integrate the quantiles of the additional width of the cheapest success, including zero costs, randomization at atoms and infinite costs. [Local limit](theory/guard.md) gives the first-order frontier at an interior strictly active optimum. |
| Which guarantees survive selection? | [Simultaneous band result](theory/guard.md) gives finite-sample content via the fixed count and joint asymptotic protection for every measurable selection in the band under the stated fixed-law conditions. The common action eventually minimizes guarded expected width at the nominal target. There is no uniform sample-size threshold or distribution-free finite-sample joint claim. |
| Can an observable rule realize the oracle? | [Information bounds and finite LP](theory/README.md) separate infeasibility, conflicting recommendations and feature restrictions. [Reflected mixtures](overlap/README.md) and an [analytic separation](overlap/separation.md) make the loss concrete. The analytic example uses changing laws outside the fixed-law theorem. |
| What is established in earlier work? | [Source-by-source review](prior/README.md) relates threshold allocation, integrated quantiles, tolerances, empirical risk constraints, testing and simulation validation to the MTI problem. Priority for the combination remains open. |

## Why the scope stays narrow

- On the bounded match at .05 SD the entire profile fell short of .95. On a different rare-shift experiment the restriction to guarded budgets removed the possibility of reaching .95. Under a stretched tail many successful actions remained, yet C fell short. [Separate stress family](stress/README.md).
- At n = 5,000 on the bounded match C averaged 12.07 SD, versus 5.44 for A. C's success was higher (.9944 versus .9834). A single branch used on every matched sample explains the width reversal. [Branch decomposition](stress/branches.csv). These are achieved rates.
- The law-informed matched cost at .95 barely changes from five actions to the entire guard (9.599 to 9.577 SD), then drops to 3.184 over the full profile. The less restrictive choices would require a new argument for keeping joint protection. The oracle does not establish that a data-only procedure can realize these gains. A future investigation should assess this issue before refining the grid or seeking confirmation.

## Audit trail

1. The [Stage 4 baseline](../stage4-implementation/README.md) at 17a34d6 passed its checks. The plan at 8a4f194 preceded the Stage 5 work. Screening retained five actions. The design at 57190b5 added a denser fixed comparison to test sensitivity to the menu.
2. The fit and validation record, chosen policies, price vectors and evaluation protocols were committed at b0b805f before fresh evaluation. The [stream 504 protocol](study/protocol.md), [stress protocol](stress/protocol.md) and [supplement protocol](continuum/protocol.md) identify the separate error families. The supplement extends the original finite-menu plan. No stress outcomes were used to refit the rules.
3. At 0c236cb the numerical study, proofs and replication scripts were collected. The stress verifier was revised to enclose the rounding of printed KL limits close to one. The supplemental code resolved a module name collision by passing the fixed design constants explicitly. These were computational corrections. No statistical threshold, price, policy, replication count or evaluation key was changed.
4. The reassignment, feasibility, branch and local-limit analyses are explanatory additions. At 0003e82 a [paired sensitivity calculation](study/sensitivity.csv) reconstructed the original contrasts and quantified the effect of caps and individual simulation draws. These checks did not drive selection. The [evidence manifest](evidence.sha256) covers the reported numerical tables, locked objects, generated figures and protocols.

## Reproducing the study

From the repository root, use a clean writable Linux checkout with Bash, GNU core utilities, Python, R with headers and gmp, g++ with C++17, and GNU MP development headers and libraries. The reference environment used Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, R 4.5.0 and gmp 0.7.5. Library versions affect hashes and can change floating-point or tied optimization results. Do not disable assertions.

~~~bash
bash docs/theory/constrained-mti/stage5-implementation/reproduce.sh --check
bash docs/theory/constrained-mti/stage5-implementation/reproduce.sh --full
~~~

The first command checks evidence, builds the inherited optimization and bootstrap libraries and runs deterministic tests. The second includes the first, then recreates the Monte Carlo tables, figures, locks and hashes in temporary directories and compares them byte for byte. The four study groups run concurrently. The [study guide](study/README.md) explains persistent caches and single runs. Raw simulation arrays, compiled libraries and generated PDFs are excluded from Git.

For the report, run these commands from this directory with a LaTeX distribution providing Latin Modern, TikZ, microtype, amsmath, amssymb, amsthm, booktabs, fancyhdr, geometry and hyperref. The two plot inputs are already tracked.

~~~bash
out=$(mktemp -d)
pdflatex -halt-on-error -output-directory="$out" MTI_Stage5.tex
pdflatex -halt-on-error -output-directory="$out" MTI_Stage5.tex
printf '%s\n' "$out/MTI_Stage5.pdf"
~~~
