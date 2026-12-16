# Reproduction record

15 December 2026. The [implementation plan](../stage9/MTI_Stage9_Pro.txt) is at 0528c23. The ancestry check for 252f01755500002aac3828b7ccf3f48f9f2102d8 passed. Work is confined to this Stage 9 directory on research/mti-stage9-allowance.

## Freeze order

1. Reproduced Stage 8 shared training, lock and evaluation files byte for byte. The Stage 8 selector called C was trained with the prior center at the coordinate origin. We call that fit C0. Capital C in a prefix such as fixC still denotes that historical selector.
2. Commit 4df9703 saved the direct solver and secondary protocol before 904. A timing check used 905. Commit a89c9cd saved the primary design and planned precision after pilot 901, before training on 902. Neither transfer results nor exploratory checks were used to change the decision gates.
3. The first training run stopped on a closed count violation. See [the key and repair](study/repair.md). The endpoint restoration change was applied before any primary test. Training restarted on the identical keys. Commit 9e97743 saved the correction and all training weights before 903. No test sample was discarded. We used 902 for 40,000 training datasets per law and 903 for 500,000 new test datasets per law. The test was not extended.
4. Commit f68cc16 saved the structural results, R interface, rational validation and secondary outputs. The remaining primary evidence includes original tables, a replay of the two parts of each paired probability contrast, numerical sensitivity checks and reports. Code additions after evaluation are identified in [the inference note](study/inference.md). They did not change the primary estimators, gates or sample sizes.

## Checks performed

Each fresh tree was extracted using git archive into a new directory and built there. For the large runs the components of the [driver](reproduce.sh) were run in separate jobs to overlap independent checks. The final short driver was also executed end to end. Durations describe this machine with other jobs active.

| Run | Evidence checked | Outcome |
|---|---|---|
| Stage 8 common design | shared_lock, shared_train, shared_test | All three identical |
| Primary 903, seven workers | 500,000 Matched in 101.08 seconds and 500,000 LN in 113.15 seconds | Both completed, no threshold ambiguity or closed count exception |
| Clean 9e97743, six workers | Train and evaluate from the frozen source, 282.54 seconds together | 2 training and 10 test files byte-identical, including input digests |
| Clean 9e97743, secondary | 180,000 distinct samples, two tolerances, shared subsets for switches of policy and coordinates | All four CSV files identical after the endpoint fix, zero ambiguous classifications |
| Fresh supplemental tree | R, pilot, binary128 challenge and exploratory random-rank study, run concurrently | R passed, pilot precision and diagnostic frequencies matched, binary128 summary and phase table byte-identical |
| Exact primary replay, six workers | 281.55 seconds, 1 million samples, 18 actions, plus 800 trained interface comparisons | All direct ranks and both input digests agreed, positive and negative parts saved |
| Independent table audit | KL inversion via bisection for each of 28 paired contrasts, absolute limits, all 6 width decisions, both orders of the decomposition, training mass and residuals | Passed, see [gates](study/gates.csv) |
| Final clean tree, short driver | 33.07 seconds, including builds, checksum verification, rational and R checks | [Transcript](checks.txt) |
| Reports | Two LaTeX passes, inspection of rendered pages, internal repository targets and page bounds | 8 report pages and 22 appendix pages. No overfull boxes or missing glyph warnings |

The numerical stress comparison switched the C++ solver from 64 to 113 significand bits on 20,000 primary samples. It verified 2,520,000 method-action combinations at fixed binary64 inputs. Some extended endpoints differed in the last few bits. All scientific classifications were unchanged. The 113-bit run was a subset check. The whole primary sample received the separate exact arithmetic check for T. See [precision diagnostics](validation/precision/README.md). Returning an endpoint at its observed value and selecting the right rank near a tie are separate issues.

The rational validation counts and transformations are exact finite grids. They do not stand for random samples. The transfer comparison and the exploratory mechanism study also have their own scopes. Do not add the number of policy combinations, replicated calculations or shared transformations to the number of independent datasets.

## Computing environment

Linux x86-64, GNU C++ 14.2.0 with GMP and binary128 support, R 4.5.0 and gmp 0.7-5, Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0 and pandas 2.2.3. The short driver needs the same R environment as the full driver. Use Pandoc 3.1.11.1 and pdfLaTeX with Latin Modern, microtype, TikZ and the other packages in the document headers to typeset the reports. The byte checks include floating-point formatting, compiler identification and LP output. Another platform or library version may require numerical comparisons. Inspect a failure before updating any reference.

The SHA-256 [manifest](evidence.sha256) covers the study scripts and results, proofs, cross-checks, driver and report sources. The README and this run record are descriptive. The generated PDFs follow the repository convention of being built from tracked sources. Administrative build products, generated samples, ignored libraries and large intermediate arrays are excluded.
