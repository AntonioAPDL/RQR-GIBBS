# Independent checks and R interface

From the Stage 5 implementation directory use the Linux prerequisites of [Stage 4](../../stage4-implementation/README.md). The R interface reuses its compiled C++ bootstrap and the Stage 3 GMP optimizer. Run the build commands before sourcing the interface.

    bash ../stage3/engine/build.sh
    bash ../stage4-implementation/study/build.sh
    python parity/small.py
    python parity/check.py
    python parity/deploy.py

For a short menu check use `python parity/check.py --smoke`. To recreate [the R probability table](policies.csv) from [the locked Python policies](../study/locked.json), use `python parity/export.py`. The deployment test recreates the export in temporary storage and requires identical bytes before testing selection.

## Applying a frozen policy

These are development policies for fixed positive absolute e, content .90, target .95. Training used two simulation laws at n=500. Transfer to a new distribution, tolerance or sample size can change reliability and efficiency. The finite-sample count safeguard concerns content. It does not guarantee finite-sample joint success.

    source("parity/mti5.R")
    set.seed(73573)
    x <- rlnorm(500, 0, 1.25)
    seed <- floor(runif(2, 0, 2^31))
    u <- runif(1)
    policy <- mti5_policy("adaptive")
    fit <- mti5_select(x, allowance="0.40", seed=seed, u=u, policy=policy)
    fit[c("status", "joint", "k", "features", "code", "action", "budget", "fit")]

Use a study-specific absolute tolerance decided beforehand. Sample responses are finite scalars. Pass either the vector or its Stage 3 prepared form. The bootstrap receives two integer words in [0, 2^31), low word first. The independent scalar u is a uniform draw on [0,1). Preserve all three numbers for replay. Fixing u across studies changes the deployment experiment.

To compare the same menu under two policies, compute it once and supply the same u to both. This couples draws for a paired comparison.

    menu <- mti5_menu(x, "0.40", seed)
    a <- mti5_choose(menu, mti5_policy("fixed"), u)
    b <- mti5_choose(menu, mti5_policy("adaptive"), u)

The interface also supports the sensitivity versions `dense_fixed` and `dense_adaptive`. Here fixed means the mixing probabilities are independent of the observed features. The individual actions still depend on the data. The policy rows use three binary digits for price above its cutoff, unprojected bootstrap clipping to zero and pilot leverage above its cutoff. Equality at either numerical cutoff goes to zero. A probability is assigned to each action even if multiple labels return the same hull. Sampling uses cumulative probabilities in [the study order](../study/menu.py), strict upper endpoints, and the last positive action for a residual rounding gap. The unrestricted diagnostic mixture is outside this guarded interface.

Read status first. With no qualifying scan count the inherited full-line fallback is explicitly outside the fitted-profile study. With tied responses, forced range or full pilot the underlying engine can return a count-only fit without invoking a policy. These cases have no joint claim. A numerical exception must be recorded as a failure. The distinct-sample simulation engine requires 1 < k < n. It does not silently break ties in the responses.

## Coverage of the tests

**Small rational problems.** [small.py](small.py) uses fractions to compare every integer start and every open unit-length segment in the start domain. The latter has fixed hull and an affine displacement, so it suffices to test whether its displacement image meets the requested band, treating endpoints and flat segments separately. Samples comprise every multiset on 0 through 3 and every subset of 0 through 7 for n=3 through 7, with reflected copies and duplicate input tuples removed. For each k from 2 through n the test checks zero, all exact absolute knot budgets and the adjacent binary64 values on either side of each positive knot. This gave 4,444 sample–count cases including 2,976 with ties, 29,896 GMP endpoint and count checks, 8,472 Python Scan checks at floating inputs and 22,320 restricted trajectory checks, including exact equality of the witness budgets. Python tests use distinct samples and k < n.

At equal minimal widths the lower endpoint wins under the inherited convention. Reflection then preserves the width but can change which minimizer wins. For example the two blocks of size two in (0,1,2) tie at allowance 1/2. Reflection chooses the left block again. Exact pointwise reflection of endpoints is only expected for a unique optimum. No positive-probability tie assumption is needed for the small rational comparison against the stated rule.

**Menu and trajectory.** [check.py](check.py) and [check.R](check.R) compare 16 independent samples in each of four Stage 4 laws and two sizes (500 and 5,000), plus their negatives. Screen keys use stream 501, with the additional laws and n=5,000 as software tests. Pairing uses the same bootstrap seed across reflections. All 15 actions and controls undergo exact R/GMP selection at Python's supplied binary budget followed by independent construction of the R budget and another hull comparison. Tests also compare the closed count, population content and signed failures with R CDFs and partial moments. The two trajectories, full and guarded, use the same supplied limits for the R frontier and Python enumeration. The R check includes the optimum at the lower limit and all later threshold changes through the exact upper limit. Repeated witnesses across paths count separately.

**Precision.** R computes the pilot on normalized centered responses, uses exact GMP subtraction of the computed inward step from the supplied allowance and exact arithmetic for the midpoint and grid. Python uses binary64 budgets. Shared bootstrap code was [tested separately](../../stage4-implementation/parity/README.md). The R and Python budgets and features can differ at rounding scale. Reported continuous errors combine dimensionless quantities and differences in population SD units. Endpoint equality on these cases does not imply identical decisions on every input close to a threshold. The tests impose an absolute continuous tolerance of 1e−9 and exact rank, count and event agreement.

**Deployment.** [deploy.py](deploy.py) and [deploy.R](deploy.R) use 32 samples from each primary screen law. They check the original data, their negatives, two power-of-two rescalings with exponents ±250, and the transformation 2x+4, scaling the absolute tolerance accordingly. For each of four guarded policies they compare the feature code, mixing probabilities, realized action and physical endpoints. Independent synthetic tests exercise all eight rows, both exact feature thresholds and policy randomization at a cumulative probability boundary. Invalid uniform variates and inherited count or full-line fallbacks are checked separately. Transforms reuse the same samples and give no additional statistical replication.

**Outcome on the locked study.** The full menu checks agreed on 3,840 endpoint decisions at independently constructed budgets, another 3,840 at identical supplied budgets, all population event flags and 29,844 trajectory witnesses. The maximum absolute monitored discrepancy was below 1.34×10⁻¹⁵. The deployment comparison agreed on 1,280 selections (64 samples × 5 transformations × 4 policies) and visited all 32 policy–cell combinations. All 24 synthetic boundary checks passed.
