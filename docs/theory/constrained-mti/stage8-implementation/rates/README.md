# Fixed-input endpoint comparisons

At a fixed tilt, **a negligible first-order discrepancy can coexist with a substantial probability of getting different endpoints**. Under the lognormal design, the original zero-centered Gaussian rule with $t=.25$ has a limiting probability of exactly matching the empirical fit of about .748. Compensating mass raises this to .768. The [agreement proof](agreement.md) gives the formula, an approximation error bound and a separate limit for increasing precision. It concerns the same nominal tilt throughout. Full tilt reindexing is a different comparison.

## Design

We use the [Stage 7 population functions](../../stage7-implementation/theory/scales.py) for standard normal, unit exponential and $\exp(1.25Z)$ with standard normal $Z$. Here $k=.9n$ exactly and $d=0$. This isolates fixed-input estimation without a scan correction, selection, posterior screening or a population content certificate. The count $k$ is intentionally different from the main reliability study. The comparison is against the tight empirical solution E using precisely the same observations.

| Arm | Nominal mass | Ratio $t=\lambda/\omega$ | Prior center $a$ |
|---|---|---|---|
| G | $k$ | .25 | 0 |
| M | $k+t$ | .25 | 0 |
| weak | $k+t$ | $.25\sqrt{500/n}$ | 0 |
| root | $k+t$ | $\sqrt n/8$ | 0 |
| shift | $k+t$ | $\sqrt n/8$ | 1 |

[Endpoint summaries](shifts.csv) cover 28,800 samples. For each law, $n=500,2000,8000,32000,128000$ have 4,000, 2,500, 1,500, 1,000 and 600 independent replicates respectively. The shift by 1 is fixed in original units for all laws. This is a sensitivity check, with no optimization over the true distribution.

![Endpoint shifts by law, sample size, and prior precision](shifts.svg)

Panel A shows sample means of $\sqrt n\max(|L_{\rm mode}-L_E|,|U_{\rm mode}-U_E|)$ in response units. Scales are logarithmic except below .0001 in the normal panel, where the axis includes zero. Zero reflects no observed differences in a finite run. Panel B shows signed shifts multiplied by $\sqrt n$ and by the density at the corresponding population endpoint. The center is 1 for the normal and 0 for the two skewed laws. Whiskers give two Monte Carlo standard errors of the mean. Axis ranges vary by law.

At $t/\sqrt n\to\tau$ the compensated limiting shift in these density units is $\tau(\mu+a-L-U)/(U-L)$ at either endpoint. For $n=128000$ the mean root-$n$ upper endpoint shifts in **response units** are .365 for the shifted normal, −4.95 for the exponential and −223.04 for the lognormal. Their first-order limits are .368, −5.00 and −237.42. Monte Carlo standard errors are .004, .034 and 1.52. The lognormal discrepancy is appreciable, even at this size. A convergence-in-probability result alone need not imply a corresponding convergence of expectations.

For G the mean maximum scaled lognormal discrepancy was 49.03 (SE 3.29) at 500 and 1.20 (.13) at 128,000. A small upper-endpoint density amplifies even a small rank change. For the shifted normal, the signed drift illustrates how unadjusted centering can survive on the root-$n$ scale with increasing precision. The zero-centered normal has no first-order drift under the same precision schedule.

## Separate check of exact agreement

The first study suggested the [fractional weight argument](agreement.md). A second, descriptive study used fresh draws for 27,000 samples, with 4,000, 2,500, 1,500 and 1,000 replicates per law at sizes 2,000 through 128,000. The two skewed designs used G and M. The normal design added root and a faster compensated schedule $t=n^{3/4}/8$ centered at zero. In all 72,000 comparisons the exact weight inequalities agreed with direct comparison of the computed endpoint pairs. The nearest threshold was more than $5\times 10^{-7}$ away in fractional weight.

| Law | G limit | G observed at 128,000 | M limit | M observed at 128,000 |
|---|---:|---:|---:|---:|
| Normal | .7500 | .727 | 1.0000 | .997 |
| Exponential | .7446 | .749 | .8041 | .810 |
| Lognormal | .7480 | .761 | .7684 | .779 |

See [all sizes and standard errors](agreement.csv). In the centered normal root regime the observed rates ranged from .889 to .898, below the .9063 limit. At 8,000 the gap was .0175 (Monte Carlo SE .0063). The fast schedule gave .439 at 2,000 and .176 at 128,000, with a limit of zero. Over the same sizes the 90th percentile of the maximum scaled endpoint discrepancy fell from .552 to .140. This illustrates precisely the distinction between exact matching and first-order equivalence.

## Computation and checks

The independent solver in [rates.py](rates.py) searches between successive integer blocks of $k$ sorted observations. For effective mass $k-f$ with $0\le f<1$, deleting weight $f$ at the right or left endpoint gives two block moments $A_j,B_j$. Between blocks the endpoint sum is fixed at $s_j=x_{j+1}+x_{j+k+1}$. The increasing sequence $B_j+t s_j$ locates the crossing of $(k-f+t)\bar X+ta$. Inside a block the mode either uses both ends, extends the left endpoint at moment $A_j$ or extends the right endpoint at moment $B_j$. On the bridge to the next block it uses $k-1$ interior points and total endpoint weight $1-f$. All computations retain long-double sums. Tests include reflections, extreme prior centers, the four-point example and a direct check of implied endpoint weights reconstructed from the interior observations. Among 18,000 direct checks the largest violation was below $9\times10^{-13}$. No returned interval in the study extended outside the sample range. There were no discarded replicates.

The field `k_block` records membership in the block part of the solver, `same` tests both endpoint differences for exact zero, and `outside` checks extension beyond the range. The `f_err` columns summarize the maximum of the two absolute errors relative to the limiting signed shifts in density units. The direct check count and maximum residual appear once per law and size, repeated across arms. In [agreement.py](agreement.py), `mean_length` averages the interval of admissible fractional weights. It is an approximation to the probability of equality. The empirical CDF discrepancies from a uniform distribution, including those within sample quartiles of the centered fluctuation, are descriptive. No formal test of a finite-sample uniform law is implied.

Run in this directory with Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0 and Matplotlib 3.10.8. The recorded checks use extended precision on x86 Linux. The NumPy PCG64 seed vector is [31071963, 804, law index, n, replicate] with zero-based replicates and law indices 1–3 in the order above for the first study and 11–13 for the second. Stream 803 was used for preliminary software checks only. Run times were about one minute per study on one core. The figures and statistics are descriptive, independent of the main study's simulation error budget.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
python rates.py --smoke
python rates.py --verify
python agreement.py --verify
python plot.py
```

Omit `--verify` to regenerate the corresponding CSV files. The plotting script accepts an optional path, for example `python plot.py shifts.pdf`.
