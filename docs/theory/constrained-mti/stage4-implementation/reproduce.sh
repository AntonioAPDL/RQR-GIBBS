#!/usr/bin/env bash
# Linux. Use the source versions in this repository. No historical package fetch.
set -euo pipefail
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
mode=${1:---check}
case "$mode" in --check|--full) ;; *) echo "Use --check or --full" >&2; exit 2;; esac
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
sha256sum --quiet -c evidence.sha256
bash ../stage3/engine/build.sh
bash study/build.sh
python study/run.py test
python parity/kernel_check.py
Rscript --vanilla parity/wrapper_check.R
python theory/limits.py
python prior/bound.py
python stress/barrier.py
(cd stress && sha256sum --quiet -c protocol.sha256)
python feasibility/checks.py
python check.py
if [[ "$mode" == --full ]]; then
    # These four jobs run independently in a disposable, version-matched checkout.
    # A failed comparison stops release. Finish active children before cleanup.
    (
      python study/run.py 411 --jobs "${MTI_JOBS:-3}" --cache "$tmp/cache"
      python study/run.py 412 --jobs "${MTI_JOBS:-3}" --cache "$tmp/cache"
      python study/summarize.py "$tmp/cache" --out "$tmp/study"
      python study/clipping.py "$tmp/cache" "$tmp/study"
      python study/cost.py "$tmp/cache" "$tmp/study"
      for f in cells paired profile runs clipping floor raw_cost; do cmp "study/$f.csv" "$tmp/study/$f.csv"; done
    ) & a=$!
    (
      python audit/run.py --stream 412 --jobs 2 --out "$tmp/audit" --keep "$tmp/raw"
      python audit/plot.py "$tmp/audit"
      for f in audit/*.csv audit/residuals.tex; do cmp "$f" "$tmp/$f"; done
      python parity/check.py
    ) & b=$!
    (
      python stress/run.py --out "$tmp/stress" --jobs 2
      python stress/pair.py "$tmp/stress"
      python stress/check.py "$tmp/stress"
      for f in stress/*.csv; do cmp "$f" "$tmp/$f"; done
      python feasibility/certify.py
    ) & c=$!
    (
      python study/hidden.py
      python study/one_bump.py
      python study/switch.py
    ) & d=$!
    failed=0
    for pid in "$a" "$b" "$c" "$d"; do wait "$pid" || failed=1; done
    [[ "$failed" == 0 ]]
    python audit/crosscheck.py "$tmp/cache" "$tmp/raw" --stream 412
fi
sha256sum --quiet -c evidence.sha256
echo "Stage 4 $mode passed."
