# When does a prior change the mean-tilted interval?

15 December 2026 · [Report source](MTI_Stage8.tex) · [Assignment](../stage8/MTI_Stage8_Pro.txt) · [Historical procedure](history/README.md) · [Literature](prior/sources.md)

**Article recommendation.** Start with the empirical constrained decision. Its entire path can be represented by generalized Bayesian modes after two input adjustments. The result includes multiple minimizers at rank knots. Keeping the nominal inputs fixed instead can change decisions in a way that is practically useful. In the independent comparison, using the midpoint prior as a width guide while returning a point on the original path came very close to optimizing on the penalized path. We have no evidence of a unique advantage from leaving that path. The main manuscript, application and earlier research have been left alone.

## Claims and qualifications

| Procedure | Exact statement | Larger samples |
|---|---|---|
| E, empirical fractional weight k | Tight hull at a fixed displacement or minimum width over its band. With admissible k the scan protects population content. | Prior Stage 6 cost and Stage 7 local reliability under their assumptions. |
| Flat ordered-root weight | Same minimizers. A proper generalized posterior requires an interior mass and moment pair. | Conditional Gibbs covariance generally differs from the sampling sandwich. |
| Fixed bounded plateau | Preserves empirical solutions on which the density attains its maximum. | No universal proper positive finite prior preserves every empirical MPI fit on unrestricted samples with unchanged inputs. |
| G, original Gaussian at k | Effective weight k−t, with t the precision divided by learning rate. At 0<t<1 the closed count still reaches k. | Fixed regular targets have first-order agreement. Exact agreement has limiting probability at most (1−t) positive part. |
| M, content adjusted to (k+t)/n | Weight k. Actual displacement depends on the endpoint sum. | A population-dependent center can give asymptotic probability one of exact equality at a given tilt. |
| C, four times the midpoint precision in M | Same mass, different constraint on the displacement. W implements that restriction using empirical minimizing pairs. | For fixed prior, same first-order limits in the conditions of Appendix B. |
| R, mass and tilt adjusted | Identical candidate set at each budget and identical narrowest decision under common ties and pilots. | Exact transfer needs no limiting argument. For regular targets the reindexed posterior is within order 1/n in total variation of the flat update. |
| Original grid, ECM and DP screening | Separate algorithm. Grid limits, numerical stopping and posterior eligibility can each affect it. | No blanket transfer of the path results. |

Distinct observations and 2≤k<n are the main setting. Compensation requires k+t<n. Count statements for narrowest modes cover the tested G, M and C designs. The posterior is defined in the original endpoints. Reparameterizing the optimizer leaves that reference measure fixed. Conditional parameter posteriors, the Dirichlet process response model and repeated-sampling guarantees serve different purposes.

- [A. Global correspondence](theory/exact.md) gives the two-edge map, sharper count cap, same-input impossibility even at zero tilt, flat propriety and the diffuse-prior counterexample. [Python reference](study/reindex8.py) returns exact rational bounds for the binary inputs. For example, call `bridge([10,11,12,13],2,0)` for R or add `H=.625,nominal=True` for W. Bounds equal to None denote unbounded ends.
- [B. Profile limits](theory/asymptotic.md) derives local displacement and mass shifts, strict-activity costs with a tail condition, the stationary case and the distinction between oracle and shared policies. These are theoretical extensions for the specified limit experiments.
- [C. Exact endpoint agreement](rates/agreement.md) explains why root-n closeness can coexist with distinct solutions, including the limiting uniform endpoint weight. [Independent experiments](rates/README.md) test rates and agreement.
- [D. Posterior limits](prior/README.md) gives the reference-measure audit, the covariance obstruction under unimodality when the MPI contains a mode, and paired total variation constants. It provides no uncertainty guarantee after selection.
- [E. Attribution](prior/sources.md) separates existing results from candidate contributions. No claim of priority or external proof certification is intended.

## Evidence

