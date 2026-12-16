# Stress tests and an information limit

The bootstrap correction can improve joint success under severe skewness, at a substantial width cost. The rare-component experiments show two further problems. A small allowance can drive nearly every adjustment to zero fitted tilt, even when that action performs poorly. Separately, the sign of an unseen tail can be impossible to infer with the desired reliability, even with the true variance.

[Two-law obstruction and proof](barrier.md) · [Main stress results](cells.csv) · [Conditional results](conditions.csv) · [Population optima](activity.csv) · [Coupled example](pair.csv)

## Results

These are developmental Monte Carlo probabilities. The same samples supply all six estimators in each row. All use the simultaneous scan count. The evaluation uses each law's exact population CDF and partial first moment, evaluated numerically. The target is the joint event of content at least c and absolute displacement at most e. In the next table e equals .10 times the population SD except for the contact experiments, which use a fixed or drifting absolute budget on their own scale.

| Law | n | Samples | Common | Bootstrap | True variance | Zero tilt | Range |
|---|---:|---:|---:|---:|---:|---:|---:|
| Normal | 500 | 1,000 | .976 | .976 | .977 | .994 | 1 |
| Normal | 5,000 | 500 | .982 | .982 | .982 | .994 | 1 |
| Student t, 3 df | 500 | 1,000 | .979 | .981 | .984 | .991 | 1 |
| Student t, 3 df | 5,000 | 500 | .988 | .988 | .988 | 1 | 1 |
| Lognormal, log SD 1.25 | 100 | 2,000 | .8000 | .9045 | .9045 | .9045 | .8895 |
| Lognormal, log SD 1.25 | 500 | 1,000 | .877 | .931 | .974 | .992 | 1 |
| Lognormal, log SD 1.25 | 5,000 | 500 | .936 | .958 | .968 | 1 | 1 |
| Contact | 500 | 1,000 | .982 | .983 | .984 | .999 | 1 |
| Drifting gap | 500 | 1,000 | .971 | .972 | .973 | .999 | 1 |
| Fixed gap | 500 | 1,000 | .962 | .967 | .968 | .999 | 1 |
| Contact | 5,000 | 500 | .980 | .982 | .982 | 1 | 1 |
| Drifting gap | 5,000 | 500 | .966 | .966 | .968 | 1 | 1 |
| Fixed gap | 5,000 | 500 | .962 | .968 | .962 | 1 | 1 |

All 21,000 reflected lognormal decisions returned exactly reflected endpoints. Displacement failures switched sides. For the lognormal at n=100 the largest observed rate was .9045 (pointwise exact 95% interval .8908–.9170), consistent with the .914302 count-restricted ceiling. The ceiling constrains the true probability. A finite simulation estimate can exceed it.

At n=500 the bootstrap raised lognormal joint success by .054 (paired SE .00715) and increased average width by 1.779 population SDs (SE .094). Its 90th percentile width rose from 12.17 to 19.12. The effective allowance clipped to zero on 331 bootstrap fits and 46 common fits. With true variance supplied the rate was .974 and mean width fell by .842 SDs relative to common. The variance radicand was negative in 5 of 1,000 cases at this size and 220 of 2,000 at n=100. The implementation truncates the radicand at zero. In that case there is no inward adjustment.

The symmetric controls have a slack mean constraint. Good performance under the Student law, which lacks a third absolute moment, does not validate bootstrap accuracy for a skewed, active boundary. The drifting contact cells represent a sequence of target allowances. They should not be combined with the fixed cases.

## Unseen observations and rare components

Let $X=Z+12J$ for independent $Z\sim N(0,1)$ and $J\sim\mathrm{Bernoulli}(w)$. At n=500 the probability of a sample without the remote component is $(1-w)^{500}$. For w=.002 this is .36751, and 721 of 2,000 iid draws had no remote observation. For w=.01 the probability is .00657, and only 13 of 2,000 had none. An additional 1,000 independent samples per weight drawn directly from the all-bulk conditional law quantify performance on this event more precisely. We still score them against the original mixture population.

