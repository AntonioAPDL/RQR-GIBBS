# Stage 4 implementation brief for Pro

## Assignment

Implement a development study of joint reliability for scalar constrained mean-tilted intervals (MTI). The question is whether a rule using one iid sample can reduce mean failures on skewed laws without routinely paying the width cost of exact empirical balance. Separately quantify the value of credible outside variance information. Complete the proof audit and development experiments even if every new estimator fails. Stop before manuscript revision, application selection, merge or confirmatory runs.

Use AntonioAPDL/RQR-GIBBS, branch research/mti-stage4-design, based on 4e14897b58281fad1135c85d54ce33b793566092. Read AGENTS.md. Branch from the verified design commit to research/mti-stage4-reliability. Preserve the input directory and earlier stages. Write source and compact evidence under docs/theory/constrained-mti/stage4-implementation. Keep draws, library builds and raw traces outside Git. Commit, push and verify the remote tree using a fresh checkout. Report the commit and reproduction commands.

Start with [the new derivations and paired pilot](theory.md), [Stage 3 results](../stage3/RESULTS.md), [revision plan](../RESEARCH_PLAN.md), Stage 2 [joint theorem](../stage2/joint.md), [tail diagnostics](../stage2/diagnostic.md), [local theory](../stage2/local.md), [standardized allowance](../stage2/standardized.md), [scan](../stage2/scan.md) and [Stage 1 limits](../stage1/limits.md). Record a claim ledger separating established results, verified numerical calculations, hypotheses and rejected ideas.

**Recommendation.** Advance the constrained decision and exact profile regardless of the correction study. For now retain finite-sample content and pointwise asymptotic joint inference as separate claims. Stage 4 should determine how much operational advice the evidence supports. No loss function for the research choice or scientific tolerance for shortfall has been specified. Report a frontier of tradeoffs. Do not declare a globally optimal correction.

## 1. Reproduce before extending

From the repository root with the [Stage 3 dependencies](../stage3/RESULTS.md) run

    bash docs/theory/constrained-mti/stage3/reproduce.sh --check
    cd docs/theory/constrained-mti/stage4
    sha256sum -c evidence.sha256
    python ceiling.py
    python check.py
    python frontier.py
    sha256sum -c evidence.sha256

The preparation used Python 3.12.16, NumPy 2.3.5, pandas 2.2.3 and SciPy 1.17.0. The Python tables reproduced byte for byte. Keep assertions enabled. Preserve any disagreements as minimal fixtures. Compare counts, endpoints, statuses and actual population decisions before floating errors. Reuse the compiled R interface, exact scan, rational threshold semantics, stable normalization, prepared samples and restart tests. Check cross-language equality at a shared budget before checking the numerical construction of that budget.

Primary endpoint is the unconditional joint event p(I) ≥ c and |D(I)| ≤ e for a closed interval, D being its conditional population mean minus the full population mean. Confidence is .95. Fix c=.90, e=.10 times the generating population SD **as an absolute input** for the main simulations. Expose only x, c, e, confidence and algorithmic randomness to data-only estimators. They may not recover the true SD by multiplying e by ten, access the law label, observe latent uniforms or estimate error on the same population outcomes used for scoring. Add budgets .05 and .20 as separate prespecified sensitivity analyses. Keep the random standardized target and fixed absolute analysis separate.

## 2. Finish the feasibility theory first

Independently derive the count-restricted bound in theory.md from both the extrema of the admissible intervals and the conditional law of the end ranks. Verify the correct order n−k+1, disjoint low/high excess losses, saturation when a=0, k=n, reflection and e=0. Use a uniform law with analytic d and at least one two-sided active failure case. Check monotonicity in k and e at fixed n,c. Increasing n changes the chosen count, so do not assume monotonicity across designs.

Recalculate all 108 classifications independently of the original quadrature, using high precision around .95 and alternative integration or analytic bounds. For a rigorous numerical enclosure exploit that r(v) decreases with v and hence so does the binomial tail. On each subinterval [l,h] bound its integral by the endpoint probabilities times h^n−l^n. Enclose the inversion and split point too. With interval arithmetic or proved distribution-specific error controls this yields certification. Otherwise document the remaining numerical assumptions. Do not equate repeated quadrature with a certified bound.

Use the three levels of action explicitly.

1. Unrestricted intervals inside the range, with arbitrary interior endpoints.
2. The same with at least k observations. The bound is sharp for this class with knowledge of F.
3. Observed endpoint pairs or, more narrowly, the actual empirical MTI path. The second bound is sufficient for exclusion. A full-range success probability above .95 proves attainability for observed pairs, without establishing good width or attainability on the fitted path.

At .10 SD, 27 cells are excluded and the full range clears .95 in the other 81. Within these 81 there are 15 forced ranges, 18 two-deletion cases and 48 with more room. Preserve the excluded cases as negative controls. No additional general endpoint-oracle formula is needed to classify this grid. Pursue one only if the two bounds straddle the target in an important new design. Recheck these counts when e changes.

