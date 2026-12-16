# How much does knowledge of the tail direction buy?

The Stage 4 pair makes it possible to separate two reasons for failure. First, even a selector given the true law might have no successful interval on the empirical profile. Second, both signs might have successful choices while no observed action can meet both requirements. These two losses add exactly after weighting by the sample densities.

[Monte Carlo table](summary.csv) · [Design and input hashes](draws.csv) · [Information theorem](../theory/README.md) · [A separate analytic profile example](separation.md)

## Matched experiment

Let $F_s=(1-w)N(0,1)+wN(sm,1)$ with sign $s=\pm1$. Use the [Stage 4 designs](../../stage4-implementation/stress/barrier.md), c=.90 and nominal .95. Both possible laws, their common variance $\sigma^2=1+w(1-w)m^2$ and the absolute allowance e may be supplied to the rule. Only the sign is unknown. Each design uses 40,000 independent draws from the equal mixture of **sample** distributions, using one sign per sample. The widths and the success labels of each available action are evaluated under both laws on that same sample.

| n | w | m | $e/\sigma$ | k | Menu | Known sign | Unknown sign | Loss, pp (SE) |
|---:|---:|---:|---:|---:|---|---:|---:|---:|
| 200 | .011 | 29 | .10 | 191 | Guarded profile | .94013 | .93880 | .13 (.013) |
| | | | | | Full profile | .96695 | .94281 | 2.41 (.054) |
| | | | | | All k-blocks plus zero hull | .99946 | .94476 | 5.47 (.078) |
| | | | | | Every eligible endpoint pair | .99991 | .94486 | 5.51 (.078) |
| 500 | .004 | 24 | .05 | 467 | Guarded profile | .86420 | .84476 | 1.94 (.048) |
| | | | | | Full profile | .94249 | .91776 | 2.47 (.054) |
| | | | | | All k-blocks plus zero hull | .99979 | .93276 | 6.70 (.085) |
| | | | | | Every eligible endpoint pair | 1.00000 | .93289 | 6.71 (.085) |

These are estimates of **maximum** reliability when the sign is known, and of **maximum worst-sign** reliability when only the pair is known. They ignore width. The second is an upper benchmark for an analyst who does not know the pair. The two sample sizes describe different laws and allowances. Their difference cannot be interpreted as a sample-size effect.

At 200 the known-sign full profile exceeds .95 in the simulation, while the worst-sign maximum does not. At 500 even knowledge of the sign fails to rescue the full profile. Simultaneous 95% Monte Carlo intervals for these known-sign probabilities are [.96352,.96888] and [.93885,.94576], respectively, from direct Bernoulli outcomes. The corresponding unknown-sign intervals are [.93864,.94557] and [.91397,.92210]. The [Stage 4 rational bounds](../../stage4-implementation/stress/barrier.md) already establish the upper obstruction for **every** in-range rule independent of Monte Carlo. The known-sign rank examples there retained 193 observations when k=191 and 490 when k=467. Neither can occur on its MTI profile, whose count is at most k+1. A probability of one in the simulated ledger means no detected failure.

The guard uses the exact profile restricted to $[b_L,b_C]$ in the plan, without a finite grid. A guard can make additional reliable selection impossible on these experiments. In the first design it nearly eliminates the apparent price of not knowing the sign by making many sign-specific actions unavailable to *both* oracles. The comparison with all k-blocks holds k fixed while allowing more actions. It measures the cost of restricting the decision to hulls that minimize width at some internal allowance. It makes no assertion that all those blocks satisfy the empirical band.

## Exact decomposition and numerical checks

Let $L_s(x)$ be the likelihood of the whole sample, $\pi_s=L_s/(L_++L_-)$ and $B_s$ the successful actions in the menu. The sign-informed conditional maximum is $A=\sum_s\pi_s 1\{B_s\ne\emptyset\}$. The unknown-sign maximum in the equal mixture is $B=\max_a\sum_s\pi_s 1\{a\in B_s\}$. It follows that

