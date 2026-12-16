# Choosing the allowance in a constrained mean-tilted interval

15 December 2026 · [Eight-page report source](MTI_Stage9.tex) · [Proof appendix builder](appendix.py) · [Original plan](../stage9/MTI_Stage9_Pro.txt) · [Reproduction record](reproduction.md)

**Article decision.** Lead with the constrained empirical problem and the exact connection to the midpoint penalty. The direct rule uses the original empirical path. With the same finite action menu and new training, the largest mean width decreased from 6.063 to 5.453 SD while the smaller joint success rate moved from .96021 to .95985. The reliability evidence applies to the two training populations on independent test samples. Put the numerical comparison in the supplement. Leave a default prescription for the initial allowance open.

## What to take from each result

| Question | Result | Evidence |
|---|---|---|
| What does the prior do? | With the external center transformed along with the observations the mode is equivariant as a set. Fixing zero while translating the data changes the nominal band. Centering at the sample mean removes this part exactly. | [Graph and proof](theory/exact.md), [transformations](transfer/transforms.csv) |
| What is being selected? | The direct correction T traverses a contiguous range of allowances on the empirical path. At high retained fractions an expansion admits at most one more block on each side. The centered fit C can extend a root through a gap. | [Finite-sample bounds](theory/exact.md), [rational examples](theory/exact_examples.py) |
| Does this improve the asymptotic guarantee? | Under the earlier guard assumptions it preserves the first-order lower bound. The local minimax limit is unchanged. A two-sum approximation can improve agreement for deterministic budgets. | [Proofs, heavy-tail counterexample and shrinking tolerance](theory/limits.md) |
| Can individual fits still disagree? | Yes. At fixed zero budget their limiting agreement can be zero. At a strictly active positive budget it can be one even for a skew law. | [Random rank and spacing argument](mechanism/README.md), [exploratory calculations](mechanism/phase.csv) |
| What did training add? | Holding the empirical fit fixed, switching to the old midpoint selector increased both width and success. The change of fit reduced both. The division of the net gain depends on the order of the two changes. | [Matched](study/Matched_decomposition.csv), [LN](study/LN_decomposition.csv) |
| Can T replace centered C? | Both frozen and refitted comparisons met their prespecified noninferiority margins. Under fixed probabilities T lost some reliability. Wider individual LN intervals remain possible. | [Criteria](study/protocol.md), [gates](study/gates.csv), [tail sensitivity](study/inference.md) |
| Can an analyst dispense with training? | At .10 SD, T(0) passed all twelve transfer cells at high cost. Two nonzero prescriptions failed on all three heavy right tails even at 5,000. At .05 SD and 500, T(0) failed on four of six laws. | [Transfer](transfer/README.md), [full table](transfer/standalone.csv) |

## The controlled comparison

Let $e$ denote the scientific tolerance in response units. Given nominal action $0\le b\le e$, compute the empirical displacements $g(-b),g(b)$ compatible with the centered midpoint equation. The returned T interval is the narrowest empirical hull at allowance $\min(e,\max(-g(-b),g(b)))$. An unrestricted empirical selector can reproduce this exactly. A fixed independent prior is meaningful for the original generalized Bayesian mode at given inputs. The centered construction uses a sample-dependent constraint and the trained final decision uses offline optimization.

Mean width in generating SD and probability of simultaneous content at least .90 and absolute displacement at most .10 SD. The entries condition on policies trained with target .96. All training and evaluation use n=500, k=467.

| Fit | Matched width | Matched success | LN width | LN success |
|---|---:|---:|---:|---:|
| E, original path at nominal action | 6.063 | .96021 | 5.169 | .96057 |
| C0, archival zero center | 5.576 | .96003 | 4.820 | .96081 |
| C, sample mean center | 5.572 | .95979 | 4.840 | .96060 |
| T, direct | 5.453 | .95985 | 4.811 | .96071 |
| T1, single winning sum | 5.432 | .95988 | 4.805 | .96075 |
| EP, enlarged menu | 5.582 | .95990 | 4.862 | .96077 |

