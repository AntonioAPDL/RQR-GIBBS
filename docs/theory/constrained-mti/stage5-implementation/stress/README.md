# Stress tests of the frozen selection rules

[Design before evaluation](protocol.md) · [Locked rules](../study/locked.json) · [Results by rule](transfer.csv) · [Profile limits](existence.csv) · [Sample fingerprints](seeds.csv)

## Reading the experiment

Every observation is used for fitting. The fixed mixture (A, training target .96) and adaptive mixture (C, training target .97) are carried over unchanged from the two-law study. Their actual success probabilities can differ at deployment. A width difference at different reliability therefore cannot establish greater efficiency. Common, unprojected bootstrap and zero fractional tilt are separate benchmarks.

The target is the probability that the closed interval contains at least c of the population and displaces the retained population mean by at most e. In each cell we average 2,000 independent samples after integrating out the final action draw. The scan count and bootstrap multiplier use the appropriate content and sample size. Budget labels sd05, sd10 and sd20 indicate that e is supplied in response units at .05, .10 or .20 population SD. The abs025 and abs050 labels fix e=.25 or .50 across laws. The contact examples use c=.50 and the [polynomial quantile](../../stage2/local.py). All remaining examples use c=.90.

## Three failures with different remedies

The experiment distinguishes failure of the profile, failure of the additional budget restriction and failure of the decision rule. The following three examples have n=500 and c=.90. Limits in the last column belong to the simultaneous stress family defined in the [protocol](protocol.md).

| Population and allowance | Full path existence | Guard existence | Five-action existence | Adaptive success | Relevant Monte Carlo bounds |
|---|---:|---:|---:|---:|---|
| Bounded match, .05 SD | .9260 | .9260 | .9255 | .8632 | Full upper .94882 |
| Rare normal shift, w=.002, .05 SD | .9735 | .9025 | .9025 | .8854 | Full lower .95478, guard upper .92884 |
| Stretched upper 1%, e=.50 | .9860 | .9860 | .9855 | .9055 | Menu lower .97065, adaptive upper .93139 |

The first example provides Monte Carlo evidence against attaining .95 even with access to the true law along the entire fitted curve. It leaves other sample-bounded intervals open. In the second example, a law-informed selector on the full curve can attain the target within the resolution of this experiment. Restricting the curve to the guarded budgets rules it out at this resolution. Searching more precisely inside the guard would leave the restriction intact. In the third example the loss occurs largely after restricting to the five actions. Fractional zero tilt on the full profile succeeds in .9855 of draws. A feasible law-informed choice need not be identifiable from the observed sample.

Among the 33 iid design cells, the simultaneous adaptive intervals have an upper endpoint below .95 in ten, a lower endpoint above .95 in seventeen and straddle .95 in six. These counts describe the chosen set of checks, which includes the two primary designs and multiple allowances on shared samples. They do not estimate a frequency of success across populations. At .10 SD the held-out lognormal with log SD .95 has adaptive success .9512 (interval .9274–.9694) and the stretched law has .9533 (.9299–.9711). The data do not resolve whether either passes. At the same allowance the 1% shifted-normal mixture has success .9744 unconditionally but .7352 conditional on no shifted observations. This latter event occurs with probability .00657. The conditional experiment diagnoses sensitivity and has its own denominator.

## The cost of reusing the same cutoffs at larger n

Widths below are mean lengths in population SDs. Differences use identical primary observations and bootstrap seeds.

| Population | n | Fixed success | Adaptive success | Fixed width | Adaptive width | Paired change (SE) |
|---|---:|---:|---:|---:|---:|---:|
| Severe lognormal | 500 | .9607 | .9675 | 8.55 | 7.57 | −.978 (.066) |
| Severe lognormal | 5,000 | .9855 | .9926 | 3.94 | 5.90 | +1.960 (.022) |
| Bounded match | 500 | .9667 | .9756 | 12.36 | 10.72 | −1.638 (.078) |
| Bounded match | 5,000 | .9834 | .9944 | 5.44 | 12.07 | +6.636 (.050) |