$$
 A-B=\min(\pi_+,\pi_-)1\{B_+,B_-\text{ both nonempty and disjoint}\}.
$$

The equal-mixture expectation of B equals the unknown-sign minimax success by symmetrization. The Gaussian laws are continuous and ties between distinct minimum widths have probability zero. All menus reflect equivariantly up to such ties. A sum-optimal rule can be randomized equally with its reflection to equalize the two sign-specific success probabilities. This calculation is exact for the mathematical experiment. Its point estimates average conditional maxima, so the standard errors use within-sample differences. The sampled sign also gives direct Bernoulli outcomes for A and the maximizing action in B. Their equal-mixture probabilities coincide with the estimands by iterated expectation. We report exact binomial bounds for the direct outcomes with each tail allocated .05/32 across the 16 main probabilities. Separate intervals do not apply to the weighted estimates as if those were Bernoulli data. The descriptive auxiliary calculations have no such familywise claim.

Each likelihood uses log-sum-exp relative to the common standard normal term and a stable logistic transform of the paired log difference. The implementation checks direct log densities, raw versus centered partial moments and actual reflection on the first 64 samples per law pair. All samples check closed counts through index eligibility, the exact decomposition, menu nesting, and the Stage 4 shared-bulk obstruction on the event of no remote observations and all absolute values at most six. No estimated success label was closer than $4\times10^{-10}$ to either decision boundary in the unscaled mass and centered moment inequalities. These diagnostics do not amount to interval arithmetic. Vanishingly small likelihood differences may round to a tie. The effect on the optimal mixture success is bounded by the rounding discrepancy in the summed conditional probabilities.

In the shared-bulk subset, the fraction of samples having nonempty but disjoint success sets is .43777 at n=200 and .36841 at n=500 for the full profile. Neither law admits a successful profile member on .01270 and .02012 of these samples. The remaining samples in this subset allow a successful choice for one sign only. The subset diagnoses the source of error. It is inaccessible to a fitted procedure.

## Reproduction and columns

From the parent directory, after installing the Stage 4 Python dependencies, run the following. Both jobs can run independently. The second is the [additional changing-law example](separation.md).

    python overlap/experiment.py
    python overlap/example.py

To write outside the repository, supply an output directory as the argument to --out for the first command, and as a positional argument for the second. Use Python with assertions. The finite Gaussian study uses seed keys [31071963,506,n,i]. The supplementary proof check uses [31071963,506,20,n,bulk,i]. An early floating-point probe with seed 782 motivated the supplementary analysis. Its draws are absent from all tables.

- **known, unknown, cost** average A, B and their difference. The latter is the exact information loss, also called overlap_conflict. overlap is the mean smaller conditional weight. overlap_empty restricts it to at least one empty set. naive_error sums the two restricted overlap terms, giving the weaker failure lower bound that ignores which law has an empty set.
- **both, neither, only_one** refer to availability of a success under both, neither or just one law. common requires the *same* successful choice. disjoint means both have a choice but no choice in common. plus and minus are importance-weighted sign-specific attainabilities. Their unconditional mean is known.
- **price_known, price_unknown** average the minima of standardized width plus ten times failure, taking the minimum either before or after conditional averaging across signs. price_loss is their difference. This illustrates a common positive penalty with arbitrary units, unrelated to any tuned operational criterion.
- **rank_in** checks membership of the known-sign Stage 4 rank action. rank_joint, zero and raw are direct outcomes of the rank action, fractional zero and the unadjusted fractional hull on the full path, repeated as controls across menus.
- **direct_** denotes sampled-sign outcomes, **lo_** and **hi_** the simultaneous limits and **se_** the sample standard errors. group=all gives the unconditional analysis. coupled and rest give descriptive subsets of the same draws. The coupled event is the Stage 4 shared-bulk event. Unknown-sign probability calculations are optimized for the unconditional experiment.
