# Two changes to the fitted rule

These comparisons ask whether the lognormal failure can be corrected by using ordinary retained means or by accounting for skewness. All fits use the same predeclared absolute allowance, distribution-specific but known to the estimator, $e=.1\sigma_Y$. The scan targets $c=.90$ at confidence $.95$. Widths are in population SD units. Acceptance uses the exact population integrals in [the diagnostic](diagnostic.md). These are exploratory comparisons.

## 1. An option with an ordinary mean requirement

Use the ordinary at-least-$k$ procedure B from [the empirical audit](empirical.md) for both pilot and refit. It always has a feasible candidate since the full sample qualifies. Report the closed count and the empirical mean shift of the observations actually included. The extra requirement is appropriate when individual observations are indivisible. A calibration budget equal to zero can be especially costly because, for absolutely continuous data, B then retains every observation almost surely.

**Corollary.** For the fixed positive allowance procedures in [the joint theorem](joint.md) or [the standardized extensions](standardized.md), the two-pass B version and the fractional A version return the same endpoints with probability tending to one. Use the same orientation, scale and tie conventions. Hence all probability limits, weak limits and pointwise joint lower bounds there carry over to B. The count guarantee holds separately in finite samples.

**Proof.** The pilot budget converges in probability to a positive constant, and $k/n\to c>0$. The sufficient range condition of empirical Theorem 2 holds with probability tending to one because the sample range divided by $n$ tends to zero almost surely. On that event both pilots take the same $k$-block. Their estimated scales and corrections are identical. The A refit budget converges in probability to the same positive limit, so repeat the range argument. The probability the two procedures differ bounds the difference in probabilities of every measurable event of their endpoints. This implication needs no bounded-width assumption. Convergence of expected width differences would require an extra argument. No such claim follows for a clipped refit with nonvanishing clipping probability in a shrinking-budget experiment.

[ordinary.py](ordinary.py) reused the lognormal samples in the primary diagnostic. Every pilot had a feasible $k$-block. For refits without one the script enumerates larger counts, using the full range at zero by the continuous-law result. The R reference implements an exact two-pointer search for these cases. In [ordinary.csv](ordinary.csv), “violation” refers to the tightened empirical budget, while “original_band_miss” refers to the prespecified $e$. No original empirical band misses occurred in these 30,000 fits. This is distinct from the many failures against the population criterion.

| $n$ | A fractional | Different hull | B full range | Joint A | Joint B | Mean added width (paired SE) |
|---:|---:|---:|---:|---:|---:|---:|
| 500 | .0678 | .0676 | .0470 | .8945 | .8946 | .00276 (.00056) |
| 2,000 | .0017 | .0017 | .0013 | .9215 | .9215 | .000062 (.000015) |
| 5,000 | .0000 | .0000 | .0000 | .9313 | .9313 | .00000 (.00000) |

The result separates two criticisms. An ordinary empirical constraint is easy to enforce here. It leaves the population failure almost unchanged. The small average price in these examples gives no general bound. The deterministic counterexample in empirical Theorem 2 has an arbitrarily large width ratio.

## 2. An exploratory skewness adjustment

Use the same pilot and exact count as the common correction. Let $X_i$ be the oriented pilot displacement score, with positive values pointing toward failure in the empirical process. Thus $X_i=\widehat s\widehat\psi_{D,i}$, $\widehat s=+1$ at a negative pilot displacement and $-1$ at a positive one. Let $\widehat g$ be its centered sample skewness using divisor $n$ throughout. Try

$$
t_{\rm skew}=t_0+\frac{(2t_0^2+1)(-\widehat g)_+}{6\sqrt n}.
$$

**Motivation and limit.** For a frozen iid standardized score with skewness $g$, the ordinary first Cornish–Fisher shift to a normal quantile $t$ is $g(t^2-1)/(6\sqrt n)$. Studentization formally subtracts $gt^2/(2\sqrt n)$ because the joint Gaussian limit of the centered sum and its squared-score fluctuation has regression coefficient $g$. Together these give $-g(2t^2+1)/(6\sqrt n)$. This is the classical Studentized-mean heuristic. See [Hall, The Bootstrap and Edgeworth Expansion, chapter 2](https://doi.org/10.1007/978-1-4612-4384-7) and [Gribkova and Helmers on Studentized trimmed means](https://ir.cwi.nl/pub/4239/). We retain only inflation. Neither the fixed-score calculation nor the fixed-rank trimmed-mean result proves a second-order expansion for a selected MTI. In particular our search, rank rounding, pilot estimation, joint event and clipping introduce additional errors.

There is a simple **first-order** justification under just the fixed positive absolute-budget theorem. For $X_i$ centered and $\widehat v^2=n^{-1}\sum X_i^2$,
$$
|\widehat g|/\sqrt n \le \max_i|X_i|/(\sqrt n\,\widehat v).
$$
The pilot coefficients are bounded in probability, so the numerator is $O_p(1+\max_i |Y_i|)=o_p(\sqrt n)$ by the finite second moment. The estimated SD tends to a positive constant. Thus the multiplier change is $o_p(1)$ and the first-order common theorem survives. The change need not improve finite-sample reliability.

[skew.py](skew.py) uses fresh streams with 8,000 samples for each of 12 cells and paired rules. See [all estimates](skew.csv). The skew-adjusted feasible set is a subset, so width cannot decrease. Repeated simulations do not establish higher-order accuracy.

| Law | $n$ | Common joint | Adjusted joint | Paired gain (SE) | Added width (SE) |
|---|---:|---:|---:|---:|---:|
| Lognormal | 500 | .8949 | .9289 | .0340 (.0021) | 1.336 (.031) |
| Bounded skew match | 500 | .8642 | .9068 | .0425 (.0023) | 1.769 (.033) |
| Exponential | 500 | .9405 | .9600 | .0195 (.0017) | .094 (.001) |
| Lighter lognormal | 500 | .9372 | .9559 | .0186 (.0016) | .135 (.002) |
| Lognormal | 5,000 | .9286 | .9418 | .0131 (.0013) | .066 (.002) |

For the lognormal at 500 the zero-budget frequency rose from 4.24% to 16.64%. Mean width rose from 6.526 to 7.862. The rule improves the observed success rate but falls short in precisely the cases motivating a repair. Keep it in the audit. It should not be the practical default.
