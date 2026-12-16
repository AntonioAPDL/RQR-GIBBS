#!/usr/bin/env bash
# No writes to the source checkout, its refs or the original package installation.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
article=$(cd "$here/../../../../.." && pwd)
stage1="$here/../../stage1"
action=${1:-winners}
case "$action" in
    winners|menus|paths) ;;
    *) echo 'Use reproduce.sh [winners|menus|paths]' >&2; exit 2;;
esac
tmp=$(mktemp -d "${TMPDIR:-/tmp}/mti-replay.XXXXXXXX")
echo "Private workspace: $tmp"
if [ "${HISTORY_KEEP:-0}" != 1 ]; then trap 'rm -rf "$tmp"' EXIT; fi
cd "$tmp"
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
if [ "$action" != paths ]; then
    mkdir winners
    (cd winners && python3 "$stage1/mode_audit.py")
    cmp winners/mode_summary.csv "$stage1/mode_summary.csv"
    cmp winners/mode_by_q.csv "$stage1/mode_by_q.csv"
    python3 "$here/check.py" "$here"
    if [ "$action" = winners ]; then exit 0; fi
fi
url=${HISTORY_GIT_SOURCE:-$(git -C "$article" remote get-url origin)}
git init -q repo
git -C repo remote add origin "$url"
if [ "$action" = paths ]; then
    git -C repo fetch -q --filter=blob:none origin '+refs/heads/*:refs/remotes/origin/*'
    git -C repo rev-list --all > commits
    while read -r commit; do
        git -C repo ls-tree -r --name-only "$commit"
    done < commits | LC_ALL=C sort -u > pathnames
    wc -l commits pathnames
    grep -E 'bayes_uq_validation_results|fit_041001.rds|fit_048001.rds|fit_050001.rds|fit_001414.rds|application/outputs/.*mti_fixed_prior_' pathnames || true
    exit 0
fi
base=9b53485fc9e4d6ab43a92d80a1b0931bf58c910e
fix=abd14dbb8c4aa06f5622f256edb609646acd273b
generators=9462d7342225be50be6f28cccbd5d1f854a705a5
precision=9569be98ce285fe2359c939a645651bc00a14858
git -C repo fetch -q --no-tags --depth=1 origin "$base" "$fix" "$generators" "$precision"
git -C repo update-ref --no-deref HEAD "$base"
git -C repo diff --quiet "$base" "$fix" -- application/R application/src
git -C repo diff --quiet "$fix" "$precision" -- application/R application/src application/scripts/lib/mti_fixed_prior.R
mkdir src install work results
git -C repo archive "$base" application | tar -xf - -C src
git -C repo archive "$base" application/scripts/lib application/config \
    tables/tolerance_validation_article_scan_calibration.csv \
    figures/data/pharma_mti_application_20261020/{observed_batches.csv,split_membership.csv.gz} | tar -xf - -C work
git -C repo show "$fix:application/scripts/lib/mti_fixed_prior.R" >work/repair.R
# The old package Makevars assumes BLAS/LAPACK are already loaded by R.
# Pass these libraries explicitly for platforms with lazy symbol resolution.
export R_LIBS="$tmp/install${R_LIBS:+:$R_LIBS}"
if [ -f "${R_MAKEVARS_USER:-$HOME/.R/Makevars}" ]; then
    cp "${R_MAKEVARS_USER:-$HOME/.R/Makevars}" "$tmp/Makevars"
fi
printf '\nPKG_LIBS += $(LAPACK_LIBS) $(BLAS_LIBS) $(FLIBS)\n' >>"$tmp/Makevars"
export R_MAKEVARS_USER="$tmp/Makevars"
R CMD INSTALL --no-docs --no-html --library="$tmp/install" src/application
(cd work && GIT_DIR="$tmp/repo/.git" Rscript --vanilla "$here/menus.R")
python3 "$here/compare.py" "$tmp/work" "$tmp/results"
python3 "$here/check.py" "$tmp/results"
