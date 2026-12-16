# Constrained MTI from theory to submission

Decision record, 15 December 2026. Baseline manuscript 150a7b7. Theory dossier ad33c78. This is a proposed protocol. No new article edits, fitted models or confirmatory runs are authorized by this document.

## 1. What would make the article worth publishing?

For a fixed fraction of a population, how much shorter can an interval become when a small change in the retained mean is acceptable? How often does a rule estimated from one sample actually satisfy both requirements? Give readers the entire width curve for the first question and an explicit guarantee at a prespecified allowance for the second.

**Recommended route.** One paper on the target, computation and selection law. Include a distribution-free final content condition, and an inward correction with pointwise asymptotic joint protection for a fixed positive allowance. Put the exact Gaussian mode in the supplement. Keep honest finite-sample joint inference as a second project. Reunite them only if credible support or tail information, a real decision and competitive finite-sample widths all materialize. The current paper can stand without that extension.

The historical advantage over Young–Mathew does not isolate MTI. In 60 asymmetric cells with room to trim, earlier ECM and a separately simulated scan saved 18.93% and 18.69% against the historical reference. These are unpaired. A gain over a central interval cannot establish the added value of tilt. The decisive comparison is against the shortest scan at the same count and an ordinary empirical mean filter.

## 2. First priority — challenge the main argument

Freeze the original theory dossier. Keep a ledger of statement, assumptions, proof, counterexample, reviewer objection and resolution. Separate results needed for the paper from optional refinements.

| Claim | Required review | If it fails |
|---|---|---|
| Exact loss profile | Prove primal attainment, full characterization, knot handling and equality cases for general mass. Check endpoint atoms separately. | Restrict to distinct data and integer mass. |
| Statistical value of fractional fitting | Establish the comparison below. Distinguish target balance, observed balance and population balance in every table. | Report empirical equivalence wherever it holds. |
| First-order selection law | Reprove consistency, random-index substitution, sign after reflection, binding and inversion independently. Check both lower and upper active cases. | Retain exact fitting and certified content. Withdraw the joint approximation until repaired. |
| Joint correction | Check that pilot and refit share observations, the estimated scale is consistent, the count converges at the stated rate, zero clipping is asymptotically negligible and mass protection survives fallback. | Separate descriptive displacement results from confidence claims. |
| Contact and zero | Verify local empirical fluctuations, drift, moving domain, tightness and uniqueness. Check if the article needs any exact local law beyond the lower bound. | State the scope of the regular result, include numerical stress tests, omit unverified refinements. |
| Random crossing, arcsine and impossibility proofs | Obtain independent mathematical criticism. For the crossing proof check conditional core density and the passage from unconditional spacings to weighted random ranks. For lower bounds keep a single rule and fixed absolute tolerance across alternatives. | Park these results. They should not delay the main paper. |

### A decisive equivalence to state explicitly

For distinct observations and integer mass k, define A as the shortest closed hull of a fractional sample slice of mass k with mean displacement in the band. Define B as the shortest closed interval retaining at least k observations whose **ordinary** retained sample mean is in the band. Define C as the shortest admissible ordinary block retaining exactly k, with infinite width if none exists.

Then width(A) ≤ width(B) ≤ width(C). Every feasible B interval contains a block of m ≥ k observations. Sliding a fractional length-k slice inside it gives a continuous mean ranging from the bottom-k average to the top-k average. It attains the m-block mean. Its hull is feasible for A and no wider. The second inequality follows by inclusion. If any ordinary k-block qualifies, every noninteger slice has a hull containing two adjacent k-blocks. Their means bracket the slice mean. If both miss the closed band, one must be strictly below and the other strictly above. Monotonicity of block means would then rule out every qualifying k-block. Hence each feasible fractional hull in this case strictly contains a qualifying k-block, so width(A) = width(C) and equality holds throughout. With a common lower-endpoint tie rule the endpoints agree too. If no such block exists, A can use a k+1 hull with fractional balance. B may need additional observations. For example, take (0, 1, 2, 10), k = 2 and e = 0.1. The full mean is 3.25. The k-block means are 0.5, 1.5 and 6. A slice with weights (0, 11/18, 1, 7/18) has exactly the required mean and spans [1, 10]. The ordinary mean there is 13/3. Only the full sample qualifies for B. The three widths are 9, 10 and infinity. At zero allowance a proper whole block cannot match the full mean almost surely under an absolutely continuous sample law.

For fixed positive allowance and k/n approaching an interior fraction, a k-block approximating the population MPI qualifies with probability tending to one under the dossier assumptions. Thus the uncorrected methods are asymptotically identical with high probability. Do not promise a persistent width advantage for fractional fitting over the ordinary filter. Its contributions include exact representation, continuity of the underlying target, a solution even at zero, and a basis for inference. Test the equivalence as a software invariant. Any systematic performance gap where an ordinary k-block qualifies is a debugging signal.

### Priority claims

