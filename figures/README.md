# MPI/MTI Figure Assets

This directory contains figure generators, compact numerical summaries,
publication images, and algebraic schematics. Heavy fitted models and raw
chains remain in the ignored application workspaces. Deterministic population
illustrations and empirical validation displays have separate inputs and
interpretations, documented below.

Run the numerical oracle and reproducibility checks with:

```bash
make test-theory-figures
```

Generate the article-ready PDF figures, PNG previews, panel-level CSV files,
and the hash record with:

```bash
make theory-figures
```

The default output root is:

```text
figures/generated/
```

The nested ignore rules keep only publication assets and compact receipts.
Use `THEORY_FIGURE_DIR=application/cache/rqr_theory_figures` for a local-only
theory-figure copy. `make pdf` and `make supplement` regenerate the figures
before compiling the documents.

The TeX sources use the publication PNGs tracked under:

```text
figures/generated/
```

These 300-dpi assets make a clean Git or Overleaf checkout self-contained.
They are generated from the same audited source with:

```bash
Rscript figures/generate_rqr_theory_figures.R \
  --output-dir=figures/generated
```

For an immutable source archive or a release checkout, explicit source identity
can be supplied without pretending that Git established cleanliness:

```bash
Rscript figures/generate_rqr_theory_figures.R \
  --output-dir=figures/generated \
  --source-commit=<full-git-object-id> \
  --source-archive-sha256=<full-sha256>
```

If Git is available, a declared commit must match `HEAD`. If either Git query
fails, repository cleanliness is recorded as unknown (`NA`), never as clean.
An explicit commit or archive digest is recorded separately from detected Git
state.

The nested `.gitignore` retains the deterministic publication PNGs, the
compact supplemental diagnostic assets, and lightweight provenance receipts.
Redundant PDF, panel CSV, and full hash-record outputs remain ignored. The theory
receipt records each deterministic publication PNG's byte count and SHA-256,
the generator hash, and the detected and declared source identities. The full
local audit bundle remains under `application/cache/`, and the repository also
retains the generator, tests, and vector-native TikZ schematics.

Figure 1 uses a reflected lognormal law: `Y=-X`, with
`log(X) ~ Normal(0,0.9^2)`, at content `c=0.80`. Its caption identifies
the law and standardization. The standardized equal-tailed, MPI, and shortest
widths are approximately 1.704, 2.932, and 1.235, respectively. The generator
uses the analytic truncated first moment, checked independently by integration,
and tests shortest-window optimality against a dense grid and both boundaries.
This illustration compares population targets, not fitted-method performance.

The generator uses analytic truncated first moments for its declared
distributions and independent response-space integration in the tests. The
unchanged asymmetric-Laplace example in the recovery and Cornish--Fisher
figures uses the quantile-regression
parameterization
`(mu_AL, s_AL, tau_AL) = (0, 1, 0.65)`, denoted internally by
`AL_0.65(0, 1)`. Under this convention it is left-skewed and `mu_AL` is its
0.65 quantile. The distributional index `tau_AL=0.65` and interval content
`c=0.80` are separate inputs. Figure labels intentionally
describe only the illustrative shape and content; the publication receipt
records both numerical inputs separately. Interval targets are solved on the
raw response scale and only then mapped to mean/standard-deviation standardized
coordinates. This population benchmark is distinct from the
pseudo-asymmetric-Laplace augmentation applied to the MTI product residual.

The hash record stores the source revision, generator hash, configuration,
numerical tolerances, dependencies, panel-data hashes, and output hashes. CSV
and PNG bytes are checked across two independent runs. Base-R PDF devices embed
generation timestamps, so PDF byte identity is not claimed.

Every target interval segment is solid. Target identity remains redundant
through direct labels, stable ordering, color, and filled endpoint glyphs:
equal-tailed uses squares, MPI uses circles, and shortest contiguous
uses triangles. The symmetric Normal benchmark marks exact three-way
coincidence without horizontal jitter. Distribution-panel axes are computed
from deterministic quantiles, all target endpoints, the population mean,
density knots, and label extents; generation fails rather than silently
clipping required geometry.

Figure 2 uses an explicit annotation rule: `MPI 0.00` is centered below
the blue zero-tilt marker in the window-to-tilt panel, and the orange `SH`
label is centered above its marker in the width panel. The remaining labels
retain fixed target-specific positions and colors, and the oracle test checks
these mappings before rendering.

The supplementary Cornish--Fisher diagnostic uses asset
`fig03_mean_tilt_cf_anchors.png`. It keeps the exact
population path and exact MPI, ET, and SH markers visually distinct from the
open CF-ET and CF-SH approximation markers. Its population inputs use true
skewness; no sample estimate, MCMC draw, or response-prediction object enters
the figure. The accompanying generated table compares exact and first-order
standardized tilts across symmetric, near-Normal, strongly skewed, reflected,
bounded-support, and support-boundary population laws.

The current twelve-distribution attainment figure uses horizontal groups of
three methods, one group per sample-size/content design, with the 0.95
reference and the agreed 0.85--1.00 scale. Segments span minimum and maximum
attainment across the twelve laws; each rate uses 1000 replications. The
publication renderer selects `--interval-layout=horizontal` explicitly. The
generator's default vertical layout remains available for historical outputs.
Tests reject a horizontal display that would silently clip an attainment range.

The current base-R vector PDFs use unembedded device fonts, so TeX deliberately
continues to use the audited 300-dpi PNGs. A future vector transition must use
an embedded-font device and pass the same font and provenance checks before the
TeX inputs change.

Every generated panel is explicitly classified as a deterministic population
illustration. It cannot support claims about finite-sample
recovery, calibration, comparative performance, MCMC accuracy, or
posterior-predictive responses.
