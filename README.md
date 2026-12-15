# Mean-Tilted Intervals: Short Tolerance Intervals

This repository contains the tolerance-interval manuscript and companion R
implementation for mean-preserving intervals (MPI), mean-tilted intervals (MTI),
and calibrated MTI-ECM tolerance intervals.

The manuscript in `main.tex` is now focused on fixed-content interval geometry,
the MPI and MTI targets, the calibrated MTI procedure, and iid tolerance
validation against Young--Mathew and Wilks. It includes fixed-target Gibbs and
ECM derivations and the completed posterior assessment of 108,000 simulation
samples and 3004 application response/partition cases.
Broader endpoint-regression, basis-expansion, and dynamic development is in the
companion manuscript repository `AntonioAPDL/MTI-EXTENSIONS`.

Earlier versions used the Relaxed Quantile Regression (RQR) name and the
`rqr_*` API. The current manuscript uses MPI and MTI terminology. Legacy names
remain in the package and scripts where needed for reproducibility and
attribution to the original residual-product criterion of Pouplin et al.

## Repository Contents

- `main.tex`: main tolerance-interval article.
- `rqr-gibbs-supplement.tex`: population proofs, generalized-posterior propriety,
  complete Gibbs conditionals, ECM derivations, direct DP content-probability
  checks, feasibility thresholds, and validation tables.
- `refs.bib`: bibliography.
- `figures/` and `tables/`: figure and table generators plus tracked manuscript
  inputs.
- `application/`: R package, C++ code, simulation scripts, configurations, and
  tests.
- `docs/`: implementation notes, theory records, and validation records.
- `.codex_work/`: ignored local planning notes.

Large generated objects, fitted model outputs, logs, run directories, local
caches, and local literature PDFs are excluded from version control.

## Experimental Common Loss Scale

An opt-in intercept-only ECM extension estimates a common loss scale under
a proper prior uniform on a finite log-scale range. The current articles
and reported fixed-scale results are unchanged. The
[derivation](docs/theory/mti_common_scale.md) states the joint generalized
posterior and propriety argument; the
[reproduction instructions](docs/reproducibility/mti_ecm_common_scale.md)
describe R/C++ checks, prior-range sensitivity, relaxed-calibration comparisons
and the all-case screening. Gibbs sampling for this extension remains deferred.

An [informative Gamma-prior experiment](docs/reproducibility/mti_gamma_scale.md)
adds conjugate-form scale updates with proper bounded support and a proved
zero-tilt unrestricted control. Six predeclared prior/support specifications
are compared on the same development samples. `make launch-mti-gamma-scale`
runs the saved-loss audit, integrated rehearsal and all-case screening with
up to 40 workers. Independent calibration, validation and any new Gibbs
study remain conditional on the numerical and scientific assessment.

## Fixed-Prior Reassessment

A separate [ECM calibration study](docs/reproducibility/mti_ecm_adaptive_calibration.md)
reuses inspected results as development data, checks a bounded fitted-content
and tilt refinement, and compares simple observable-sample eligibility rules.
It keeps the root/DP priors and loss scale fixed and leaves fitted endpoints
unchanged after estimation. A supported development choice is frozen before
1000 fresh samples per case; otherwise the study stops. The experiment uses
up to 40 available workers and does not automatically change either article.

The manuscript's ECM/Gibbs comparison fixes independent Gaussian root priors at SD 2
in declared reference units, with SD 1 as a development sensitivity. Neither
prior parameters nor the learning rate are estimated from each fitting sample.
The completed study retains numerical diagnostics, uses fresh calibration and
validation samples, and recomputes Young--Mathew and Wilks on the same data.
Its reviewed results now supply the main and supplementary empirical sections. See the
[statistical specification and reproduction commands](docs/implementation_notes/mti_fixed_prior_validation_20261114.md),
including the application's explicit working prior in published reporting units.

The [numerical completion and assessment](docs/implementation_notes/mti_fixed_prior_closure_20261115.md)
preserves the original simulation, repairs only unresolved endpoint
representations using the same samples and priors, and prepares the complete
application comparison and focused longer-chain diagnostics. It records both
numerical sources and leaves article promotion to a review of the actual
case-specific results. `make launch-mti-fixed-prior-closure` starts this
continuation after its tests; it does not restart the simulation study.

