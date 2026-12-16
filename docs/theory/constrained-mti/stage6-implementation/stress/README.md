# Can a rule move outward under a new design?

[Prespecified comparison](protocol.md) · [Study selector](../study/menu6.py) · [Population moments](../../stage5-implementation/stress/transfer_laws.py)

The same frozen mapping is applied to each new sample. Each action still fits its own interval using all observations. The scientific tolerance e is always supplied in response units. Use the original population in scoring even when rare components go unobserved.

## Reading the experiment

In [transfer.csv](transfer.csv), old, plug, rate, out, oldfixed and fixed are the six policies from [the main selection](../study/locked.json). The first four use the fixed Stage 5 feature partition. The last two randomize unconditionally over action labels. C and E are the historical Stage 5 rules. Each single_ row fits the indicated upper allowance on every sample. The projection row keeps the out policy's action probabilities, replacing each allowance b by min(b,U), where U is the common upper limit. The projection answers how much the extra permission itself changed the result holding the choice mechanism fixed.

The joint column records the probability that a fitted hull simultaneously retains at least .90 population mass and shifts the retained population mean by at most e. Columns lo and hi are simultaneous 95% Monte Carlo limits under the [separate transfer family](protocol.md). The mass column measures how often the mass test passes. Below and above record the two displacement failures. Mean width uses units of generating SD. dJ and dW are signed changes from old. The associated SEs use paired differences after integrating over the action randomization.

Exceed measures how often b > U. Changed counts a different winning hull after projection. For each method, gain and loss measure the original choice succeeding while the corresponding projected action fails, and vice versa. These are probabilities using the same action label in the two fits. Thus out's joint success minus projection's equals out's gain minus its loss. The projected label-specific difference in width can only be zero or negative when subtracting projected width from actual width.

[Branches](branches.csv) decompose changes from old using the eight fine cells inherited from Stage 5. Group is a three-bit code retaining leading zeros. The indicators denote high relative price, bootstrap clipped to zero and high score leverage. Several cells can share one fitted probability row. R measures the relative saving available by fitting the raw allowance rather than the fitted-correlation correction. For each cell, direct compares out with projection. Reassignment compares projection with old. Multiply each group's contributions by its share before summing over groups. Absent groups have no observations.

[Capacity](capacity.csv) is the proportion of samples where some profile member succeeds under the generating law. Common, plugin, rate, out and raw denote closed allowance domains starting at L with the specified upper end. Full denotes [0,e]. W0 is the mean width of the shortest available fit. W95 is the empirical oracle's minimum mean width at success .95 over the same samples, blank if infeasible. Only capacity receives simultaneous limits. [Fingerprints](seeds.csv) identify input batches shared across allowance settings.

## Reproduction

From the Stage 6 implementation directory after the parent build, run

    python stress/transfer.py --test
    python stress/transfer.py --jobs 2 --out /tmp/mti6_transfer
    python stress/verify.py /tmp/mti6_transfer

The software test uses separate stream 608, checks population moments independently by quadrature and verifies serial versus parallel arithmetic on synthetic policies. Transfer compares restricted paths against independent enumeration on the first five draws in each design. The aggregate tests check all 228 interval inversions, domain inclusion, projection, width and branch identities. The out directory can be omitted to write in this folder. Use an empty output directory when independently verifying the committed CSVs.

## Transfer results

We used the locked rules without retuning. Among the twelve chosen settings, the simultaneous limits for out cleared .95 in six and fell below .95 in four. They straddled .95 in the remaining two, the primary LN cell in this smaller transfer experiment and the lognormal with log SD .95. Several settings reuse the same draws. Counts of settings describe this stress design only.

| Design | Old success | Out success | Old width | Out width | Direct change in success (pp) | Direct change in width |
|---|---:|---:|---:|---:|---:|---:|
| LN, .10 SD, n = 500 | .9629 | .9639 | 7.19 | 6.17 | −.36 | −1.46 |
| Matched, .10 SD, n = 500 | .9788 | .9722 | 10.39 | 7.39 | −2.43 | −3.63 |
| LN, .10 SD, n = 5,000 | .9915 | .9945 | 4.38 | 6.22 | 0.00 | −.0001 |
| Matched, .10 SD, n = 5,000 | .9950 | .9945 | 6.69 | 12.77 | 0.00 | 0.00 |
| Matched, .05 SD, n = 500 | .8505 | .7170 | 13.27 | 10.64 | −13.40 | −2.63 |
| Stretch, .10 SD, n = 500 | .9802 | .9854 | 9.09 | 6.78 | −1.01 | −3.18 |
| Stretch, absolute .50, n = 500 | .8978 | .8683 | 11.76 | 8.54 | −7.67 | −3.42 |

Direct changes are out minus projection on the same samples. A positive or negative direct effect on success describes the chosen actions, with a different reference from old. The comparisons at achieved rates do not quantify the optimal cost at matched reliability.

**The gain and reversal occur in different groups.** On Matched at .10 SD and n = 500, group 011 accounted for 31.35% of samples. Its group-conditional direct width saving was 11.57 SD. Weighting by the group's frequency gives 3.63 SD, nearly the entire direct saving. Projection cost an extra .63 SD over old while recovering 1.77 percentage points of success. At n = 5,000 every Matched sample was in group 100, where out chooses the lower allowance and old chooses grid3. No outward move occurred. The full width increase of 6.080 SD (paired SE .053) arose from reassignment within the old guard. Direct outward moves cannot make a hull wider.

**A narrower scientific allowance exposed a different failure.** On Matched at .05 SD the share of group 011 rose to 75.35%. Its conditional direct reliability loss grew from 7.75 to 17.58 percentage points, contributing 13.25 points of the overall 13.40-point direct loss. Even full capacity was only .9305 on these samples. Its simultaneous upper limit .9522 leaves the .95 question open in this transfer experiment. The [earlier Stage 5 transfer experiment](../../stage5-implementation/stress/README.md) has its own inference.

**Population capacity versus allocation.** In the rare-shift design, out's expanded interval of allowances had capacity .9070 (upper limit below .9323). Keeping L and expanding the upper bound to e raised capacity to .9720 (lower limit above .9532). Out thus remains too restrictive there. For the stretched tail at absolute .50, the expanded domain had capacity .9850 (lower limit above .9703), yet out achieved .8683 (upper limit below .8984). Its projection reached .9450. In this setting the available domain often included successful choices that the observed rule failed to identify. For the same stretched law, .10 SD corresponds to the larger absolute allowance .81368 and out exceeded the target. These results argue for conditioning any empirical recommendation on the actual sample size and scientific allowance.
