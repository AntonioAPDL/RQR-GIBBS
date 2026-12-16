# Stage 3 implementation brief for Pro

## Assignment and stopping point

Implement and validate fast, reproducible scalar constrained MTI estimation. Deliver a working R interface, an independently verified computational core, matched pilot results, historical comparability audit and a recommendation on readiness for a later confirmatory study. Do the work, including test runs and corrections. Commit and push to a new research branch off the current research record in AntonioAPDL/RQR-GIBBS. Suggested name research/mti-stage3-engine. Preserve main, the manuscript, reported tables, archived experiments and Stage 1 and 2 reference files. No production launch, article rewrite, application replacement or merge in this assignment.

Read AGENTS.md. From research/mti-revision-design verify ancestry of e9a9e2223597f17f3cc496a32967961940408799 and inspect subsequent changes. The research directory is docs/theory/constrained-mti. Start with RESEARCH_PLAN.md, stage2/README.md, empirical.md, joint.md, comparisons.md and diagnostic.md there. Read scan.md, standardized.md and local.md before implementing their respective options. Keep code and tests in a dedicated module and small reports and manifests under stage3. Follow repository rules for local caches and any external packages. No external package checkout is needed for the new scalar core. If access to the legacy environment is missing, complete the independent work and identify exactly what replay is unavailable.

## 1. Reconcile the paper with the research design

The submitted decision is the narrowest connected interval retaining population mass at least c with absolute retained mean shift at most e. The estimand is distinct from the empirical loss minimizer, the certified count and the realized population performance. Keep all four in the output.

I checked main.tex and figures/data/mti_fixed_prior_20261115/simulation_cells.csv. There are 288 method rows, 8 distributions, 9 designs and 4 methods (ECM, Gibbs, Young–Mathew and Wilks). The previously proposed 12-law study is an expansion. Do not label 108 cells historical. Build a keyed manifest from the source, match definitions to generators and confirm actual parameters, scaling, attempts and return conventions before comparison. Recompute the following exact scan counts at 95% using decimal design inputs.

| n | c | minimum k | n-k |
|---:|---:|---:|---:|
| 50 | .90 | 50 | 0 |
| 100 | .90 | 98 | 2 |
| 100 | .95 | 100 | 0 |
| 500 | .90 | 467 | 33 |
| 500 | .95 | 487 | 13 |
| 500 | .99 | 500 | 0 |
| 1000 | .90 | 924 | 76 |
| 1000 | .95 | 968 | 32 |
| 1000 | .99 | 998 | 2 |

For k=n the only tight full-count hull is the sample range. Its observed mean is the sample mean. Its population displacement need not vanish. Thus 24 of 72 historical cells have no width choice under this gate. Another 16 allow at most two deletions. Report these strata separately and retain all cells for unconditional reliability. Assess potential width gains mainly in the remaining 32. These facts concern the new scan, irrespective of what an old method returned.

## 2. First reproduce, then optimize

Run the Stage 2 README tests in a clean checkout and preserve toolchain versions. Baselines include 3,648 exact R comparisons, 1,000 independent ordinary-filter cases, 72 paired refits, 180 count checks and 15 Gaussian roots. Run check_tables.py and record input hashes. Include stage1/check_stage.py and penalized.py as independent references where applicable. Preserve failures as minimized fixtures. Resolve disagreements from definitions and independent certificates before using either implementation as an oracle.

Two probes accompany this plan. Run Rscript --vanilla probe.R and python integer_probe.py from stage3. Results on the preparation host with R 4.5.0 and gmp 0.7.5 are indicative only.

| n | R count ms | R single fit ms | R two-pass inference ms | R frontier ms | Python endpoint probe ms |
|---:|---:|---:|---:|---:|---:|
|100|1|3.6|8.2|5|.046|
|500|6.4|17.6|28.6|62|.268|
|2000|33|61|118|997|1.446|
|5000|126|171|375|7449|3.516|

Different draws, timers, payloads and implementations preclude a speedup claim. The last column covers only distinct binary64 data, integer mass and one finite allowance. The probe passed 1,280 exact endpoint checks including near thresholds and very different binary exponents. R frontier scaling suggests repeated object extraction or copying. Profile allocations before attributing a cause. Never build the whole frontier just to fit two allowances.

