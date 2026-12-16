# Does the adjustment transfer?

[Locked protocol](protocol.md) · [Standalone rules](standalone.csv) · [Frozen C selector](frozen.csv) · [Changes of coordinates](transforms.csv) · [Input and output hashes](keys.csv)

The standalone comparison asks whether a direct empirical adjustment can be used without training a rule on specific populations. The pilot allowance can be zero, the Stage 7 fitted-correlation correction (plugin), or the two-sided correction (two). At zero, the baseline E returns a window with fractional mean equal to the sample mean. Replacing zero by the largest absolute reachable displacement T can change the fitted interval even there.

The carried-over C selector is an independent diagnostic on a subset. It keeps the Stage 8 group membership, nominal budgets and probabilities fixed on each new sample and substitutes only the fitting procedure. It was trained for n=500 on Matched and LN at .10 SD. Applying the same probabilities at n=5,000 is deliberate extrapolation. Centered C uses the sample mean, C0 keeps the zero origin, and T and T1 return hulls on the original empirical path.

## Scope and interpretation

We used 180,000 fresh samples with paired results across two tolerances and five fitting procedures. Both tolerances are in population SD for experimental specification only. The two main populations at n=500 and .10 SD repeat the design of the separate primary experiment on fresh samples. Gamma(2.5, scale 1) was chosen as a smooth asymmetric law outside the training pair. Stretch magnifies the excess above the LN 99th percentile threefold. The [Stage 7 design](../../stage7-implementation/study/protocol.md) details the other laws.

The 420 joint rates share one 95% simulation family, conditional on the frozen rules. A pass requires the two-sided lower limit to reach .95. A failure requires the upper limit below .95. The other cells remain unresolved. These statements concern individual sampling laws and sample sizes. A limited simulation can refute a general claim at a counterexample but cannot establish uniform validity.

## Zero is useful but conservative at .10 SD

Estimated joint success of T. The first column uses .05 SD. The remaining columns use .10 SD. Symbols + and − denote pass and failure under the simultaneous limits. The symbol ? marks unresolved cases. The last column uses a smaller subsample and integrates the old C action probabilities at each sample. Every other column uses a deterministic decision.

| Law | n | Zero .05 | Zero .10 | Plugin | Two | Frozen |
|---|---:|---:|---:|---:|---:|---:|
| Matched | 500 | .865 − | .991 + | .845 − | .847 − | .950 ? |
| LN | 500 | .917 − | .993 + | .882 − | .885 − | .959 ? |
| Stretch | 500 | .903 − | .991 + | .805 − | .807 − | .982 + |
| Exponential | 500 | .951 ? | .993 + | .931 − | .933 − | .950 ? |
| Gamma | 500 | .947 ? | .994 + | .945 ? | .946 ? | .955 ? |
| Normal | 500 | .940 − | .995 + | .976 + | .976 + | .978 + |
| Matched | 5,000 | .995 + | .995 + | .925 − | .927 − | .997 + |
| LN | 5,000 | .994 + | .994 + | .928 − | .929 − | .993 + |
| Stretch | 5,000 | .994 + | .994 + | .901 − | .903 − | .997 + |
| Exponential | 5,000 | .995 + | .995 + | .945 ? | .947 ? | .980 ? |
| Gamma | 5,000 | .996 + | .996 + | .949 ? | .950 ? | .985 + |
| Normal | 5,000 | .996 + | .996 + | .985 + | .985 + | .977 ? |

At .10 SD the zero rule T passed on all twelve designs. Its smallest observed rate was .9911 and the smallest lower limit was .9878. A high reliability can hide a substantial width cost. On Matched the mean width was 9.75 SD at 500 and 12.21 SD at 5,000. With a fixed positive tolerance, the near-zero displacement moves the interval toward the MPI even when a much shorter interval with nonzero displacement would be acceptable.

On Matched at 500 the change from E(0) to T(0) saved an estimated 3.83 SD in mean width at either tolerance. Joint success fell by .00355 at .10 SD but by .05325 at .05 SD. For this tighter tolerance T(0) retained insufficient content in only .00845 of samples. A retained mean below the permitted range occurred in .12895. Failures overlap. Neither an exact count gate nor a small nominal allowance eliminates this risk.

For Matched, LN and Stretch the plugin and two-sided base allowances fail with and without T at .10 SD, even at n=5,000. On Stretch at 5,000, plugin E succeeded with probability estimated at .9022 and T at .9012. Even T's simultaneous upper limit is only .9138. The principal problem there predates application of the direct radius. The first-order asymptotic comparison does not justify using the limit as a finite-sample approval criterion.

## The choice of origin

For the first 200 samples per law and size, the largest discrepancy among corresponding endpoints after undoing the transforms was below 1e−12 SD for centered C, E, T, T1 and the transported external center. With the archival center left at zero, shifting the measurements up by 5 SD changed at least one endpoint by more than 1e−8 SD in 82.9% of the Matched action slots at 500. On gamma and normal the respective percentages were 89.2% and 29.5%. These are descriptive proportions over the prescribed test slots, including unused actions. A scientifically meaningful fixed reference point should move with the coordinate system.

## Population geometry

[Deterministic calculation](geometry.py) added after protocol lock to interpret the stress designs. It reads no simulation outcomes. At c=.90 the maximum attainable positive fractional displacement in SD is about .0302 on Matched, .0540 on LN and .0315 on Stretch. Thus the +.10 SD edge is absent on all three. At this budget the regular negative edge controls the outer radius. In the normal case both signed edges are interior, but the population minimum is at zero. The population coefficient of k times the change in radius in SD units at b=.10 SD is approximately −.3315 for T and +.0250 for T1 before clipping to e. These are coefficients for the requested radii, not the realized interval width. The different signs do not imply different winners when the same empirical minimum remains accessible.

## Verification

In the CSVs, N counts datasets. The columns low and high report the two directions of failure for the population displacement, mass_fail reports content failure, and both reports failure of both requirements. Signed and absolute population displacement and all widths are standardized by generating SD. For each budget jdiff and wdiff are paired changes in success and width relative to E, with jse and wse the corresponding descriptive Monte Carlo standard errors. For frozen decisions the quantiles in w95 and w99 summarize conditional mean widths. No simulated interval was omitted. No decision was ambiguous within the numerical sensitivity margin.

From a writable checkout with Python, NumPy, SciPy, pandas and GCC run the following in this directory. The archived comparison took about 64 seconds with two workers on the study machine.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
out=$(mktemp -d)
export MTI9_LIB="$out/fit9.so"
bash ../../stage4-implementation/study/build.sh
bash ../study/build.sh
python run.py evaluate "$out" 2
python audit.py "$out"
for f in standalone frozen transforms keys; do cmp "$f.csv" "$out/$f.csv"; done
python geometry.py
```
