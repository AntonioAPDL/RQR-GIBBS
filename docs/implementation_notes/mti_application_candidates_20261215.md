# Application Data Assessment

Assessment date: 2026-12-15.
Manuscript reference: `2918ece43829d1b4788b7b7fe889150d27643e38`.

## Decision

Retain the existing pharmaceutical example as a qualified description of
historical batch variation. The sources assessed here do not yet establish a
better application for the adopted method. No observations, priors, fits,
calibration settings, manuscript tables, or manuscript figures are replaced.
No new model fitting is needed to reach this decision.

The current example's unresolved measurement definitions and production
structure are described in [the pharmaceutical source assessment](pharma_source_structure_20261026.md).
That assessment has already been incorporated into the article. Earlier
application-search plans describe a historical profile-only implementation;
their model summaries and numerical comparisons must not be substituted for
the current fixed-prior ECM and Gibbs evidence.

This review covers a limited, explicitly identified set of sources. It does
not establish that no suitable public dataset exists. A scientifically
adequate application is the objective; a dataset on which MTI has a large
observed width advantage is not a selection criterion.

## Statistical Requirements

The intended population statement concerns a data-dependent interval I_n:

    P_F^n{F(I_n) >= c} >= p.

Here c is population content and p is repeated-sampling tolerance confidence.
A DP posterior content probability is conditional on the specified model and
observations. Held-out empirical content is a finite-data quantity.
Overlapping partitions of one application dataset do not provide independent
replications for estimating the displayed repeated-sampling probability.

A replacement needs a defined population, meaningful response and physical
units, individual observations or clearly identified batch summaries, suitable
sampling information, usage terms, and a scientific reason for a two-sided
content region. Unequal omitted tail probabilities must be appropriate for
the stated use. Two specification limits alone do not establish that
unrestricted tail allocation is appropriate for an acceptance decision.

For a fixed specification region S, if I_n is contained in S and F(I_n) >= c,
then F(S) >= c. Using interval containment for inference requires the
appropriate tolerance properties under the sampling assumptions. The
application itself cannot establish a distribution-free guarantee for MTI.
Width, content, and lower/upper omission must be considered together.

For an interval constrained to lie within the full sample range, the largest
possible content-attainment probability under iid continuous sampling is

    1 - n*c^(n-1) + (n-1)*c^n.

At p=.95, the minimum sample sizes for c=.90, .95, and .99 are 46, 93,
and 473. These are reference-class limits, not impossibility results for
parametric intervals or other extrapolating procedures. Sample size means
observational units with appropriate sampling assumptions; repeated
measurements of the same tablet cannot be counted as additional tablets.

## Sources and Findings

| Candidate | Verified availability and structure | Assessment |
| --- | --- | --- |
| Existing pharmaceutical batches | 187 Product-23 batches; response definitions remain unresolved; 28 campaigns | Retain the qualified illustration and its limitations |
| Needle-shield pull-off force | Published 2--35 N limits and 40 devices per condition; published summaries do not supply individual observations or sampling identifiers | Scientific motivation; no replacement data obtained |
| industRial syringe diameters | 25 hourly rows, six measurements per hour, 150 measurement slots; source example uses 5.3--5.6 limits | Clarify physical units, original-data provenance, sampling and interpretation before fitting |
| industRial tablet thickness | 675 measurements of 15 tablets; three size classes, five tablets per class; each tablet appears 45 times | Unsuitable for the intended comparison at the adopted sample sizes |
| industRial tablet weight | 137 unique part IDs and 45 distinct weights; dictionary has inconsistent unit labels and lacks production grouping | Does not resolve the current application's source-definition limitations |
| NIST gear diameters | 100 measurements in ten batches of ten; 26 distinct recorded diameters | Pooling does not establish iid observations; within-batch n is too small for the intended comparison |
| MSD content uniformity | Organizer requires member access and restricts data sharing; paper describes both per-tablet content and averaging over ten results | No raw file inspected; access and observational unit require resolution |
| Zenodo minitablet formulations | Six-sheet original workbook; mass-uniformity columns for batches B1, B2 and B4 each contain ten values | Open access does not supply the required within-formulation sample size |

### Syringe Diameter

The original book chapter describes hourly production sampling, introduces
two-sided limits, and supplies identifiable measurement slots. Its CSV has no
missing measurements, 148 distinct values, and descriptive sample skewness
approximately -0.23. This is not a strongly asymmetric observed example.
The coefficient is the third centered empirical moment divided by the
second centered moment to power 3/2, without a small-sample correction.
Skewness is descriptive and is not a reason to change the response or remove
observations. The book's use of a Normal approximation does not establish
independence or validate that approximation for our purposes.

This is the most concrete inspected source for one focused clarification
inquiry, rather than a selected replacement. Confirm the physical unit and
the original versus illustrative nature of the supplied measurements, how the
six syringes were sampled, shared lot/cavity information, and whether total
nonconformance or separate-tail risks define the scientific question.

### Repeated Measurements and Formulations

The thickness example is a measurement-system study. Its 225 rows per size
describe five tablets, not 225 independent tablet draws. Pooling sizes would
change the population and introduce deliberate size heterogeneity.