A reproducible issue in Stage 2 is especially important. Take x_i=(i/500)^2 and e=.01. Multiplying both by 1e-180 or 1e170 changes the R status from adjusted to count only, unstable influence scale. The raw square underflows or overflows. This is an engineering failure, separate from the statistical failure under skewness. Add these as regression tests, including reflected data and raw and capped SD modes. The reference remains valuable for exact hulls.

## 3. Implementation strategy

Maintain the Stage 2 public semantics. Offer an explicit reference backend and a fast backend. Keep fixed tilt, constrained profile, ordinary at-least and exact-k filters, frontier, exact count, pilot and refit, and independent evaluation separately callable. Reuse one sort and prefix representation. Cache counts by exact design and Gaussian constants by design and accuracy. Distinguish empirical mass m from required population c. A nearest integer approximation to a fractional mass changes the optimization problem.

**Preferred first kernel.** Use an R-facing implementation with a small compiled core where justified. Benchmark exact common-denominator integers before attempting error-prone floating filters. For finite binary inputs and allowance choose a power-of-two denominator D so X_i=D x_i and E=D e are integers. An exact rational allowance a/b can instead be compared by cross multiplication. With S the total and S_j the k-block sum in scaled units define

    R_j = n S_j - k S
    R_(j+1) = R_j + n (X_(j+k) - X_j)
    admissible iff |R_j| <= n k E.

Indeed R_j/(nkD) is precisely the displacement. Compare widths by integer differences. With no qualifying k-block, the unique negative-to-positive crossing gives interpolation -R_j/(R_(j+1)-R_j) and its k+1 hull. A zero knot is itself admissible. This proves the kernel for distinct integer-mass cases by Stage 2 Theorem 2. The method has linear arithmetic work after sorting. For a binary64-only kernel D=2^1074 always suffices, |X_i|<2^2098 and |R_j|<2^2099 n^2. Tighter shared exponents usually save work. Prove intermediate bounds including products before using any fixed-width path. Otherwise use GMP integers. No signed overflow, arbitrary feasibility epsilon, fast-math reassociation or silent conversion of decimal strings to doubles. Keep a rational fallback for general masses and ties until a faster method passes the same tests.

**Frontier.** Merge displaced knots on each side of zero, grouping equal absolute thresholds before recording a winner. At integer k include the zero hull. At general mass include both grids t=i and t=i-m plus the zero. For fixed nonzero tilt interpolate exactly at its own crossing. Return changes, including changes of the lower endpoint when width ties. Use compact index records and preallocation. Expose reconstruction of positive weights on demand. For ordinary closed means aggregate duplicates and use the monotone right endpoint argument in empirical.md. Preserve the lower-endpoint tie rule, then minimum absolute tilt and deterministic start. Reflection can change tie winners. Compare sets of optimizers or adjust the tie rule in those tests.

**Inference.** Center exactly or with verified safe scaled subtraction. Compute the scores and the SD entirely in normalized units using a power-of-two scale, compensated reductions and scaled sums of squares. Transform the budget and outputs back once. The justification is that under Y'=a+bY, absolute e scales by |b|, tilt by b, and the oriented score and its SD scale by |b| at activity. For a standardized allowance eta stays fixed, and the SD score also scales by |b|. Verify the equivalence numerically including the cap and local ratios. Use high precision or explicit numerical failure if transformation erases relevant distinctions. Compare the two backends at identical supplied budgets first, then compare computed budgets, selected ranks and actual membership. Machine closeness alone cannot resolve a discontinuous decision. Escalate ambiguous root and threshold comparisons or document a deterministic conservative numerical convention.

Use the exact scan recurrence for c in [1/2,1), confidence in (1/2,1). Verify the minimum k by checking both sides. Use full support on infeasible counts, retain the sample range at k=n, and distinguish both from an error. Report count-only status for ties or degenerate pilots. Never infer the continuous-law mean theorem from the count lemma for atoms. Keep local adjustment limited to supported absolute fractional fits. Validate the local equality case r=r0 explicitly, including the fitted zero, threshold flag and status. Call the actual root solver for the correlation adjustment, or bound interpolation error. Keep the common margin as the default asymptotic comparator.