## 3. Determine which source of error can be improved

For each sample record the population-optimal mass-c interval where identifiable, the pilot and adjusted intervals, influence SD, omitted tails, count slack, tilt, actual closed mean, effective budget, side of failure and width. For dispersion or apparent inactivity do not substitute a convenient active optimum. Audit strict activity, contact and uniqueness numerically or analytically for each law. Use the Stage 2 sign convention s = −sign(D*) at activity.

For oriented score φ = sψ use the same samples to compare

- the linearized event at the population endpoints with true v, empirical frozen-score SD and fitted pilot SD,
- the corresponding full refits at the exact count,
- the known-variance and independent-reference versions below,
- the best attainable joint outcome over every empirical profile change for budgets between zero and e.

Report paired transitions in both directions at each change. Quantify the effect of random membership separately from scale estimation and discrete refitting. Verify the identity for the fitted slack by saving the signed population and empirical displacement, fitted slack, difference between the closed and weighted displacement and the standardized linear approximation residual. Plot the residual distribution overall and near the decision boundary. A decomposition of event changes depends on intervention order. Include the reverse ordering for the two largest effects. Distinguish descriptive conditioning on failure from an identifying intervention.

Reproduce the entire profile by merging absolute knots and handling equal thresholds together. Save the narrowest successful point only as a law-informed diagnostic. A success can disappear and return. Never assume monotone success in the budget. At zero fitted tilt, evaluate against the same positive e and report the cost in width. Fixed zero is a comparator with a different population target.

## 4. Implement only these first candidates

### A. Primary data-only experiment

Keep common fractional and ordinary fits, the correlation rule, raw fractional, shortest scan and zero-tilt controls. Preserve the scan count throughout. Do not tune a constant across these pilots. The common multiplier is already sharp in its Stage 2 class. The earlier skewness inflation and sample-SD substitution did not solve the problem.

First test a **studentized bootstrap of the centered pilot score**. Conditional on the fitted sample, orient the closed pilot displacement score toward violation as above, center it, draw n scores with replacement, then form the root sqrt(n) times the resampled mean divided by the resampled SD with divisor n. Take the upper quantile at confidence divided by Φ(z_c), where z_c is the Stage 2 scan limit. With B resamples use ascending rank ceil((B+1) times that probability). Use the maximum of the common multiplier and that quantile as the first candidate. This deliberately rules out reductions in the inward adjustment. Record the frequency and cost of that safeguard. Treat zero resampled SD conservatively as a positive infinite root, log it and use budget zero for infinite critical value. Expose any invalid original pilot using the existing status convention. Recompute with negated responses. Do not bootstrap the nonsmooth width minimizer as if it were a smooth mean.

Before large runs prove or delimit first-order validity. Under the unique-optimum, finite-second-moment, fixed-e conditions, show empirical L2 closeness to the fixed active score using a shrinking symmetric difference and integrability. Verify that the largest centered pilot score divided by sqrt(n) times its empirical SD vanishes in probability. Conditional iid triangular-array CLT and conditional consistency of the resampled second moment by truncation should give a normal limit for the root. Prove this carefully with random orientation at inactivity handled separately. With B growing, justify the quantile by conditional concentration and continuity. Apply Stage 2 to the resulting random budget. Fixed B leaves Monte Carlo randomness. A conservative floor alone does not prove exact limiting equality or finite-sample improvement. At finite n the empirical bootstrap cannot generate a missing extreme. Test that failure explicitly. Do not claim a second-order improvement without a uniform bound on the fitted-score and decision remainders.

Use 399 draws for initial screening, then 1,999 on a fixed subset using nested streams to check endpoint sensitivity. Avoid materializing huge matrices. Benchmark time and peak memory first. If unstable or costly, restrict the follow-up to adjudicating uncertainty in the screen. Do not present a stochastic approximation as exact.

### B. Separate external-information experiment

Use the variance identity and consistency result in theory.md. Implement four regimes with the same primary observations and fixed allowance.

- True global variance with fitted within-interval variance. Include true response SD as a simpler upper-scale comparator and true influence SD as a separate oracle.
- Independent reference variance from sample sizes n/2, n and 4n using common nested prefixes. Report total information and wall time. Include the common estimator on pooled data at the appropriate recomputed count when the reference observations are actually available and exchangeable. Pooling is unavailable when only an aggregate is shared.
- Perturb the supplied SD by −10% and +10%, holding the absolute tolerance fixed. Include one reference with the same bulk but a different tail. State what an application would have to justify.
- Same-data global variance at the empirical pilot proportion as a numerical identity check, followed by the nominal-c variant to detect a pure mass substitution effect.

