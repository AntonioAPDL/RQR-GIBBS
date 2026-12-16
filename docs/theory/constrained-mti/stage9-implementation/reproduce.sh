#!/bin/bash
# Run on a fresh writable checkout. Only Stage 4's ignored bootstrap library persists.
set -euo pipefail
cd "$(dirname "$0")"
unset PYTHONOPTIMIZE
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
export MTI9_LIB="$tmp/mt.so" MTI8_LIB="$tmp/mt8.so"
mode=${1:---check}
jobs=${JOBS:-5}
[[ $mode == --full || $mode == --check ]]
sha256sum -c --quiet evidence.sha256
bash study/build.sh
bash ../stage8-implementation/study/build.sh
bash ../stage4-implementation/study/build.sh
python study/fixtures.py
python study/apply9.py
python theory/exact_examples.py
python theory/limits_checks.py
python study/audit.py
python transfer/audit.py
python transfer/geometry.py
bash validation/run.sh
if [[ $mode == --check ]]; then
    (cd R && Rscript check.R)
else
    python R/check.py
    python validation/precision/replay.py >"$tmp/precision.txt"
    cmp validation/precision/summary.txt "$tmp/precision.txt"
    python mechanism/phase.py
    python ../stage8-implementation/study/shared.py train "$tmp" "$jobs"
    python ../stage8-implementation/study/shared.py test "$tmp" "$jobs"
    for f in shared_train shared_lock shared_test; do cmp ../stage8-implementation/study/"$f.csv" "$tmp/$f.csv"; done
    python transfer/run.py evaluate "$tmp" "$jobs"
    python transfer/audit.py "$tmp"
    for f in keys standalone frozen transforms; do cmp "transfer/$f.csv" "$tmp/$f.csv"; done
    mkdir -p "$tmp/pilot"
    python study/main9.py pilot "$tmp/pilot" "$jobs"
    python study/analysis9.py "$tmp/pilot"
    python study/power.py "$tmp/pilot"
    for f in precision power; do cmp "study/$f.csv" "$tmp/pilot/$f.csv"; done
    python study/main9.py train "$tmp" "$jobs"
    for f in lock training; do cmp "study/$f.csv" "$tmp/$f.csv"; done
    python study/main9.py test "$tmp" "$jobs" 500000
    for f in study/{Matched,LN}_*.csv; do cmp "$f" "$tmp/$(basename "$f")"; done
    python study/exact_replay.py "$jobs"
fi
sha256sum -c --quiet evidence.sha256
echo "Stage 9 $mode passed."
