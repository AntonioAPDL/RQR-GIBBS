#!/usr/bin/env bash
# Run from a writable checkout. Temporary outputs are never substituted for a lock.
set -euo pipefail
cd "$(dirname "$0")"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
unset PYTHONOPTIMIZE
mode=${1:---check}
case "$mode" in --check|--full) ;; *) echo "Use --check or --full"; exit 2 ;; esac
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
sha256sum --quiet -c evidence.sha256
(cd ../stage6-implementation && sha256sum --quiet -c evidence.sha256)
bash ../stage3/engine/build.sh
python theory/scales.py
python study/audit.py
python study/range.py "$tmp"
cmp study/range.csv "$tmp/range.csv"
mkdir "$tmp/graph"
cp study/capacity.csv study/rules.csv "$tmp/graph/"
python study/figure.py "$tmp/graph"
cmp study/limits.tex "$tmp/graph/limits.tex"
python family/classification.py
python family/check.py
python parity/check.py
if [[ $mode == --full ]]; then
    mkdir -p "$tmp"/{study,pilot}
    (
        python study/run.py evaluate "$tmp/study" 6
        python study/range.py "$tmp/study"
        python study/audit.py "$tmp/study"
        python study/figure.py "$tmp/study"
        for f in study/*.csv study/limits.tex; do cmp "$f" "$tmp/$f"; done
    ) & primary=$!
    (
        python family/classification.py --check-count
        python family/witness.py pilot "$tmp/pilot.csv"
        cmp family/pilot.csv "$tmp/pilot.csv"
        python family/witness.py test "$tmp/verification.csv"
        cmp family/verification.csv "$tmp/verification.csv"
    ) & family=$!
    (
        python theory/brownian.py "$tmp"
        cmp theory/brownian.csv "$tmp/brownian.csv"
        python study/run.py pilot "$tmp/pilot" 2
    ) & secondary=$!
    rc=0
    for pid in "$primary" "$family" "$secondary"; do wait "$pid" || rc=1; done
    [[ $rc == 0 ]]
fi
sha256sum --quiet -c evidence.sha256
echo "Stage 7 $mode passed."
