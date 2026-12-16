# When is mean protection attainable?

15 December 2026 · [Assignment](../stage7/MTI_Stage7_Pro.txt) · [Eight-page report source](MTI_Stage7.tex) · [Study guide](study/README.md) · [Literature audit](prior/README.md)

The shortest fractional MTI fit has two distinct restrictions. A scientific tolerance e specifies how far the retained **population** mean can differ from the overall population mean. An internal allowance b bounds the displacement of an empirical window of weight k. The analyst can vary b between zero and e on the full sample. We ask whether any such choice can meet both population requirements often enough.

**Decision for the paper.** Include the local feasibility boundary alongside the Stage 6 cost at strict activity. Present the full profile as a way to diagnose failure on specified populations. Keep the fitted adaptive policies as limited examples. The exact empirical path differs from the manuscript's ECM search and posterior screening. The new joint statements cannot be assigned to the existing procedure without an additional argument. No manuscript, application or earlier stage has been changed.

## Results and scope

| Evidence | Conclusion |
|---|---|
| [Finite path identity](theory/oracle.md) | Each sample and known population give one critical tolerance B. Its CDF is exactly the highest attainable reliability on that path. This includes the fractional starting hull and simultaneous knots. |
| [Local minimax theorem](theory/minimax.md) | With $r=\lim\sqrt n e_n/v$, the zero fit attains $\Phi(z)[2\Phi(r)-1]$ against increasingly rich finite sets of local perturbations. The upper bound applies to arbitrary randomized interval choices with the stated empirical count cap. It does not require stability of the chosen multiplier. |
| [Known-law limit](theory/oracle.md) | At a smooth MPI with nonzero width slope, knowledge of the population allows $\Phi(z)[\Phi(r)+\Phi(2r)-1]$. At the primary c and confidence the .95 roots are 2.00106 for the local minimax curve and 1.69501 for the oracle. Neither is a finite-sample cutoff. |
| [Stationary limit](theory/stationary.md) | A zero slope under the specified smoothness gives a different oracle law involving last records of two Brownian motions. The curve crosses the nonstationary curve once. [Bridge checks](theory/brownian.md) give a separate numerical evaluation. |
| [Simulation](study/capacity.csv) | At n = 500 and .05 SD the full profile fell below .95 on the bounded match and the severe lognormal. A separate [range calculation](theory/range.md) shows that staying inside the sample range alone need not force such low reliability. |
| [Seven-law comparison](family/README.md) | At n = 200,000 all seven population-specific capacity lower limits exceed .9617. An analytical bound gives at most .948392757 worst-law reliability for any shared rule containing at most k+1 observations. The first claim uses Monte Carlo and the second uses a deterministic testing bound. The deliberately concentrated components make this a mathematical example. |
| Open | The optimal finite-sample shared rule for realistic populations remains unknown. No general finite-sample displacement certificate, priority claim, or deployment criterion based on an estimated r is established. |

Timing and rounding qualifications, support assumptions, all order-of-limit statements and the exceptional-event bounds are in the linked proofs. The result for the stationary case, the exact range comparison and the count-cap extension go beyond the basic profile question. They do not change the primary analysis.

## Audit trail

The [Stage 6 baseline](../stage6-implementation/README.md) at d943d35 passed its checks. Its direct child 1ce13cf contains the Stage 7 plan. At 359dd19 the [primary protocol](study/protocol.md), evaluation code and reference values were frozen before stream 702. The [seven-law design](family/protocol.md) and tests were frozen separately at 8291964 before stream 712. That experiment uses a direct classification upper bound instead of sampling a posterior maximum. The numerical record and proofs at 49a865a passed a complete fresh-checkout run with byte comparisons. [Hashes](evidence.sha256) cover the tabulated evidence, generated graph and both protocols.

The simulation budget was .020 for eight critical-tolerance CDF bands, .015 for all 180 pointwise probabilities and .015 for the seven independent witness bounds. The combined family has confidence at least .95 under the stated simulation model. [Brownian integration](theory/brownian.csv) is a separate numerical check with simultaneous 99% uncertainty for seven fixed arguments and one mean. The sample-range diagnostic was added after evaluation and uses no new sampling.

## Reproduction

Run from the repository root on writable Linux with Bash, GNU core utilities, g++ with C++17, GNU MP development headers and libraries, R and headers, R package gmp, Python with NumPy, SciPy and pandas. The tested versions were Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, pandas 2.2.3, R 4.5.0 and gmp 0.7.5. Different versions can change hashes or last-digit comparisons.

~~~bash
bash docs/theory/constrained-mti/stage7-implementation/reproduce.sh --check
bash docs/theory/constrained-mti/stage7-implementation/reproduce.sh --full
~~~

The quick mode checks hashes, compiles the inherited exact optimizer, independently checks the scales, Gaussian classification integral, Monte Carlo limits, range capacities, plot, latent-label argument and R/GMP parity. Full mode includes these checks and regenerates the pilot, primary evaluation, seven-law study, Brownian numerical checks and exact scan count in temporary storage. It compares the reported simulation tables, digests and chart to the committed versions. No data downloads are required. The simulation tables store outcomes and fingerprints. Large sample arrays, compiled objects and PDF binaries are excluded from Git.

To build both documents from this directory, use Pandoc 3.1.11.1 and pdfLaTeX with Latin Modern, TikZ, microtype, amsmath, amssymb, amsthm, booktabs, geometry, xcolor, fancyhdr and hyperref.

~~~bash
out=$(mktemp -d)
python appendix.py "$out/MTI_Stage7_Proofs.tex"
for i in 1 2
do
  pdflatex -halt-on-error -output-directory="$out" MTI_Stage7.tex
  pdflatex -halt-on-error -output-directory="$out" "$out/MTI_Stage7_Proofs.tex"
done
printf '%s\n' "$out"/*.pdf
~~~
