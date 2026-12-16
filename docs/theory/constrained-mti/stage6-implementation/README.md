# The cost of joint reliability on the constrained MTI profile

15 December 2026 · [Report source](MTI_Stage6.tex) · [Stage 6 assignment](../stage6/MTI_Stage6_Pro.txt) · [Numerical record](study/README.md) · [R example](parity/README.md)

**Research decision.** Retain the fitted-correlation correction as the first-order benchmark. At n = 500, allowing some samples a larger internal displacement reduced the larger mean width across the two primary populations by an estimated 27.2% at matched reliability. The experiment supports enlarging the range of choices in that design. The relative-width formula has no demonstrated advantage over the simpler rate expansion. Both learned policies require further work before use outside the training design.

The scientific tolerance e remains fixed in response units. Every interval uses the entire iid sample. Success requires both population content of at least c and retained population mean within e of the overall population mean on the same returned hull. Cost is expected width in population SD units, maximized across the two laws. The law is used for offline design, training and evaluation. No population label, score error or population SD is supplied to the deployed selector.

## Which claims survive the checks?

| Status | Finding | Record |
|---|---|---|
| Proved | At an admissible scan count, the finite-sample **content** guarantee holds simultaneously after selection. Under the specified regularity conditions, the enlarged band has pointwise **asymptotic joint** reliability at least γ. Strict interior activity gives equality for the simultaneous event. | [Theorem A and expansion](theory/guard.md) |
| Proved | Among full-sample choices on this fixed-count profile, the sharp first-order local minimax cost above the raw fit is the fitted-correlation root in normalized units. The bound covers randomized choices. It requires reliability along each fixed local alternative. | [Decision problem and explicit order of limits](theory/minimax.md) |
| Proved | A matching upper limit on cost and lower limit on reliability along every fixed local alternative force the multiplier to converge to that root. The cost lower bound alone does not force convergence. | [Equality proof](theory/minimax-uniqueness.md) |
| Proved with a moment qualification | The ordinary fitted root attains the expected-cost bound with a finite absolute moment of order 5/2. A theoretical switch to the raw fit on exceptionally large ranges suffices with a finite second moment. This switch was excluded from training and evaluation. | [Uniform integrability and Pareto example](theory/guard.md) |
| Refuted | Pointwise optimality without regularity fails. A rule keyed to a single law can do better there. Finite shift grids can hide violations between grid points. | [Counterexample](theory/minimax.md) and [Gaussian controls](local/README.md) |
| Numerical | The fitted correction recovers 0.639% and 0.587% of the leading common-to-oracle gaps. These are asymptotic coefficients. | [Constants](theory/constants.csv) and [independent integrations](theory/checks.py) |
| Monte Carlo | The primary matched comparison favors Out over every randomization in the old six-group, twelve-action class. The two generating laws and frozen policy define the scope of the confidence statement. | [Prespecified tests](study/protocol.md), [proof](dual/README.md) and [limits](dual/bounds.csv) |
| Refuted for the frozen mapping | The relative policy fails the .95 target in four of twelve transfer settings by simultaneous upper limits. At n = 5,000 the bounded-match cost reverses even without an outward move. None of the six frozen mappings attains the sharp leading cost under continued transfer at strict activity. | [Transfer tests](stress/README.md) and [limiting behavior](theory/deployment.md) |
| Open | General finite-sample control of displacement, an advantage of relative over rate expansion, and priority of the combined MTI theorem remain unresolved. | [Literature audit](prior/README.md) |

## Main experiment

At n = 500, k = 467, c = .90 and γ = .95, e was supplied as a fixed absolute number equal by design to .10 generating SD. LN is a severe lognormal and Matched is the bounded distribution matched on skewness. The same rule is used for both. These are the results on 50,000 fresh paired datasets per law.

| Frozen policy | LN success | LN mean width | Matched success | Matched mean width |
|---|---:|---:|---:|---:|
| Old | .96962 | 7.239 | .97300 | 10.257 |
| Plug | .96958 | 7.226 | .97294 | 10.235 |
| Rate | .96958 | 5.872 | .97262 | 7.301 |
| Out | .96907 | 6.106 | .97204 | 7.454 |

These rows report each policy's own success. For **matched reliability**, optimize over all old probability rows subject to attaining Out's two success probabilities. The estimated optimum is 10.237 SD against 7.454 for Out. The primary simultaneous 95% lower limit for the saving is 2.591 SD. Requiring only .95 from the old class still gives a lower limit of 2.354 SD. Against the rate class the matched lower limit is −0.384 SD. The rate policy also uses the trained groups. Only its additional multiplier reduction is deterministic given n and the screening constant.

Most savings arise in a group with a clipped bootstrap allowance and one large centered score. Reassignment elsewhere recovers most of the reliability spent on outward moves. Under a smaller scientific tolerance the same group becomes much more common and the policy loses reliability. See [group contributions](study/cells.csv), [paired sensitivity](study/contrasts.csv) and [transfer branches](stress/branches.csv).

## Audit and replication

1. The [Stage 5 record](../stage5-implementation/README.md) at ab03c8e passed its checks before the new experiments. Its direct child 887965c recorded the Stage 6 plan.
2. Commit c2c6560 recorded the screen, selection protocol and transfer design before training. Commit db3ddf9 froze the six rules, prices and test code before the fresh evaluation and transfer runs. Commit 8d197f0 contains the tested study and numerical evidence. A clean checkout reproduced the full experiment, including byte comparisons of the tabulated results, policy locks and prices.
3. The domain-wide bound, action substitution and extrapolation of frozen policy rows are additional analyses. The primary 95% family, supplementary families and transfer family are separate. Only the primary comparison was used to decide whether to claim an improvement. No transfer result was used to tune the policies.
4. The [evidence hashes](evidence.sha256) cover the numerical record and protocols. The [R and Python checks](parity/README.md) distinguish shared arithmetic from independent calculations. The research branch changes no manuscript, application or earlier-stage record.

Run from the repository root in a writable Linux checkout. Use Bash, GNU core utilities, g++ with C++17, GMP development libraries including gmpxx, R development headers, R with gmp, and Python. Reference versions were Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, R 4.5.0 and gmp 0.7.5. Library versions can affect numerical ties and byte comparisons.

~~~bash
bash docs/theory/constrained-mti/stage6-implementation/reproduce.sh --check
bash docs/theory/constrained-mti/stage6-implementation/reproduce.sh --full
~~~

The first command checks hashes, builds the inherited exact optimizer and bootstrap kernel, and runs deterministic and numerical tests. The second includes those checks, trains again, compares the locks before scoring, rebuilds the simulation tables and graph in temporary storage, runs the full deployment checks and compares outputs with the repository. It requires no downloaded data. Large per-sample arrays and compiled libraries are excluded from Git.

For the reports, work in this directory with Pandoc 3.1.11.1 and pdfLaTeX including Latin Modern, microtype, TikZ, amsmath, amssymb, amsthm, hyperref, xcolor, geometry, booktabs and fancyhdr. The chart is already tracked. The appendix generator typesets the five linked proof documents.

~~~bash
d=$(mktemp -d)
python appendix.py "$d/MTI_Stage6_Proofs.tex"
for i in 1 2
do
  pdflatex -halt-on-error -output-directory="$d" MTI_Stage6.tex
  pdflatex -halt-on-error -output-directory="$d" "$d/MTI_Stage6_Proofs.tex"
done
printf '%s\n' "$d"/*.pdf
~~~