Return endpoints, width, mass, fractional start and tilt, ordinary count and shift, pilot, scale, margin, effective allowance, orientation, flags, status, reason, backend and numerical fallback. Report any nonfinite outputs deliberately. Validate closed membership again after software conversion or rounding. The ordinary option must obey its own empirical allowance at both passes. The fractional option can violate it on the closed hull. Never discard such cases.

## 4. Acceptance tests and performance decisions

Before benchmarking, repeat all legacy checks against each new backend. Expand tiny exact enumeration to include tied atoms, singleton infima, m=n, noninteger knots, unattainable tilts, rational strings, nextafter perturbations on both sides, all-equal inputs, close values on huge offsets, reflections and permutations. Check the primal-dual equality and enumerate candidate endpoints independently. Exercise k=n-1 and k=n, impossible counts and multiple optima. When a common k-block qualifies require identical A/B/C minimizers. Otherwise test that every B interval contains the fractional winner for distinct integer data. Explicitly test the known exceptions for ties and fractional mass. Include randomized whole-frontier verification at every knot and between knots. Compare exact widths and ranks, not just relative objective error. No unexplained disagreements may remain.

For continuous paired samples verify the cross-language pipeline from raw values, exported losslessly, through pilot, final endpoints, count, clipping and evaluation. Independently recompute population probabilities by CDF and partial moments, checking a subset by quadrature. Use survival or log differences when subtraction is ill-conditioned. Record all status changes. The score scale is an empirical SD with divisor n. The application of a plug-in estimator to an adjustable allowance does not authorize selecting that allowance from the same curve.

Benchmark matched inputs at n=50,100,500,1000,2000,5000, then probe larger sizes only for scaling. Include repeated designs with and without cache, pilot and refit, frontier materialization, tied fallback, end-to-end R overhead and peak memory. Randomize order, warm up, use enough timed repetitions to exceed timer resolution, and report medians and upper quantiles over samples. Test serial versus parallel output hashes and interrupted restarts. Choose the simplest backend meeting measured campaign runtime and memory needs. A reference fallback is acceptable if measured infrequent and disclosed. Forecast wall time from the actual cell mix, including the slowest paths and scheduling overhead. Do not infer full-run cost from a kernel timer.

## 5. Historical evidence and ECM replay

Separate the archived application, the current simulation tables and earlier calibration menus. The 3,004 archived selected ECM cases in stage1/mode_audit.py concern application fits. They do not establish equivalence on a simulation menu or on discarded targets. main.tex uses the November 15 fixed-prior reporting family. Trace its provenance.json, reporting_provenance.json and application/config/mti_fixed_prior_* before using the earlier mti_ecm_article_20261111.json. That earlier config's validation config and policy checksums matched in the planning checkout. Its two raw result CSV paths were absent and the checkout was shallow. Check full history and authorized local archives where available. Do not assume missing ignored runs can be recovered by fetching Git history.

Inspect application/R/rqr_mti_ecm_adaptive.R, rqr_mti_ecm_profile.R, rqr_mti_intercept_profile.R and rqr_mti_profile_selection.R. Trace the real call path, active policy, coordinate system, priors, penalty, learning rate, endpoint inclusion and fallback. Reproduce existing winners if the inputs permit. Then replay every attempted target on a small paired cohort covering active and inactive filters, near-threshold DP values, nonreturns and difficult skew. Keep original order, rejected iterations and adaptive stopping. Compare objective certificates, displayed endpoints, counts, base mass, posterior eligibility, tie and selected winner. Include a fixed menu replay and a separate end-to-end adaptive replay if candidate generation depends on earlier results.

Use the shifted-mass Gaussian solution only within its actual prior and penalty assumptions. Compare finite-iteration ECM with the same penalized objective first. Separately change to the unpenalized fit, then the gate, then the search space. For concentration one the DP gate at the exact beta threshold equals the count cutoff when base mass is interior. The historical .995 need not implement it. Preserve the distinction between a generalized Bayes mode and a predictive or posterior mean. If raw replay fails, label new paired simulations reconstructions and keep historical results descriptive. Do not replace legacy outputs.