Record negative estimated radicands before truncation. Check that variance inputs and conditional variance use consistent units. Demonstrate that a consistent variance input is sufficient for first order under the assumptions. A small independent dataset or misspecified variance does not ensure it. If no plausible outside source exists, retain this arm as a mechanism experiment only.

### C. Conditional extension

If the bootstrap fails in the high-skew cells, retain the failure. Consider one extension only if its added assumption is credible, such as an externally specified tail-moment bound. Prove its fixed-score control first, then handle selection by simultaneous protection, localization with quantified remainder or another valid device. Compare with the existing known-support constructions. An inequality for a fixed mean cannot simply certify a selected interval. Defer the full bounded-support companion, broad multiplier searches, new Bayesian machinery, adaptive e selection, dependence and extrapolation to separate protocols.

## 5. Development design and stopping rules

Use master seed 31071963, fresh experiment IDs 411 for screening, 412 for independent development replication, 413 for stress. Reserve 401 and 402 as already examined. Use stable integer keys for law, n, replicate and substream. Share primary observations across methods. Separate auxiliary variance draws and bootstrap indices. Save the protocol hash, generated sample hashes and failed inputs. Test interruption, corrupted chunks and serial versus parallel output before scaling.

1. Screen the four Stage 3 diagnostic laws at n=500 and 5,000 with 500 paired replicates per cell. Verify reflection and R/Python parity on at least 32 per cell. For a decision near the cutoff inspect simulation error and the actual selected interval. Keep the screen diagnostic.
2. Before seeing stream 412 freeze methods, primary contrasts and failure rules. Primary contrast is bootstrap versus common joint success at log SD 1.25, n=500, with paired width change and upper width quantiles as co-reported costs. Replicate in the bounded match and at 5,000. Secondary contrasts cover the lighter lognormal and exponential. Use 2,000 fresh paired replicates per cell if computationally feasible. For expensive methods project costs from measured runs first and record any reduction before looking at the fresh outcomes. At .95 this gives about one percentage point marginal 95% half-width. For matched binary differences use the variance of within-pair differences, with gains and losses reported separately.
3. Stress the surviving candidates under normal, Student t with three degrees of freedom, a reflected severe lognormal, the Stage 2 contact design at its own content and a rare component. For example mix N(0,1) with N(12,1) at weights .002 and .01 for n=500. Compute exact moments analytically, report the no-contamination probability and condition descriptively on observing none. Use stable CDF and partial-moment calculations. At least one fixed law must persist across n. Keep varying-law stress separate. Include the n=100 infeasible example to check that no procedure inside its action class exceeds the ceiling beyond simulation uncertainty.
4. Record attempts, successful returns, full lines, sample ranges, numerical failures, clipped budgets, both population pass events, joint success, signed misses, empirical balance, width mean, median, 90th and 99th percentiles, and incremental cost versus raw and common fits. Show exact pointwise binomial intervals and paired uncertainty. Infinite widths stay infinite. Do not pool forced and flexible cases. Do not characterize a 99th percentile from five upper observations as precise.

**Advance** a candidate to consideration for confirmation if the assumptions and first-order argument survive, the gain replicates under fresh streams, and it remains competitive when both width and reliability are considered. **Defer** if width is materially worse with no corresponding reliability gain, improvement depends on unavailable information, results hinge on a few draws, or the proof fails. Without author-defined materiality or an equivalence margin, report effects and uncertainty and leave the practical choice open. No repeated optional extension until .95 is reached.

## 6. Literature and publication decision

Use [data-driven nonparametric tolerance sets](https://doi.org/10.1080/10485250903248668) as a starting point for selection after observing order statistics. Contrast a count-protected content guarantee with the law-specific probability that a successful interval even exists. Search nonparametric tolerance regions, sample spacings, trimmed means, moment-constrained intervals, statistical feasibility and random coverage. Track whether endpoints interpolate and whether the restriction involves a conditional mean, the midpoint or a confidence interval for the overall mean.

Use [Delaigle, Hall and Jin](https://arxiv.org/abs/1001.3886) for Studentized-tail and bootstrap context and [Catoni](https://arxiv.org/abs/0909.5366) for heavy-tailed mean estimation with additional information. Read the actual theorems and check tail orders and moment conditions before importing any rate. Trace citations in both directions, including the prior Stage 1 audit. Record pages, theorem numbers, parameter mapping and the strongest overlapping statement. None of these starting references establishes priority or directly validates the adaptive MTI. Do not advertise novelty based on an unsuccessful keyword search.

Deliver a compact PDF with source, proofs or explicit gaps, tested code, small CSV ledgers, executable reproduction command and a table of decisions on each claim. If data-only corrections disappoint, recommend centering the paper on the empirical profile, joint asymptotics, feasibility limits and frank finite-sample diagnostics. If only the external-information arm works, label the additional information in the title of that analysis. Keep historical ECM results as context. Never substitute newly fitted results for an archived experiment. A negative result is a completed Stage 4 when the mechanism, evidence and limits are documented.