The minitablet workbook's `Tablet_uniformity+RTS` sheet records ten masses
per formulation batch in B5:B14, C5:C14, and D5:D14. Row 15 is an average and
is excluded from these counts. The assay and dissolution sheets contain
different measurements and experimental structures. Their cells must not be
combined to manufacture a larger homogeneous sample. This review does not
claim that every possible scientific use of that workbook has been excluded.

### Restricted Pharmaceutical Data

The MSD description is scientifically relevant but the organizer's current
page requires member credentials and restricts sharing. No attempt was made
to bypass those conditions. Its table describes ten-result averages while
the explanatory paragraph refers to each tablet sampled. Raw columns and
their dictionary must resolve that distinction. Continuous production also
requires temporal and group-aware interpretation. Millions of process readings
do not supply millions of independent drug-content observations.

## Reproduction

The dated configuration is
`application/config/application_candidates_20261215.json`.
The industRial sources are pinned to original repository revision
`c90ff1101621be3bcb728f594d20e60f8c735cb8`. Original bytes remain under
ignored `application/data_local/application_candidates_20261215/`.
The public-source inventory records URLs, byte counts, and SHA256 hashes.
Downloaded R and Rmd files are read as documentation only and never executed.

Run focused tests without network access or third-party data:

```bash
make test-application-candidates
```

Explicitly retrieve verified public sources and reproduce the small summaries:

```bash
make application-candidates-prepare APPLICATION_CANDIDATES_DOWNLOAD=true
make verify-application-candidates
```

Once cached, `make application-candidates-prepare` requires no downloads.
`verify-application-candidates` reads cached original bytes and compares
recomputed summaries with the committed CSV files without rewriting them.
Dependencies are R, jsonlite, digest and xml2; tests additionally use testthat.
No package installation or external exdqlm checkout is needed.

The review checks required identifiers, repeated measurement keys, numeric
responses, source dimensions and hashes, workbook headers and sample cells,
and exact sample-range probabilities. Candidate eligibility requires every
scientific criterion to be explicitly affirmative. Missing facts cannot
become an affirmative decision. The suitability of unequal omitted tails is
checked separately from having two specification limits. Comparative widths
are not read or used.

The decision summary separates `failed_criteria` (documented obstacles) from
`unconfirmed_criteria` (unanswered questions); `unresolved` retains their
combined list. A request for clarification is therefore distinguishable from
an established limitation. Duplicate criterion names or source identifiers
are rejected, including contradictory duplicate entries. Invalid command-line
modes are tested to leave manuscript and assessment files unchanged.
An incomplete prior/scale review or unresolved units are recorded as
unconfirmed. `reuse_terms_adequate` concerns permission for the intended use,
including reproducible reporting; it replaces the ambiguous earlier field
`reuse_terms_checked`. A known restriction and an unanswered permission
question are recorded separately.
The review command has no fitting mode and checks that existing manuscript,
configuration, table and figure-data files remain unchanged.

## Completion Decision

The present assessment is complete. Retain the current qualified illustration
and proceed with article completion. The existing methodological and numerical
contributions do not depend on obtaining another dataset.

One optional source inquiry may clarify whether the syringe-diameter example
is suitable. Its modest measured asymmetry and unresolved provenance mean
that it is not an established improvement over the present application.
The assessment command sends no messages and does not initiate fitting.
Further inquiries are not a prerequisite for completing the article.

Before any replacement fitting, specify the population and response, inclusion
rules, group/temporal structure, sampling unit, n/c/p, response scale, priors,
and paired evaluation. The adopted root SD is 2 with learning rate 1; the
separate DP model uses concentration 1 and Normal(0,4^2) base distribution on
the declared fitting scale. New units or transformations do not automatically
inherit the calibration. Do not estimate these priors from evaluation data.
Retain the current results until actual replacement results are available and
have passed numerical, scientific and reporting checks.

Reopen the application decision when a confirmed source correction changes
the tablet interpretation or a better-defined dataset becomes available.
A correction requires a versioned impact assessment and only the affected
calculations; a new dataset requires its own prespecified evaluation. The
availability of unused cores alone does not justify another computation.

Any later article revision follows `STYLE_PROFILE.md`: define the observed
quantity and sampling unit before inference, distinguish loss-based root
inference from the DP response model, report empirical content with widths,
and restrict claims to what the study can support.

## Original References

- [Current pharmaceutical data descriptor](https://doi.org/10.1038/s41597-022-01203-x).
- [Needle-shield design-verification study](https://doi.org/10.3390/pharmaceutics18050559).
- [industRial book and data](https://j-ramalho.github.io/industRial/),
  [pinned original repository](https://github.com/J-Ramalho/industRial/tree/c90ff1101621be3bcb728f594d20e60f8c735cb8).
- [NIST original gear file](https://www.itl.nist.gov/div898/handbook/datasets/GEAR.DAT).
- [MSD study](https://doi.org/10.1287/msom.2024.0860),
  [organizer's access and sharing conditions](https://connect.informs.org/msom/awards/datadriven2020695).
- [Original minitablet workbook, version 1, CC BY 4.0](https://doi.org/10.5281/zenodo.13997250).

Public references and derived source counts are tracked. Private
correspondence, local inquiry drafts and internal plans remain outside Git.