## 6. Limited development experiment

Prioritize pipeline verification. Use a frozen seed mapping from master seed 31071963, experiment ID, law, n and replicate, independent of method and worker. Share the observations across budgets, methods and content levels when appropriate. Record paired units and dependence. Keep fresh untouched streams for confirmation.

1. Smoke-test the 72 historical cells with 32 replicates each for cheap estimators. Include unmatched historical baselines only as context. Separately check the new configurations for the lighter lognormal, bounded skew match, a mirror of the severe lognormal and the polynomial contact design using its own c=.5. Avoid double-counting any overlapping laws. Verify that the archived lognormal generator actually matches a diagnostic before attaching its label.
2. Replay a small frozen subset of Stage 2 from the exact original random streams, including the batch layout and auxiliary generator, for cross-implementation parity. Use the saved CSVs to check aggregates only when reproducing their complete samples. A fresh sample should not match point estimates exactly.
3. After parity passes, run a fresh focused paired pilot on the four diagnostic laws at n=500 and 5000 with 2,000 replicates per cell, c=.90 and confidence .95. Fix e=.10 times the known population SD in raw units. These are proposed development sizes. At p=.95, 2,000 trials give about .0096 marginal 95% half-width. Use this to detect gross errors, never to certify small differences or select a winner. Include the shortest scan, unadjusted A and B, common A and B and fitted-correlation A. Add the oracle influence scale only as a mechanism check. At least once verify reflection and near-contact behavior. Treat e=0 and the prespecified allowance grid as descriptive frontier tests. Keep estimated-SD and local experiments separate.
4. Record attempted and returned totals, full-line and full-range returns, both population pass events, their intersection, side of failure, empirical balance, clipping, influence SD, omitted tails, width and timings. Show exact binomial intervals, paired differences with uncertainty, median and tail widths and explicit denominators. Count unexpected numerical failures as failures in unconditional summaries. A full line has infinite width. Do not pool designs whose estimators are forced to return the range with designs that can trim.

## 7. How to decide whether more theory is needed

The fixed positive allowance result is pointwise asymptotic for the mean. The simultaneous count provides finite-sample content alone. Further optimization of the common multiplier has little rationale given its restricted sharpness. The key lognormal comparison at n=500 was 89.45% joint for the common rule, 89.46% for ordinary enforcement, 94.17% for an independent scale using extra data and 97.76% with the population influence scale. Neither oracle is an operational competitor. At n=5,000 the common result was 93.13%. A simple skewness inflation improved the severe case but still missed 95% and raised mean width around 20% at n=500.

If parity holds and the failure recurs, separate estimator readiness from inference readiness. Keep that negative result. A follow-on study should target studentization under explicit tail conditions. For a proposed correction first analyze the frozen oriented score, then show what changes with estimated membership, count discretization and clipping. Require a proof of preserved first-order validity, a credible independent source for any moment or support constraint, reflected and rare-component stress tests, and paired efficiency at comparable reliability. A second-order theorem for a fixed mean cannot simply be applied to the fitted interval. Keep the known-support restricted scan in its own comparison. Do not undertake a broad tuning search as part of engineering validation.

## 8. Deliver and stop

Produce a versioned R entry point, examples, tests, exact fallback, performance evidence, design registry, per-method scope table, pilot summaries, legacy replay ledger, hashes and one clean-checkout reproduction command. Provide a compact PDF and source with a recommendation for each of (i) numerical correctness, (ii) matched historical comparability, (iii) suitability for production simulation and (iv) practical joint reliability. Give the branch, commit and verification results. List any unavailable inputs. If one comparison is blocked, finish the independent tasks.

A correct fast estimator can pass while the finite-sample reliability assessment fails. No unexplained categorical or exact discrepancies, broken restarts or missing benchmark provenance are acceptable for production readiness. No confirmatory accuracy threshold has been chosen by the author. Report uncertainty and effect sizes until a scientific tolerance for shortfall and width savings is agreed. Retain the original paper untouched. Stop after the development report and costed proposal for the next phase.