Attribute barycenter slices and the centered path to the shadow literature, the regression dual to quantile regression, content asymptotics to the shorth literature, and Gaussian active constraints to stochastic optimization. See [empirical audit](stage1/empirical_prior.md) and [joint audit](stage1/asymptotic_prior.md). The defense should rest on the loss-to-profile construction, discrete binding and its implications for confidence. The smooth counterexample to one-score elicitation is worth prioritizing if independently checked. Avoid claiming an original Gaussian distribution, generic fractional trimming or the first occurrence of an uncorrected half-probability.

## 3. Decide what the user of the method specifies

The primary guarantee concerns iid continuous scalar data, a fixed content c, confidence 1−α and a predeclared absolute allowance e in response units. Varying e in a figure describes a frontier. Choosing e after seeing the curve needs simultaneous inference or a separate decision rule. Content protection at a fixed count holds across the curve. Pointwise joint protection does not.

Display e divided by a known population SD for simulation comparisons. If an analyst sets e to a fraction of the sample SD, derive the extra scale influence term and change the covariance and moment assumptions. A separate standardized finite-sample benchmark in the dossier avoids fitting an SD but may be wide. Do not conflate the two. At zero allowance report exact fractional balance, population estimation error and shrinking equivalence margins. Honest exact population equality has a different feasibility limit.

## 4. Software before scale

1. Build a standalone R reference with functions for sorted slices, the complete frontier, a fixed-target fit, integer scan count, common and correlation-adjusted refits, and independent evaluation. Keep the target, count, choice of penalty, empirical displacement and claimed guarantee explicit in returned objects. Use a shared sort and prefix sums. Preserve a minimal single-sample API.
2. Cross-check against [rational reference](stage1/check_stage.py), [Gaussian mode](stage1/penalized.py), independent LP and exhaustive ordinary-block enumeration. Include the regression case (0,1,2,5,8,12), k=3, e=2. Width must be 4. Center sums, compare scaled inequalities and use exact fallback for ambiguous computations. Preserve intended rational inputs when supplied. No arbitrary tolerance that admits truly infeasible blocks.
3. Test affine equivariance with transformed allowances and priors, reflection with explicit tie conventions, monotone frontier, exact saturation, atom aggregation, constant input, near ties, huge offsets and very small spreads. For penalized fits verify primal–dual agreement and effective mass nq−λ/ω. Do not transfer distinct-sample confidence claims to tied records without a proof.
4. Reproduce all archived selected targets before replacing ECM. The earlier 3,004 winner audit supports numerical accuracy at those targets. It does not test discarded candidates. On a small paired cohort retain the entire menu, original flags and failures. Compare fixed-target objective, counts, eligibility, winner and tie handling. If they disagree, report causes before deciding whether a surrogate replay is defensible.
5. Profile end-to-end. Add C++ only where sorting, repeated fits or precision checks dominate. Record versions and follow repository package-build instructions. Test the R and compiled paths on identical input. Preserve a slow transparent oracle in tests.

**Exit test.** No unexplained disagreements on exact feasibility, minimizer or eligibility. Every output identifies whether it is a fractional fit, ordinary hull, content-certified selection or joint procedure. Failure to return never silently vanishes.

## 5. Resolve the efficiency question on development samples

Use common observations for every comparison. Break the question into changes of one ingredient at a time.

| Comparison | What it isolates |
|---|---|
| Shortest block vs ordinary constrained block vs fractional fit at the same count | Price of observed balance and frequency of exact equivalence |
| Fractional fit vs inward-adjusted fit with the same count | Cost and benefit of inference for the retained mean |
| Simultaneous count vs local Gaussian count, same objective | Cost of distribution-free content protection. The local version has weaker claims. |
| Common vs fitted-correlation margin | Whether estimating dependence buys meaningful width at the same reliability |
| Known vs estimated influence scale, and first feasible vs optimal block | Whether tail estimation or rank selection explains slow convergence |
| Original DP menu vs count on that menu vs full block search | Separate posterior gate, fitting and candidate restriction |
| Honest bounded methods vs same-count control | Cost of protecting the mean with a finite-sample guarantee |

**Default contender.** Start with the exact count and the common inward margin. At c=.90 and nominal 95%, the limiting common margin is 1.6913 standard errors. The plug-in margin was about 1.678 in the earlier Beta example. A more complicated adjustment must earn its place in a paired comparison. Use both until the choice is locked.

**First failure to explain.** The stage 1 lognormal experiment achieved .896 at n=500 and .934 at n=5000 with plug-in correction. At n=500 mass passed .9905 and mean passed .9025. Examine influence tails, variance bias, realized budget clipping and the rank difference from the first feasible block. Use true scale only as a diagnostic. Repeat at matching population skew with lighter tails. If the failure persists, narrow the practical recommendation, preserve the failure table and avoid presenting a large-sample statement as a reliable small-sample rule.

## 6. Reduce conservatism in order of scientific value