The [fixed-prior numerical finalization](docs/implementation_notes/mti_fixed_prior_finalization_20261115.md)
extends only application mean-precision flags at unchanged posterior targets,
verifies every saved chain prefix, and stages source-attributed reporting
evidence. All 72,000 validation and 3004 application pairs pass final numerical
checks. Five application precision extensions preserve the original draws and
finish at 8000 retained draws per chain. The original fit files are unchanged.

`application/config/mti_fixed_prior_reporting_20261115.json` identifies the
original paired-study and current application inputs in
`figures/data/mti_fixed_prior_20261115/`. The expanded primary comparison is
specified separately in `application/config/mti_skewness_publication_20261122.json`;
see [Additional Skewed Distributions](#additional-skewed-distributions) below.
`make report-mti-fixed-prior` regenerates its figures, tables, and numerical
macros from these small tracked files without loading fitted objects.
`make verify-mti-fixed-prior-report` checks data, source, and figure checksums.
The primary comparison remains MTI-ECM, Young--Mathew, and Wilks; separate
supplementary tables add Gibbs posterior-mean intervals. In Student t(3) at
n=500, c=.99, the latter attain content in 931/1000 samples. Longer chains
preserve that warning. It is reported rather than removed by retuning the
prior or cutoff on validation samples.

## Separate Gibbs Boundary Study

A separate, bounded study examines empirical tilt boundaries and calibration
of the actual Gibbs-derived interval. It completed 864 development, 14,400
fresh calibration, and 7200 independent pilot datasets under unchanged priors.
Calibrated Gibbs attainment was 98--100% across the 72 pilot cases; mean
width exceeded ECM in every case. These pilot results are reported separately
from the original 1000-replication comparison. Use `make test-mti-gibbs-boundary`,
`make launch-mti-gibbs-boundary`, and `make health-mti-gibbs-boundary`.
See the [statistical specification and reproduction commands](docs/reproducibility/mti_gibbs_boundary_calibration.md).
The [closeout assessment](docs/reproducibility/mti_gibbs_boundary_closeout.md)
replayed 112 Gaussian datasets exactly and confirmed ECM attainment in
1948/2000 new samples at n=500,c=.95. The original 88/100 pilot result is
retained. `make audit-mti-gibbs-boundary` checks the saved fits and sample
hashes; `make verify-mti-gibbs-closeout` verifies the compact evidence and
repaired diagnostic figures. The finite-panel radius calibration is not
transferred to the pharmaceutical application.
The [diagnostic PDF](figures/generated/mti_gibbs_boundary_20261116/gibbs_boundary_pilot_review.pdf)
shows the complete case-specific attainment and raw width comparisons.

A separate [interval-selection and radius-calibration experiment](docs/reproducibility/mti_gibbs_decision_calibration.md)
retains these independent priors while comparing the actual Gibbs decisions.
It completed 7200 developmental, 72,000 independent calibration, and 72,000
independent validation datasets. Calibrated Gibbs attainment is 96.4--100%,
with smaller mean widths than ECM in 9/72 cases, Young--Mathew in 38/72,
and Wilks in 51/72. The supplement reports this common-cohort comparison
separately from the primary ECM results. See the
[completed assessment and reproduction instructions](docs/reproducibility/mti_gibbs_decision_reporting.md).
`make report-mti-gibbs-decisions` regenerates its tables, eighteen figures,
and numerical macros from compact tracked evidence; no sampling is needed.
`make verify-mti-gibbs-decision-report` checks those records and outputs.

The [unscaled Gibbs comparison](docs/reproducibility/mti_gibbs_joint.md)
compares independently fixed root priors, DP assumptions, and design-specific
probability thresholds without a final radius multiplier. It assesses the
actual posterior-mean intervals after ECM target selection. The bounded
developmental comparison precedes any independent 1000-replication assessment.
`make launch-mti-gibbs-joint` schedules it after successful completion and
verification of the preceding experiment; `make health-mti-gibbs-joint`
reports its waiting or execution status. Neither study changes the article
or pharmaceutical application automatically.
Advancement uses the already frozen calibrated Gibbs reference, retaining
unscaled reference intervals as diagnostics. A nonadvancing design has no
new method; only advancing designs proceed to 1000 fresh samples per law.

## Statistical Framing

MPI and MTI are loss-defined interval targets. Endpoint summaries from a
generalized posterior describe uncertainty for the specified interval-root
functional. They are not posterior predictive response draws.

Under proper Gaussian root priors, normal-exponential augmentation gives
conditionally conjugate Gaussian root and GIG scale updates for MPI and
fixed-tilt MTI. Gibbs sampling targets that fixed-target generalized posterior;
ECM uses the same augmentation for mode estimation. Fitted content and tilt are
selected separately. The completed fixed-target study examines marginal
Gibbs posterior uncertainty alongside checked ECM estimates. Earlier
comparisons to the original augmented sampler remain historical evidence
under their original priors. Current findings are
reported separately from the calibrated tolerance comparison.

MTI-ECM is the proposed tolerance procedure reported in the article. It searches
finite-iteration endpoint estimates under a generalized-Bayes criterion over fitted content and tilt,
then selects the shortest fitted interval meeting a direct Dirichlet-process
posterior content check. Its calibration rule is fixed before independent
repeated-sampling validation. The primary simulation and pharmaceutical
results report MTI-ECM, Young--Mathew, and Wilks; complete supplementary
tables add the Gibbs posterior-mean intervals on the same data.
The simulation comparison uses new fixed-prior fits, and its inexpensive
comparators are recomputed on exactly the same samples. Stopping flags are
distinct from interval return and population content attainment. The earlier
diffuse-prior results remain available through
[the reproducibility description](docs/reproducibility/mti_ecm_recovery_20261111.md).
Both studies are complete, with zero remaining chains or required extensions.
Reproducing a launch requires its exact committed source; no further sampling
is required to reproduce the manuscript displays.

The scan reference (TCSP in the code) is retained for constructing the
initial fitted-content grid. It is
not a reported comparator. Scan algorithms, original simulation configurations,
and historical analysis outputs remain available for reproducibility. The
selected MTI interval has finite-panel empirical tolerance validation; a
distribution-free theorem for this selection rule remains open.

## Earlier Augmented Gibbs Comparison

`application/config/mti_gibbs_ecm_comparison_20261111.json` specifies four
dispersed chains with 2000 burn-in cycles and 4000 retained draws per chain for
the diagnostic and full stages. Diagnostics combine base cases with
deterministic maximum-q and maximum-absolute-tilt stress samples in each
simulation case. The measured diagnostic design contains 174 datasets:
82 base cases plus 92 additional deterministic stress cases, giving
696 independent chains, all now completed. Their assessment is summarized below.
Short timing benchmarks use eligible worker counts from 32, 40, and 50 before
selecting the diagnostic worker count; they are not convergence evidence.

Script 106 creates or reuses the detached exact-commit launch worktree under
`.codex_work/`, links its cache to the RQR-owned ignored cache, and calls the
existing `04_prepare_primary_runtime.R` builder. That builder archives, builds,
and installs the package under `application/cache/mti_gibbs_attested/<commit>/`
with a full v5 runtime attestation. The compatibility path
`application/cache/mti_gibbs_runtime_<commit>/library` is a symlink to that
library; `attestation_path.txt` beside it points to the attestation. The sampler
receives the attested source root, commit, and attestation, and accepted fits
must have `reproducibility_eligible = TRUE` as well as numerical eligibility.

The standalone 107 wrapper reuses the frozen worktree and shared cache, sets
thread limits before R starts, and runs a detached campaign controller.
From the clean committed checkout, set `commit` to the explicitly approved
40-character article-source SHA:

```bash
commit=CONFIRMED_40_CHARACTER_ARTICLE_COMMIT
make prepare-mti-gibbs-runtime
bash application/scripts/107_launch_mti_gibbs.sh --dry-run \
  --confirm-article-commit="$commit" --workers=50 --allow-full=true
# Launch only when ready; omitting --allow-full=true stops after diagnostics.
bash application/scripts/107_launch_mti_gibbs.sh \
  --confirm-article-commit="$commit" --workers=50 --allow-full=true
```

Full sampling requires a complete, passing diagnostic assessment with matching
source, settings, design, inputs, and runtime identity. Compact full-stage files
retain all ordered-endpoint draws and objective summaries; diagnostic files
also retain warmup roots, loss and objective traces, and the sampler's last
state. Validated completed chains are reused on resumption. External source
checkouts are not compiled, installed, or loaded, and no article inputs are
replaced automatically. See the
[launch, assessment, and resumption instructions](docs/reproducibility/mti_ecm_recovery_20261111.md#gibbs-study-authorized-staged-launch).

### Practical Fixed-Target Assessment

The original campaign at `44afea3` completed all 696 diagnostic chains with
zero execution failures or repairs. Twenty of 174 datasets met every original
diagnostic criterion, so the full stage did not start. The saved targets
include limiting and outside-range empirical tilts; proper Gaussian priors
keep their posteriors proper but can strongly influence outward endpoints.

The separate `mti_gibbs_practical_20261112.json` study preserves that evidence.
It reassesses saved draws, verifies exact Gaussian/GIG continuation, and
performs one bounded extension for borderline cases. An initially experimental
intercept-only marginal slice-within-Gibbs sampler checks the same root
posterior with latent scales integrated out. It is distinct from the original
conditionally Gaussian/GIG implementation and does not redefine MTI-ECM.
The balanced comparison has five replications per simulation cell and ten
application partitions: 370 datasets. Eighty-six additional diagnostic stress
datasets make 456 distinct datasets and 1,824 chains, without duplicating
overlapping cases. The smaller Gibbs study examines computation and
conditional posterior uncertainty; the 1,000-replication ECM validation is
unchanged. No Gibbs tolerance-confidence claim or article replacement follows
automatically. See the [practical assessment description](docs/reproducibility/mti_gibbs_practical_20261112.md).

The completed review verifies all 1,824 marginal chains, 696 original chains,
and 72 continuation segments. All 456 marginal-sampler datasets meet the
preferred mixing criteria (maximum rank-normalized R-hat 1.0032, minimum bulk
ESS 1,781). The extra response-unit precision requirement is met for every
primary summary in 125 datasets; the others retain their Monte Carlo errors.
Matched original chains with adequate diagnostics agree within Monte Carlo
uncertainty. Posterior widths can nevertheless be much larger than ECM
widths near empirical limiting tilts. Independent objective minimization also
identifies appreciable gaps in 96 finite ECM fits, 94 of them outside the
empirical tilt limits. The article now explains the marginal sampler, these
limits, and the distinction between optimization and posterior dispersion.

See the [completed numerical review](docs/reproducibility/mti_gibbs_review_20261112.md).
`make review-mti-gibbs` reconstructs the assessment from frozen local chains;
`make verify-mti-gibbs-review` verifies the tracked compact evidence without
those chains. No full Gibbs tolerance campaign or new calibration is started
by this analysis.

## Build and Checks

### Full Fixed-Target Gibbs Comparison

The completed full comparison used a separate marginal slice-within-Gibbs
controller. It preserved archived q/delta and priors, verified the completed
diagnostic study, replayed 12 integration examples, and then evaluated all
75,004 datasets (300,016 chains). Compact records
retain all endpoint draws and exact continuation states. One bounded
continuation is available for datasets failing the practical numerical screen.
Posterior-mean intervals are evaluated as a separately specified summary;
they do not inherit the ECM procedure's tolerance calibration.

Use `make test-mti-gibbs-full` and `make preflight-mti-gibbs-full` before the
explicitly authorized detached launch. The [full comparison instructions](docs/reproducibility/mti_gibbs_full_comparison_20261111.md)
describe launch, health checks, graceful stop, exact-commit resumption, storage,
and generated reports. These calculations do not automatically replace article
results. The original Gaussian/GIG campaign remains reproducible and unchanged.

`make review-mti-gibbs-full-report GIBBS_OUTPUT_DIR=/absolute/campaign/directory`
checks completed report identities, diagnostic summaries, paired comparisons,
and per-design attainment and width summaries. During sampling it returns
`pending` without reading unfinished result files. This read-only review does
not reassess chains, restart sampling, or change article results. Its focused
tests are available through `make test-mti-gibbs-full-report-review`.

The completed run includes all 72,000 simulation samples and 3,004 application
partitions. Every four-chain dataset meets the preferred recorded diagnostics;
no continuation was needed. The posterior-mean interval is wider on average
than ECM in every simulation setting, with higher observed content attainment.
The article reports this fixed-target posterior assessment separately from
its calibrated ECM tolerance comparison.

`make verify-mti-gibbs-full-publication` checks the compact numerical evidence
and the published tables and figures without access to raw chains.
`make render-mti-gibbs-full-publication` regenerates those displays from the
compact evidence. `make report-mti-gibbs-full-publication` reconstructs that
evidence from the completed local study and requires committed reporting
source. The [publication reproduction instructions](docs/reproducibility/mti_gibbs_full_publication_20261113.md)
define the summaries, historical checks, and separate computation and
calibration interpretations. No command starts a new simulation.

The [completed-study reference](docs/reproducibility/mti_completed_study_reference_20261113.md)
maps the actual posterior derivations, algorithms, study results, and their
interpretation for dissertation integration. `make arxiv-source` prepares
the main article's source ZIP from a committed snapshot; `make article-handoff`
includes main and supplement. Both discover nested inputs from LaTeX recorder
files, compile fresh bibliographies, and keep review PDFs beside the ZIP.
Outputs are ignored under `application/cache/`; neither command starts a sampler.
Use `make test-manuscript-source-package` to check the packaging safeguards.

```bash
make test-theory-figures
make test-theory-tables
make test-manuscript-language
make pdf
make supplement
```

Package checks are available through the `application/` targets in the
`Makefile`. Heavy simulations should record the Git commit and write their
outputs under ignored simulation-output directories.

## Pharmaceutical Application

### Reported Analysis

The article uses 187 manufacturing batches of Product 23 from the public
pharmaceutical dataset. Each observation is a batch summary. The main example
is the reported film-coated-tablet tensile metric derived from hardness and
dimensions; the supplement also examines tablet-core weight variability.

The primary comparison is MTI-ECM, Young--Mathew and Wilks. ECM estimates
interval endpoints for candidate fitted contents and tilts, and a separate DP
posterior assesses candidate content. Gibbs posterior-mean intervals are
reported separately at the selected targets. The current analysis uses the
[fixed-prior specification](docs/implementation_notes/mti_fixed_prior_validation_20261114.md)
without fitting-sample prior estimation or held-out tuning.

The current reporting configuration is
`application/config/mti_fixed_prior_reporting_20261115.json`. Its inputs and
outputs are:

- `figures/data/mti_fixed_prior_20261115/`: reported numerical evidence.
- `tables/mti_fixed_prior_20261115/`: main and supplementary application tables.
- `figures/generated/mti_fixed_prior_20261115/`: reported application figures.

Each response uses the same 1502 partitions: 1000 random, two recorded-order,
250 production-month and 250 API-batch partitions. Each partition has 100
training and 87 held-out batches. The two responses therefore give 3004
response/partition cases. These are repeated uses of one historical dataset.
Held-out empirical content describes those batches; it does not estimate
repeated-sampling tolerance confidence. Grouped partitions retain their named
groups, while other production links can remain shared.

The article discloses unresolved measurement definitions and physical units,
including hardness averages above recorded maxima. The
[source assessment](docs/implementation_notes/pharma_source_structure_20261026.md)
documents those questions and the production campaigns. Source values and
the reported calculations are retained unchanged. Source and campaign checks
use `application/config/pharma_source_structure_ecm_20261111.json`; current
fixed-prior campaign comparisons use the reported fixed-prior application
values.

Verify the current application evidence without fitting models:

```bash
make verify-mti-fixed-prior-report
make verify-pharma-source
make test-mti-fixed-prior-reporting
make test-pharma-source
```

`make report-mti-fixed-prior` regenerates the fixed-prior figures, tables and
prose numbers from its tracked reporting inputs. The expanded simulation
reports have separate configurations described above.

### Alternative Data Sources

The [application-data assessment](docs/implementation_notes/mti_application_candidates_20261215.md)
examines a limited set of possible replacements. None currently justifies
replacing this qualified illustration. A further source inquiry is optional;
the article does not need to wait for another dataset. Any new data would
first require a scientific population, measurement, sampling and prior-scale
assessment. No new tuning, fitting or manuscript replacement is automatic.

```bash
make test-application-candidates
make verify-application-candidates
```

The verification command uses previously cached public source files. Explicit
download and reproduction instructions are in the linked assessment.

### Historical Reproduction

The earlier application specification is preserved in
`application/config/pharma_tolerance_application_mti_only_20261020.json`, with
reporting inputs under `figures/data/pharma_mti_application_20261020/`.
The following commands reproduce that historical report and its checks:

```bash
make pharma-mti-application-report
make test-pharma-mti-application
```

To reproduce the earlier fitting specification, use fresh output directories
and run these stages in order. These commands do not refit the current
fixed-prior application:

```bash
make pharma-mti-application-runtime
make pharma-mti-application-data
make pharma-mti-application-preflight
make pharma-mti-application-confirmatory PHARMA_MTI_WORKERS=32 PHARMA_MTI_RUN_DIR=application/outputs/pharma_mti_application_20261020/confirmatory_new
make pharma-mti-application-health PHARMA_MTI_RUN_DIR=application/outputs/pharma_mti_application_20261020/confirmatory_new
```

The runtime target installs this repository's package in its ignored local
library. It does not install or load the external exdqlm checkout. Raw source
data are downloaded only when absent and must pass byte-count, MD5, and SHA256
checks. Method seeds do not depend on worker scheduling; each worker uses one
BLAS/OpenMP thread. Never replace the tracked canonical directory silently.
The explicit `pharma-mti-application-publish` target requires a verified,
complete run and an absent destination.

The separate convex-profile application remains preserved under
`figures/data/pharma_mti_profile_application_20261025/`; its results are not
relabeled as ECM.
Historical `pharma-application-*` targets retain the previous analysis.

## ECM Numerical Diagnostics

The separate diagnostic study compares the frozen pharmaceutical fits with
longer fixed-target ECM runs and an independent piecewise-quadratic objective
reference. It does not replace article results or retune calibration.
Portable evidence covers all 3004 saved MTI intervals and 28 prespecified
replay cases, including their complete candidate menus and iteration traces.

```bash
make pharma-ecm-audit-report
make test-pharma-ecm-audit
```

These commands reuse tracked evidence without fitting models. The generated
29-page PDF is under
`application/outputs/pharma_ecm_numerical_audit_20261020/review/`.
For new diagnostics, prepare the local library with
`make pharma-mti-application-runtime`, then use
`make pharma-ecm-audit-preflight`, `make pharma-ecm-audit-smoke`, and
`make pharma-ecm-audit-run`. Each run requires a fresh output directory.

## Profiled Intercept Revision

The opt-in `rqr_mti_intercept_fit()` minimizes the fixed-content, fixed-tilt
intercept criterion using a convex midpoint profile, with R and C++
implementations and an objective lower-bound check. It is restricted to a
fixed learning rate and equal positive Gaussian root precisions with a common
fixed prior mean. `rqr_mti_fractional_window()` constructs a mass-consistent
empirical tilt; `rqr_mti_dp_profile()` searches the specified fitted-content
and tilt menu and applies a separate direct DP posterior content check.

These functions preserve the historical ECM API and its defaults. The separate
profile study and its results remain available as a numerical reference;
the current article reports the archived ECM results. A DP posterior probability alone does not
establish a frequentist tolerance guarantee. The separate revision study
first checks numerical accuracy and then develops and assesses a new
calibration on independent data. Fresh validation starts only after the
prespecified checks pass. No manuscript replacement is automatic.

```bash
make test-mti-profile
make mti-profile-runtime
make mti-profile-preflight
make launch-mti-profile-revision MTI_PROFILE_WORKERS=24
make health-mti-profile-revision
```

Runtime preparation and launching require a clean committed checkout. Output,
checkpoints, logs, and trace PDFs are local-only. See
[the numerical specification](docs/implementation_notes/mti_intercept_profile_20261021.md)
for the method, study stages, interpretation, and resumption commands.

## Independent Revision Assessment

The separate review reports fitting progress and statistical decisions without
changing the active study. It verifies checkpoint identities, numerical
diagnostics, independently reconstructed threshold decisions, and eventual
paired validation results. Inconclusive calibration also produces a complete
report; it cannot silently authorize validation or article replacement.

```bash
make test-mti-profile-review
make health-mti-profile-review MTI_PROFILE_RUN_DIR=/absolute/path/to/frozen/run
make review-mti-profile-revision MTI_PROFILE_RUN_DIR=/absolute/path/to/frozen/run
```

Use `make queue-mti-profile-review` with the same explicit run argument to
produce one report after a still-running study exits. This job waits on the
study lock without polling or fitting. Reports, CSVs, and the diagnostic PDF
remain under ignored `application/outputs/`. See
[the assessment specification](docs/implementation_notes/mti_profile_independent_assessment_20261021.md)
for statistical definitions, uncertainty, integrity checks, and precision
planning. Manuscript inputs are unchanged until a separate scientific decision.
See [the numerical diagnostic record](docs/implementation_notes/pharma_ecm_numerical_diagnostics_20261020.md)
for assumptions, numerical checks, findings, and limits.

## Fixed-Policy Independent Evaluation

The original revision calibration passed six of nine design cells. A separate
empirical comparison preserves those six settings and freezes three explicitly
exploratory settings from the completed calibration. It uses 72000 fresh
datasets shared by revised MTI, historical MTI-ECM, Young--Mathew, and Wilks.
The original stopping decision and all manuscript/application inputs remain
unchanged. No statistical or numerical result is automatically promoted.

Set `MTI_FIXED_CALIBRATION_RUN` and `MTI_FIXED_CALIBRATION_REVIEW` to the explicit
upstream directories, then use `make preflight-mti-fixed-policy`,
`make launch-mti-fixed-policy MTI_FIXED_WORKERS=16`, and
`make health-mti-fixed-policy`. Completed checkpoints can be resumed with the
same policy and source identity. Summaries and a diagnostic PDF are produced
once when fitting ends, without continuous monitoring. See
[the evaluation specification](docs/implementation_notes/mti_fixed_policy_evaluation_20261021.md)
for selection, seeds, uncertainty, tests, reproduction, and adoption criteria.

## Content-Grid Refinement

The optional `rqr_mti_refine_content_grid()` function retains the original fitted
contents and adds targets according to the observation count, learning rate,
and root prior precision. Existing fitting defaults and manuscript results are
unchanged. A separate study compares this finite-grid refinement with the
frozen profiled MTI method, Young--Mathew, and Wilks on paired samples.

Use `make prepare-mti-q-grid` and `make test-mti-q-grid` from a clean committed
checkout. With `MTI_Q_BASELINE_RUN` set to the original comparison directory,
`make preflight-mti-q-grid` checks the isolated specification and
`make precision-mti-q-grid` writes hypothetical calibration power curves.
`make queue-mti-q-grid-screen` waits for the original study to finish before
running 72 numerical test samples with four single-threaded workers. This
screen provides no tolerance-performance evidence. New calibration and
validation require separate commands and complete upstream evidence; neither
large runs nor manuscript replacement is automatic. See
[the refinement specification](docs/implementation_notes/mti_q_grid_refinement_20261022.md)
for the derivation, data roles, commands, and statistical limitations.

## Final Calibration and Independent Comparison

The final, fixed-budget study uses 24,000 calibration assessments and 32
independent threshold-development samples per distribution/design case.
The completed 72-sample numerical screen is reused after checking its source,
configuration, numerical package, and recorded results. All nine design
settings must pass the simultaneous binomial calibration requirement before
the frozen rule is evaluated on 1,000 fresh samples per case. An unresolved
setting stops the study; there is no automatic budget increase or resampling.

Set `MTI_Q_BASELINE_RUN` and `MTI_Q_SCREEN_RUN` to the preserved comparison and
screen directories. From a clean committed checkout, run:

```bash
make prepare-mti-q-grid
make test-mti-final-study
make preflight-mti-final-study
make precision-mti-final-study
make launch-mti-final-study MTI_Q_FINAL_WORKERS=40
make health-mti-final-study
```

The focused threshold follow-up is specified in
`application/config/mti_threshold_followup_20261024.json` and documented in
`docs/implementation_notes/mti_threshold_followup_20261024.md`. It preserves
the completed study, tightens the simultaneous bounds for seven retained
policies, and freshly assesses only the two unresolved settings with a finer
development-only probability menu. Set `MTI_Q_PARENT_RUN` in addition to the
preserved baseline and screen paths, then use
`make preflight-mti-threshold-followup`, `make precision-mti-threshold-followup`,
and `make launch-mti-threshold-followup`. The launcher uses at most 40
single-threaded workers and starts the full independent comparison only if
both settings pass. `make health-mti-threshold-followup` reports progress.
Neither run replaces the application or manuscript automatically.

The launch checks available resources, uses one thread per worker, and retains
every completed batch. Calibration assessment reads one batch at a time.
Independent comparison tables and figures are written only to the new run's
`review/` directory. Existing article results, application results, and both
manuscripts remain unchanged until a separate scientific review. See
[the final study specification](docs/implementation_notes/mti_final_study_20261022.md)
for the fixed design, decision rules, reproducibility records, and limitations.

## Additional Skewed Distributions

The fixed-prior ECM distributional extension compares MTI-ECM, Young--Mathew
and sample-range Wilks on additional skewed laws, retaining the existing
eight-distribution article evidence. It uses 1,000 replications for each of
the nine existing sample-size/content designs, with tolerance confidence .95.
It changes neither the MTI prior nor its calibration and includes no new Gibbs
fits. See [the reproducibility instructions](docs/implementation_notes/mti_skewness_extension_20261121.md)
for numerical inclusion checks, exact method definitions, commands and outputs.

The completed extension adds four settings and 36,000 independent samples.
The primary article now compares MTI-ECM, Young--Mathew, and Wilks across 12
settings and nine designs (108,000 datasets, 324,000 method evaluations).
The original eight-setting, 72,000-sample Gibbs estimates and the application
are preserved. A separate completed extension adds Gibbs fits on the 36,000
new samples, as described below. Width summaries retain each distribution
and design separately.

The compact committed evidence reproduces the expanded tables and figures
without fitted objects or the original simulation environment:

```bash
make report-mti-skewness-publication
make verify-mti-skewness-publication
make test-mti-skewness-publication
```

`make collect-mti-skewness-publication` additionally requires the preserved
local study and its frozen package library; it checks all original binary
fits and writes a separate 17-digit endpoint export. It launches no fitting.
See [the completed-study reference](docs/reproducibility/mti_skewness_study_reference_20261122.md)
for data roles, numerical checks, interpretation, and source identifiers.

## Gibbs Assessment for the Added Distributions

The fixed-target Gibbs extension reuses the 36,000 saved added-law samples
and their ECM-selected content and tilt. It changes no priors or calibration,
repeats no ECM search, and preserves the original 72,000 Gibbs comparisons.
It uses the existing four-chain marginal slice-within-Gibbs sampler, exact
chain continuation, per-stage checksums and a 40-worker ceiling. The completed
study has 36,000 numerically adequate fits and no sampling errors or warnings.
Its frozen reports remain unchanged. The supplementary comparison includes
all 12 distributions and 108 cases; the primary three-method results and the
separately calibrated 72-case Gibbs study retain their original roles.

The compact publication evidence supports reproduction without fitted objects:

```bash
make report-mti-gibbs-skewness-publication
make verify-mti-gibbs-skewness-publication
make test-mti-gibbs-skewness-publication
```

Collection alone uses the completed local study. It preserves all frozen
records and writes a separate case-complete replication export under ignored
outputs. See [the publication reference](docs/reproducibility/mti_gibbs_skewness_publication_20261122.md)
for data roles, endpoint comparisons, uncertainty summaries and limitations.

For a new numerical reproduction, use `make prepare-mti-gibbs-skewness-runtime`, `make test-mti-gibbs-skewness`,
and `make check-mti-gibbs-skewness` before committing and running
`make launch-mti-gibbs-skewness`. Check progress on demand with
`make health-mti-gibbs-skewness`; a stopped run can be continued with
`make resume-mti-gibbs-skewness`. See
[the statistical and reproduction guide](docs/reproducibility/mti_gibbs_skewness_extension_20261122.md)
for the fixed target, diagnostic criteria, data roles, numerical checks and
review requirements.
