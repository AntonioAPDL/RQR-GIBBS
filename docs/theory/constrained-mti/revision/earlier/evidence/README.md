# Reproducing the MTI article audit

For this repository snapshot, prepare a temporary copy of this evidence folder from here.

    root=$(git rev-parse --show-toplevel)
    work=$(mktemp -d)
    cp -r .. "$work/earlier"
    cp ../../../{methods,scan,reserve}.py "$work/earlier/evidence/"
    cp "$root"/figures/data/mti_skewness_extension_20261121/{primary_cells,paired_comparison,population_content_references}.csv "$work/earlier/evidence/"
    cd "$work/earlier/evidence"

Run there using Python. Use the repository root stored in $root for the check.py argument. Tested with numpy 2.3.5, scipy 1.17.0, pandas 2.2.3 and matplotlib 3.10.8.

    python test_scan.py
    python pilot.py
    python direct.py
    python curves.py
    python analyze.py
    python plot.py
    python check.py /path/to/RQR-GIBBS

From the parent directory compile MTI_Refocus_Audit.tex twice with pdflatex. The figure is included.

## Sources

Use https://github.com/AntonioAPDL/RQR-GIBBS at 150a7b7d8da2ebba61fed66674c8a044e550c33d for check.py. This script reads the archived batch and split tables directly and checks probabilities, row IDs and held-out fractions. No patient or batch data are needed for the other scripts. application.csv contains only aggregates. Three input CSVs (primary_cells, paired_comparison, population_content_references) are taken from figures/data/mti_skewness_extension_20261121 in that revision. The reported ECM results use those historical fits. There is no new ECM fitting. The three files methods.py, reserve.py and scan.py are from docs/theory/constrained-mti at 0dc4f493a7c93f86a015d7a78ba74cbc5671f043 in the same repository. These exploratory routines use floating point in the mean tests. Consult MTI_Joint.tex there for full derivations. No external validation of these tests is implied.

## Reading the tables

- design gives the full count k and half-budget count j, DP cutoff gamma and inverse r, B(k), scan confidence at floor(r), k-1 and k, and the fixed block probability for nc+1 observations. test_scan checks enumeration for small sample sizes.
- pilot and direct use matching rows by n, eps and rep. Only 2,000 distinct samples per n. eps, width and absolute displacement are in population SD. content in pilot's method column means a scan with the joint count. nominal means the shortest nc+1 block. Neither is a fit of the loss. right flags an upper endpoint at the known support limit. direct reports the constrained empirical search. extra and change measure direct minus comparator width and joint success.
- curves gives analytic partial moments and numerical inverse solutions for the article's unimodal laws. The shortest tilt is nonpositive in these examples. The inversion uses this orientation. For the reflected laws reverse the direction. Original reference endpoints are numerical, including near-boundary approximations.
- blocks reports 4,000 samples per law and design, shared across contents within each law and n. gap is DP minus scan width on returned draws. different counts any changed width including failure. contrasts joins these to historical ECM and Young–Mathew aggregates. free identifies the six designs in this particular grid with k<n. It is not a general feasibility condition. Reuse across methods and designs precludes treating all rows as independent.
- summary and direct_summary give Monte Carlo summaries. Use raw compressed CSVs for paired uncertainties. Seeds are in the scripts.