The [branch decomposition](branches.csv) is post hoc. It revisits the same .10 SD draws without changing any fit. Code 100 means that the relative width cost of moving from common to the lowest allowance exceeds .62283, the unprojected bootstrap avoided zero, and leverage is at most .59939. In this cell the adaptive policy chooses the lowest allowance with probability .8946 and the midpoint between it and projected bootstrap otherwise. The fixed mixture never explicitly chooses the lowest allowance. Distinct budgets can nevertheless produce identical hulls.

On the bounded match, code 100 occurs on 26.70% of draws at 500 and **all 2,000** draws at 5,000. On the severe lognormal its share rises from 27.10% to 94.15%. In contrast, the high-price clipped high-leverage cell 111, which uses common, contributed 1.304 SDs of the 1.638 SD net savings on the bounded match at 500 and disappeared at 5,000. The code 100 branch accounts for the entire 6.636 SD cost difference on that law at 5,000. Thus the frozen rule spends much more on a modest observed reliability increment at the larger size. The wide guard remains available at 5,000. At fixed positive e and a unique regular optimum the relative price should eventually approach zero as both ends of the guard converge to e. This finite-size reversal cannot be extrapolated indefinitely.

The study supports keeping n and e explicit when considering where a policy may be used. The continued availability of narrow, successful actions does not make a partition learned at another design reliable or efficient. Testing a separate design-aware policy requires new observations from the simulation experiments and a fresh protocol.


## Computation and checks

From the Stage 5 implementation directory with the [Stage 4 kernel](../../stage4-implementation/study/kernel.cpp) compiled, run

    python stress/transfer.py --test
    python stress/transfer.py --jobs 4
    python stress/verify.py
    python stress/branches.py

Add `--out DIR` to the second command and pass the same DIR as a positional argument to the third and fourth to test in a separate folder. The smoke run verifies all 13 populations by independent integration in latent coordinates and compares serial and parallel results with synthetic policy tables. The evaluator cross-checks exact reflected ranks, features, budgets and chosen action probabilities on the two primary laws and both sign-obstruction examples. Reflection of both sample and population preserves mass and reverses displacement. Sampling the hidden-indicator mixtures with no replacements gives distinct conditional experiments scored against their original laws. Their probabilities appear as p_none in seeds.csv. Given those probabilities, unconditional success must lie between the no-replacement contribution and that contribution plus the remaining stratum probability. The verifier checks compatibility of the simultaneous intervals with those inequalities.

All widths use population SD units. The median and upper quantiles refer to the distribution of returned widths under the policy randomization. The column clip averages exact zero internal budgets, including structural zeros for the balance comparator. closed_miss measures violations of the internal empirical allowance after including all closed endpoints. This differs from an error of the fractional fit or a population failure. Below and above are signed mean failures. Differences dJ and dW subtract fixed from each rule. Paired SEs use the sample SD of differences after integration over final action randomization. Gains and losses are proportions using independent final action draws conditional on the same sample and bootstrap resamples. The joint and width differences do not depend on this choice of coupling.

The profile table covers all budgets through e (full), all guarded budgets (guard), and only the five available actions (menu). R is the probability that at least one choice works with knowledge of the population. W95 is the empirical minimum average standardized width at .95 reliability given the population labels, obtained by sorting incremental costs. A blank W95 indicates empirical infeasibility. The evaluator checks the empirical lower bound at each rule's own achieved reliability and verifies that each selected action belongs to the required action set on every draw. The lo and hi limits here and in the rule table jointly cover the 328 simulated probabilities at confidence at least .95 under the Monte Carlo sampling assumptions, separately from all other experiments. They do not cover widths or certify deployment under an unknown law.

The aggregate checker was adjusted after the run. The first check compared KL residuals to a fixed absolute tolerance at rounded probabilities. In a cell with success .9995, the upper endpoint rounded to .999999986 and KL varies steeply there. The checker now brackets each decimal by a rounding interval and checks the KL signs. The simulation, confidence construction, tables and policies are unchanged.