| w | e/SD | Common | Bootstrap | True variance | Zero tilt | Range | Bootstrap given none |
|---|---:|---:|---:|---:|---:|---:|---:|
| .002 | .05 | .8770 | .8790 | .8840 | .8835 | 1 | .890 |
| .002 | .10 | .9750 | .9750 | .9775 | .9920 | 1 | .964 |
| .002 | .20 | .9740 | .9745 | .9740 | .9940 | 1 | .960 |
| .010 | .05 | .8480 | .8535 | .8525 | .8535 | .966 | .055 |
| .010 | .10 | .9685 | .9765 | .9750 | .9965 | 1 | .729 |
| .010 | .20 | .9785 | .9790 | .9785 | .9970 | 1 | .890 |

At w=.01 and e=.05 SD, bootstrap clipping occurred in 1,927 of 2,000 iid samples. The bootstrap joint rate .8535 (.8372–.8687) lies well below .95. The range succeeds .966 of the time under this law. Thus the poor result cannot be attributed solely to an inadequate observed span. Even with w=.002, where the population constraint is slack, the .05 SD budget is challenging at this sample size.

At w=.01 and e=.10 SD the marginal bootstrap rate of .9765 masks poorer conditional performance. Its mean width exceeds the common width by .942 SDs (SE .042). The conditional results diagnose how the sample was generated. The fitted algorithm never sees the latent indicators. The extra conditional simulations have a separate denominator and do not contribute to the iid rates.

## Additional two-law experiment

The [proof and rational verifier](barrier.md) establish a separate obstruction. Each member of a pair admits a sample-bounded observed-rank rule with joint success above .95 when the tail direction is known. Requiring a single estimator that knows only the pair can make .95 impossible. The same holds even if the true variance is supplied.

This argument was developed after planning the preceding panel. A supplementary 3,000 paired draws per case illustrate the construction. The following probabilities average over the two signs with equal weight. The proof concerns the less successful sign and does not rely on these estimates.

| n | Known sign | Estimated sign | Common | Bootstrap | True variance |
|---|---:|---:|---:|---:|---:|
| 200 | .9983 | .9437 | .9372 | .9407 | .9413 |
| 500 | .9990 | .9280 | .8355 | .8365 | .8395 |

The two data sets coincide on the common event in 332 draws for n=200 and 428 for n=500. In each such draw at least one sign failed for every rule lacking the sign, including the estimator with external variance information. The sign estimator uses the sign of the observation with largest absolute value to select one of two known rank rules.

## Population calculations

The target interval has mass c. See [the activity audit](check.py) for the numerical rank, endpoints and width slope. The standard normal and t laws are symmetric and strictly unimodal, so their unique shortest intervals are centered. In the lognormal case, the sign of the width derivative follows from the increasing sum of the log endpoint values plus twice the squared log SD. The unconstrained minimizer has too negative a displacement. The allowed region begins at the unique lower active rank. Reflection interchanges its active sign.

For the two-component normal mixture with shift 12, the mean and variance are $12w$ and $1+144w(1-w)$. Let $\Phi$ and $\varphi$ denote the standard normal distribution and density. The centered partial first moment is

$$
-(1-w)\varphi(x)-w\varphi(x-12)+12w(1-w)\{\Phi(x-12)-\Phi(x)\}.
$$

Each candidate optimum in the original rare-component panel has width below four. Any mass-.90 competitor no wider than this must have a left endpoint in $(-3,-1)$ and a right endpoint in $(1,3)$, since $Q(.90)>1$ and $Q(.10)<-1$. The mixture density is strictly increasing in the former region and decreasing in the latter. On $(1,3)$ the positive derivative contribution is at most $.01\cdot9\varphi(9)$ and the negative one has magnitude at least $.99\cdot3\varphi(3)$. Hence the width derivative is strictly increasing throughout the ranks with endpoints in those regions. Since displacement increases with rank, the verified stationary point or lower boundary is the unique minimizer. Only w=.01 and e=.05 SD binds in this panel.