- Quantify the cost first. Compare the known-law constrained frontier, empirical fit, exact content fit, corrected fit and honest bounded rule. Report incremental width and reliability separately. The gap from an oracle is not by itself avoidable conservatism.
- For the main paper, investigate predictable gains from changing the confidence allocation with prespecified rules. If imposing the exact scan count, preserve it throughout. Optimizing a smaller count changes the guarantee. Prefer the simpler common correction if paired precision cannot separate it from the correlation adjustment.
- For the companion, benchmark the standardized sufficient count, guard, nested rule and pilot hybrid under fixed known support. Compare to the lower bounds in [limits.md](stage1/limits.md). At n=100 and Beta(1,8) with fixed absolute allowance .05 times the reference SD, the expected width lower bound already exceeds 8.47 SD. Pursue savings where headroom remains.
- Next investigate joint scan and rank crossing probabilities, safe reuse of discrete error slack, confidence bounds for excluded first moments, and better tail assumptions if independently defensible. Do not select a winning test, direction or error split on target data without simultaneous control. Use rare-component and reflected laws as adversarial controls. Retire a variant whose gain comes primarily from treating an invalid tail bound as known.

## 7. Freeze confirmation only after the above decisions

Maintain comparability with 12 original laws and nine designs, but use a tiered design. Rerun the cheap new estimators and direct baselines throughout. Reuse historical aggregates only as labeled context. Regenerate individual historical samples when a paired claim needs them. A full rerun of expensive ECM or Gibbs computations is justified only for live claims those computations support.

**Primary cells.** Emphasize skewed, nonmonotone interior-mode and decreasing-density laws separately. Retain symmetric Normal and t3 controls. Stratify by whether the count permits trimming. Predeclare fixed allowances for the main question. Keep the old grid 0, .05, .10, .20, .30 and unrestricted in population SD units for descriptive curves. At a fixed allowance report the actual regime, including whether the constraint binds.

**Stress cells.** Add mirrored skew, matched tail behavior, rare contamination, multiple modes, near-contact and zero. Use oracle saturation and local n-dependent perturbations only for theory diagnostics. Do not pool across conflicting assumptions. Report standardization sensitivity because a large SD can obscure the effect of a heavy tail.

**Estimands.** Record p, signed and absolute displacement, both pass events, their intersection, failure categories, tails omitted, width, population frontier gap, fallback, budget clipping, runtime and the fraction of support used. Separate unconditional success from conditional-on-return widths. Where the full support can be infinite, report frequency and quantiles explicitly. Do not rank methods by width alone when feasibility differs.

**Precision.** Before confirmation choose one primary contrast and a scientifically defensible materiality threshold for width. For pointwise binomial precision near .95, about 7,300 runs give an approximate 95% half-width .005. Plan matched contrasts using the SD of within-replicate differences. Use exact intervals for success and predeclare simultaneous adjustments for any across-cell assurance. If no useful threshold is defensible, report effect sizes and uncertainty without a winner declaration. A theorem requires proof, and a simulation cannot certify uniform validity.

**Execution.** Lock protocol, environment, commits, data checksums, method settings, stable per-cell and replicate seeds, failure conventions and manifests. Budget from measured pilot throughput. Use immutable input IDs, resumable chunks and atomic outputs. A restart must reproduce completed chunks. Keep all failures and record diagnostic reruns separately. Never stop when a result first looks favorable. Reconcile expected keys before generating tables. Use fresh data streams after any post-pilot tuning.

## 8. Keep the application off the critical path

Remove the pharmaceutical example from the proposed submission. Preserve the code and existing evidence. A replacement must identify who actually selects the range, what retained fraction means, why the same variable's retained mean affects a decision, how the allowance is chosen, and what population is sampled. Ask whether direct enumeration already solves the practical problem.

Sand is useful for testing inactive constraints and volume weighting. In the existing fixed-lot exercise the population optimum already met the proposed mean limit in both lots. Berkeley patches are useful for studying a binding constraint with abundant unlabeled data. Direct evaluation of that corpus may be easier than certification. Neither is yet a compelling primary application. For microspheres verify whether diameter, mass or drug loading is the target. Controlling loading via a diameter interval is a different statistical problem.

For a fixed list sampled independently with replacement, justify the sampling design and the treatment of atoms. A continuous iid theorem cannot be quoted automatically. For correlated batches, name the independent units, specify within-unit sampling weights, and derive an appropriate cluster-level limit or finite-population bound. Substituting an effective sample size in a uniform scan is unjustified. Do not expand this paper into dependent inference merely to keep an example.

## 9. Manuscript and stopping decisions

Write a theorem skeleton and table shells before launch. The submission sequence should be the decision problem, population frontier, loss and exact fit, finite content and asymptotic joint inference, comparisons, limitations. Lead with a frontier figure. Include one matched width-versus-mean-risk figure, one reliability table showing both failures and one exact example. Put proofs, Gaussian modes, DP threshold interpretation and historical comparisons in the supplement. Retain the random-rank theory there only if independently checked and useful to readers.

Before release generate all numerical statements from versioned results, audit the abstract and appendix against them, compile and visually inspect, reproduce from a clean checkout and freeze a review commit. Preserve historical results and unsuccessful variants. Merge only after review.

**Recommended first milestone** Start with the equivalence result, the common-margin theorem, the exact R reference and the light-tail versus lognormal diagnostic. A production launch is a separate decision. A negative result on the correction still leaves a coherent paper about the profile, its exact fit, reliable content and the limits of empirical mean preservation.
