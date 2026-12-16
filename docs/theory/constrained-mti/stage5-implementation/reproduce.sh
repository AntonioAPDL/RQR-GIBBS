#!/usr/bin/env bash
# Run inside a writable, version-matched checkout with Python, R and GMP.
set -euo pipefail
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
mode=${1:---check}
case "$mode" in --check|--full) ;; *) echo 'Use --check or --full'; exit 2;; esac
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
sha256sum --quiet -c evidence.sha256
bash ../stage3/engine/build.sh
bash ../stage4-implementation/study/build.sh
python study/loader.py test
python study/verify.py
python dual/tail_bounds.py
python dual/witness.py test
python theory/checks.py
python stress/transfer.py --test
python stress/verify.py
python continuum/compare.py test
python continuum/checks.py
python parity/small.py
python parity/check.py --smoke
python parity/deploy.py
if [[ "$mode" == --full ]]; then
    mkdir -p "$tmp"/{study,dual,overlap,continuum,stress}
    (
      for s in 501 502 503; do python study/loader.py "$s" "$tmp/cache" 3; done
      python study/fit.py "$tmp/cache" "$tmp/study"
      cmp study/locked.json "$tmp/study/locked.json"
      python dual/witness.py lock "$tmp/cache" --out "$tmp/dual"
      cmp dual/frozen.json "$tmp/dual/frozen.json"
      python study/loader.py 504 "$tmp/cache" 3
      python dual/witness.py evaluate "$tmp/cache" --out "$tmp/dual" --frozen "$tmp/dual/frozen.json"
      python study/evaluate.py "$tmp/cache" "$tmp/study"
      python study/diagnose.py "$tmp/cache" "$tmp/study"
      python study/sensitivity.py "$tmp/cache" "$tmp/study"
      python study/figure.py "$tmp/study"
      for f in study/*.csv study/*.json study/*.tex dual/*.csv; do cmp "$f" "$tmp/$f"; done
      python parity/check.py
    ) & a=$!
    (
      python stress/transfer.py --jobs 2 --out "$tmp/stress"
      python stress/verify.py "$tmp/stress"
      python stress/branches.py "$tmp/stress" 2
      for f in stress/*.csv; do cmp "$f" "$tmp/$f"; done
    ) & b=$!
    (
      python overlap/experiment.py --out "$tmp/overlap"
      python overlap/example.py "$tmp/overlap"
      for f in overlap/*.csv; do cmp "$f" "$tmp/$f"; done
    ) & c=$!
    (
      python continuum/compare.py lock --jobs 2 --out "$tmp/continuum"
      cmp continuum/prices.json "$tmp/continuum/prices.json"
      python continuum/compare.py evaluate --jobs 2 --out "$tmp/continuum" --prices "$tmp/continuum/prices.json"
      for f in continuum/*.csv; do cmp "$f" "$tmp/$f"; done
    ) & d=$!
    failed=0
    for pid in "$a" "$b" "$c" "$d"; do wait "$pid" || failed=1; done
    [[ "$failed" == 0 ]]
fi
sha256sum --quiet -c evidence.sha256
echo "Stage 5 $mode passed."