The contact law reuses [the Stage 2 polynomial](../../stage2/local.py) at c=.5, with quantile $Q(u)=t+4t^3$ for $t=u-.4$. The CDF is recovered by inverting this polynomial and the antiderivative is $t^2/2+t^4$. The width is strictly convex with stationary rank .15 and displacement −.204 there. The three budgets subtract 0, $.30n^{-1/4}$ and .10 from .204, respectively. The latter two are lower active at each studied size.

Evaluation uses the two omitted tails, plus differences of centered partial first moments divided by content. For the Student law this primitive is $-\sqrt3/[\pi(1+x^2/3)]$. For the lognormal with log mean zero and log SD H it is $\exp(H^2/2)\{\Phi(t-H)-\Phi(t)\}$ with $t=\log(x)/H$. Use complementary probabilities in the upper tail. Numerical integration against densities checks the first draw of each scenario and sample size for all six methods.

## Reproduction and output definitions

From the Stage 4 implementation directory run

    bash study/build.sh
    (cd stress && sha256sum -c protocol.sha256)
    dest=$(mktemp -d)
    python stress/run.py --out "$dest" --jobs 2
    python stress/pair.py "$dest"
    python stress/barrier.py
    python stress/check.py "$dest"
    for f in stress/*.csv; do cmp "$f" "$dest/$(basename "$f")"; done

Use the main Python environment. Optional --keep in run.py writes per-draw records to a local directory. Both estimators and outcomes are generated by [run.py](run.py) using the [shared kernel](../study/kernel.cpp) with 399 resamples, sorted oriented scores and the [exact Stage 3 integer solver](../../stage3/pilot/model.py). The common multiplier uses the actual content level. The external anchor uses the true global variance plus the empirical closed-pilot conditional variance. Zero refers to fractional fitted balance, with the same positive population criterion. Raw uses the nominal allowance directly.

[Protocol hashes](protocol.sha256) cover the stress generator and key dependencies before the full run. The PCG64 primary seed vector is [31071963,413,law ID,n,replicate,conditional flag,0] with zero-based replicate and IDs 1 to 6 for normal, t, lognormal, contact, .002 and .01. Replace the last entry with 1 for a separate bootstrap seed generator. All allowances share observations and bootstrap indices within a draw. The mirror reuses the negated responses. The [draw hashes](hashes.csv) cover the 14,000 independently generated data sets in the original panel, as ordered little-endian binary64 values before sorting. The extra [coupling simulation](pair.py) uses [31071963,413,41,n,replicate,substream] and prints its own hashes. The two-worker panel ran in 33 seconds on the development host and the additional coupling experiment took 10 seconds. A serial rerun reproduced every CSV byte for byte. Reserve different streams for future confirmation.

The cells table contains 195,000 method evaluations across 28 scenarios. The conditional table partitions existing iid mixture draws by whether a remote observation appeared. The given_none rows in cells use separate conditional draws. Counts use attempted samples as denominator. Reported lo and hi are exact equal-tailed 95% binomial intervals for joint success in each row, without simultaneous adjustment. Paired gains, losses, differences and standard errors use common as reference, with separate point estimates relative to raw. Widths and shifts are in population SDs. q99 is descriptive, particularly with only 500 draws. Clip concerns the adjusted rules. Bad and original_bad count ordinary closed-mean violations of the fitted and original allowances. The unrestricted range has no fitted bound. Floor_on counts replacements of a smaller bootstrap quantile by the common multiplier. Neg_rad counts negative variance estimates before truncation. Infroots counts infinite bootstrap roots. No numerical failures or infinite roots occurred. The runner stops on failed assertions rather than emitting partial summaries. The 96,000 additional paired method evaluations have separate records and share the same 6,000 underlying random vectors across signs.