T1 is descriptive. It can change width under reflection if tied baselines are always resolved to the left. EP has twice the action count. The primary width contrast is paired within population. The larger trained width fell by 10.1% compared with E. The reduction was 6.9% on LN. At the additional training levels .955 and .965 the largest T widths were 5.291 and 5.618 versus 5.871 and 6.282 for E. We retained the original .96 comparison.

The observed mean signed displacement under trained T was −.05163 SD on Matched and −.04265 SD on LN. Most failures were below the lower mean boundary. For the historical midpoint probabilities, changing from C0 to C added .04928 and .05945 SD in width and .00128 and .00228 in success, respectively. Those changes are smaller after refitting. The observed C and C0 agreement fractions at the shared action were .835 and .816. An opportunity to move a root is not a mandate to do so.

## Evidence index

- [Primary lock](study/protocol.md), [training feasibility and duality](study/training.csv), [fitted weights](study/lock.csv), [all training targets on test](study/frontier.csv).
- [Matched rates](study/Matched_rates.csv), [LN rates](study/LN_rates.csv), [paired contrasts on Matched](study/Matched_contrasts.csv), [paired contrasts on LN](study/LN_contrasts.csv), [paired positive and negative parts](study/parts.csv). Blank width limits denote descriptive contrasts.
- [Mechanism on Matched](study/Matched_diag.csv), [mechanism on LN](study/LN_diag.csv), [Matched tails](study/Matched_tails.csv), [LN tails](study/LN_tails.csv). Diagnostics use the old C selector. The certificate column compares exact-in-working-precision centered and uncapped empirical widths. The equality columns compare returned endpoints. The gap is measured before clipping. The off-path flag compares the pair with the earliest closest-width empirical projection, meaningful for C and C0. For these continuous samples tied-width ambiguities are exceptional.
- [Planning](study/precision.csv), [retrospective pilot diagnostic](study/power.csv), [statistical calculations and limits](study/inference.md). The uniform tail sensitivity and pilot pass frequencies were added after the design lock. The original analysis and probabilities are unchanged.
- [Precision counterexample](validation/precision/README.md), [training correction](study/repair.md), [exact comparisons](validation/README.md), [independent implementation](R/README.md). The C++ study engine accepts distinct sorted binary64 observations. Its floating-point decisions are not universally exact.

## Running a decision

With R and gmp installed, from this directory run the following.

~~~r
source("R/mti9.R")
mti9_fit(c(0,1,4,7), k=2, b=0, e="1/2")
~~~

This example is algebraic. For the study counts and training-free budgets see [R usage](R/README.md). To use the fixed Stage 9 research policy, build the Stage 4 bootstrap library and call the [Python interface](study/apply9.py).

~~~bash
bash ../stage4-implementation/study/build.sh
cd study
python - <<'PY'
from apply9 import apply
import numpy as np
rng = np.random.default_rng(193)
x = rng.lognormal(0, 1.25, 500)
print(apply(x, e=.42, bootstrap_seed=461, u=rng.random()))
PY
~~~

The data must be finite with n=500. The caller supplies e and independent randomness. All observations enter the fit. The returned options expose the selected group and randomization. The reported radius is rounded for display only. Integer arithmetic selects the ranks at the binary inputs. Training features and pilot budgets are numerical. A fallback to the closed sample range in the research interface is flagged. Never attribute the primary success probabilities to a fallback, a different tolerance, a rounded or dependent dataset, or a new population.

## Rebuild

Use a writable checkout with [the listed tools](reproduction.md). Run the commands in this directory.

~~~bash
bash reproduce.sh --check
JOBS=6 bash reproduce.sh --full
python appendix.py MTI_Stage9_Proofs.tex
for doc in MTI_Stage9 MTI_Stage9_Proofs; do
    pdflatex -interaction=batchmode -halt-on-error "$doc.tex"
    pdflatex -interaction=batchmode -halt-on-error "$doc.tex"
done
~~~

The checks and scripts refer to earlier stages by relative path. Retain the repository layout. Simulation outputs consist of deterministic keys, rules, summary statistics, uncertainty tables and diagnostics. The full run regenerates the observations in temporary storage and does not require a raw observation archive. No application, paper, posterior or additional prior search was undertaken.
