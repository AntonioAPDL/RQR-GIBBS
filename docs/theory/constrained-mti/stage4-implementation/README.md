# Joint reliability of constrained mean-tilted intervals

Stage 4 development record, 15 December 2026. [Report source](MTI_Stage4.tex) · [Original assignment](../stage4/README.md) · [Stage 3 results](../stage3/RESULTS.md) · [Frozen replication protocol](study/protocol.md) · [R example](parity/README.md).

**Recommendation for the paper.** Lead with the minimum-width decision under a retained-mean constraint, the exact empirical profile and its joint asymptotic law. Keep the finite-sample content guarantee. Give the feasibility and information limits their own place immediately after it. Neither a bootstrap adjustment nor knowledge of the global variance justifies promising 95% joint success to an analyst with a single sample.

## The question

Let $I$ be a reported closed interval, $p_F(I)=P_F(X\in I)$ and $D_F(I)=E_F[X\mid X\in I]-E_FX$. Across independent training samples the target is

$$
P_F\{p_F(I)\ge c,\ |D_F(I)|\le e\}\ge\gamma .
$$

Fix the content c, absolute tolerance e and confidence $\gamma$ before fitting. The primary experiment uses .90, .10 population SD in response units, and .95. Read the three probability statements in order.

1. The [simultaneous count](../stage2/scan.md) protects content for **every** qualifying interval. This leaves the sample available for width minimization and mean adjustment.
2. The [feasibility calculation](feasibility/README.md) asks if **any** qualifying interval inside the sample range can satisfy both requirements with the law known. A larger count can make success harder by restricting tail removal.
3. The [two-law result](stress/barrier.md) asks if **one rule** can succeed when the law is unknown. Even when the answer to the preceding question is favorable for both populations, an unseen tail can prevent reliable selection.

## Claim ledger

| Finding | Evidence and limits | Decision |
|---|---|---|
| A closed count protects content after selection | [Finite-sample theorem](../stage2/scan.md) under iid sampling, valid counts and fallback | Retain. Use the actual closed count. |
| The extreme retained means give a sharp probability of existence | [Proof and outward bounds](feasibility/README.md) for interpolation within the observed span. Observed endpoints require an additional argument. | Retain with explicit action class. |
| At .10 SD, 27 of 108 cells are impossible under the count and range. At .05 and .20 the counts are 39 and 3. | [324 numerical enclosures](feasibility/bounds.csv) and observed-pair constructions. Attainability with knowledge of F does not imply a narrow MTI fit. | Keep excluded designs as negative controls. Separate forced, nearly forced and flexible designs. |
| Variance alone cannot identify the consequential tail | [Finite two-law theorem](stress/barrier.md) and [rational checks](stress/barrier.py). At n=200 the known-sign lower bound exceeds .9674 and the unknown-sign worst-case upper bound is below .9453 for every in-range rule. | Include. Extrapolation and directional outside evidence change the problem. |
| A centered, studentized pilot-score bootstrap has a pointwise justification | [Proof](theory/README.md) at fixed e. Fixed B gives a mixture at strict activity. Growing B recovers the common first-order limit. At contact distinguish bounds from equality. | Keep as a comparator. No second-order or finite-sample joint claim. |
| External global variance can stabilize the fitted scale | [Variance identity and rate](theory/README.md). Consistency suffices for first order. Estimating the within-interval component at strict activity incurs root-n error under the stated assumptions. | Separate from the one-sample method. Require a scientifically supported source. |
| Neither adjustment works uniformly over finite-variance laws | [Poisson mixture argument](theory/mixtures.md) and [resampling limit](theory/bootstrap.md). Upper and lower rare-event sequences reverse the relative performance. | Report as limits along changing laws. Preserve the fixed-law theorem. |
| A variance bound permits finite-sample certification with a full-line fallback | [Conditional tests and selection proof](prior/bound.md). Requires a known bound and a larger action space. The stated test can be unable to certify any sample pair at ordinary ranges. | Defer as an operational method. Never condition the guarantee on a finite return. |
| Bootstrap gains repeat on the four development laws | [Paired tables](study/README.md), [error decomposition](audit/README.md) and [stress panel](stress/README.md). Joint reliability and width vary with law and allowance. | Keep as development evidence. No confirmatory or optimality claim. |
| Returning to common on clipping saves width at little cost across budgets | [Fresh exploratory counterexamples](study/switch.csv) at .05 SD | Reject the general recommendation. |
| An accurate external variance can be replaced by any reference aggregate | [Tail drift and pooling](study/cells.csv) give materially different results. | Reject. Count additional data and justify the reference population. |
| The precise feasibility reduction may be distinct from earlier tolerance-set methods | [Prior art by theorem and scope](prior/README.md), with explicit access gaps | Priority remains open. Credit the established building blocks. |