The [independent rational solvers](validation/README.md) agreed on 270,992 comparisons, including 17,960 tied optimizer sets. Both corrected inputs recovered all 64,218 band decisions. The compiled study solver passed 816 additional comparisons. The [application audit](history/README.md) revisited 3,004 stored winners and 17 reconstructed menus. Archived training sets overlap and the original discarded grid fits were unavailable.

**Fixed estimates.** The [locked design](study/protocol.md) used 991,974 independent simulated datasets, of which 871,974 belonged to the two primary populations. The [results](study/results.csv) reuse datasets across allowances and rules. See [paired differences](study/contrasts.csv), [seed manifests](study/keys.csv) and [descriptive interpolation](study/interpolate.csv). All width and displacement summaries are in population SD, except supplied e in response units. The extra column is mean closed count minus k. Outside flags fractional displacement beyond b. Off_path reports an interval absent from the E path up to e. A zero nominal tilt need not imply zero effective tilt. At .05 SD and n=500, C increased below-target mean failures on the bounded law from .0794 to .1136. At .10 SD the interpolation to .95 success gave widths 12.21 for E and 10.34 for C on that law, but the interpolation probability uses the generating law. It is an offline comparison.

**Common trained rules.** This [second experiment](study/shared_protocol.md) was designed after seeing the fixed estimates. Its independent training and evaluation sets have 12,000 and 40,000 samples per population, respectively. The [frozen probabilities](study/shared_lock.csv) apply the same policy to both populations. [Test results](study/shared_test.csv) below give the smaller joint success estimate, the smaller simultaneous lower limit, and the larger standardized mean width across the two laws at e=.10 SD and n=500.

| Rule | Joint | Lower | Width |
|---|---:|---:|---:|
| Frozen Stage 6 Rate | .96884 | .96584 | 7.224 |
| E | .95531 | .95175 | 5.947 |
| G | .95706 | .95357 | 5.817 |
| M | .95702 | .95353 | 5.812 |
| C | .95671 | .95321 | 5.527 |
| EP, E and projected C | .95656 | .95305 | 5.532 |
| EGMC, all four menus | .95616 | .95264 | 5.522 |

EP projects a C proposal to the nearest available E width, with earlier budgets breaking ties. EP uses a projected action about 95% of the time. This comparator still uses the prior calculation. The unprojected C rule was 7.1% narrower on the larger mean than E, with slightly higher observed reliability. The combined rule added little in these tests. Rate used its prior training protocol and reached higher reliability. No test of equivalent widths or universal dominance was performed. These simulations estimate repeated-sampling success under particular laws, with separate Monte Carlo budgets for the two studies. A distribution-free finite-sample joint certificate remains open. The next discriminating experiment would compare a directly computed empirical allowance approximating the midpoint correction against EP, with external validation on different tails.

## Reproduction and provenance

The assignment starts from Stage 7 c2f639b. The primary protocol and solver were locked at c101830 before 802. The secondary protocol was added at 2f47960, with probabilities fixed at 22be49e before 807. A fresh git archive of the complete computational tree 2c15644 (tree f74132ae) passed the full run, including the optional retained menu traces. The reports and production notes were typeset separately. No new main-paper simulation was launched.

Use a writable checkout on x86-64 Linux with Python 3.12, NumPy 2.3.5, SciPy 1.17.0, pandas 2.2.3, Matplotlib 3.10.8, GCC 14.2, GMP C++ headers and standard shell tools. Exact byte comparisons of numerical output are environment specific. The full run rebuilds the ignored Stage 4 bootstrap shared library. The optional trace input can be supplied via MTI8_MENUS as described in [history](history/README.md). The stored application winner check runs without it. For the report PDFs use Pandoc 3 and TeX Live.

```bash
cd docs/theory/constrained-mti/stage8-implementation
bash reproduce.sh --check
bash reproduce.sh --full
out=$(mktemp -d)
python appendix.py "$out/MTI_Stage8_Proofs.tex"
python rates/plot.py "$out/shifts.pdf"
cp MTI_Stage8.tex "$out/"
(cd "$out" && for file in MTI_Stage8 MTI_Stage8_Proofs; do
  for pass in 1 2; do pdflatex -halt-on-error "$file.tex"; done
done)
```