## Paired development evidence

We preserved the design at 8138572 and froze the rules at 73d553b before using stream 412. The fresh primary sample comprises 2,000 independent replicates in each of eight cells. Each entry gives joint success followed by mean width in population SDs. Known variance is an extra-information comparison. The lognormal numbers are log SDs. The bounded match has the same population skewness as the severe lognormal.

| Population | n | Common | Bootstrap | Zero fractional tilt | Known variance |
|---|---:|---:|---:|---:|---:|
| Lognormal 1.25 | 500 | 89.90% (6.64) | 94.60% (8.35) | 99.35% (9.29) | 98.35% (5.66) |
| Bounded match | 500 | 85.10% (9.63) | 91.55% (12.24) | 99.25% (13.55) | 97.80% (9.06) |
| Lognormal 1.25 | 5,000 | 93.45% (2.88) | 95.20% (2.99) | 99.55% (6.34) | 96.60% (2.88) |
| Bounded match | 5,000 | 92.70% (2.95) | 95.50% (3.16) | 99.50% (12.90) | 96.10% (2.92) |

At 500 observations from the severe lognormal, bootstrap gained 97 and lost three successes compared with common. The difference was 4.70 percentage points (paired SE .49), at an additional mean width of 1.7145 SDs (SE .0619). Its 90th percentile width grew from 11.89 to 18.77. The pointwise 95% simulation interval for bootstrap success was 93.52–95.55%. For the bounded match the corresponding interval was 90.24–92.73%. Simple empirical balance is often expensive, particularly at 5,000. It targets a different population decision.

The [mechanism experiment](audit/README.md) holds the optimal population interval fixed when estimating the scale. Most of the severe-law loss is already present there. On the other hand, changing the internal allowance along the whole empirical curve revealed a successful choice in at least 99.7% of draws in each of the eight primary cells. That diagnostic uses unavailable population information. A prospective selector would have to estimate which choices are safe.

**What remains open.** A scientifically justified tail restriction or independent information on tail direction could improve that selection. A new protocol would have to specify the restriction, a tolerable success shortfall and a width criterion before testing it. Compare at matched reliability and total data, preserve reflected and rare cases, and reserve new streams. Do not combine the primary fixed allowance with a random standardized allowance. No manuscript changes, application work, historical replacements or confirmatory simulations are part of this stage.

## Verification

Run from the repository root on Linux in a clean writable checkout. Use Bash, GNU core utilities, g++ with C++17 and GNU MP headers and libraries, R with headers and package gmp, and Python with NumPy, SciPy and pandas. Verified with Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, pandas 2.2.3, R 4.5.0 and gmp 0.7.5. See [Stage 3](../stage3/RESULTS.md) for the preceding checks. Serialized chunk digests and floating tables are version-sensitive.

    bash docs/theory/constrained-mti/stage4-implementation/reproduce.sh --check
    bash docs/theory/constrained-mti/stage4-implementation/reproduce.sh --full

The quick check verifies evidence hashes, builds the shared libraries, checks restart behavior, the root kernel, the R interface, analytic calculations and table invariants. The full run additionally regenerates the simulations and enclosures, compares tables and checks the [cross-language results](parity/README.md). It uses several parallel processes and disposable trusted caches. Run it in a spare checkout because some scripts rewrite the checked tables before comparing final hashes. The full run also compares four overlapping methods across 64,000 study and audit records. Both workflows share the Stage 3 hull optimizer. The R/GMP comparisons provide an additional implementation check on a subset.

To build the seven-page report, change to this directory and run the following twice with the packages in the preamble installed.

    pdflatex -halt-on-error -interaction=nonstopmode MTI_Stage4.tex

The distributed standalone source embeds the generated figure in place of the input directive. Heavy traces, compiled libraries and PDF builds stay outside version control.
