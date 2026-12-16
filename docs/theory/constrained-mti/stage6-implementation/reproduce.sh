#!/usr/bin/env bash
# Linux. Use a clean writable checkout. No data downloads.
set -euo pipefail
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
mode=${1:---check}
case "$mode" in --check|--full) ;; *) echo "Use --check or --full"; exit 2 ;; esac
temp=$(mktemp -d)
trap 'rm -rf "$temp"' EXIT
sha256sum --quiet -c evidence.sha256
(cd ../stage5-implementation && sha256sum --quiet -c evidence.sha256)
bash ../stage3/engine/build.sh
bash ../stage4-implementation/study/build.sh
python theory/checks.py
python local/gaussian.py
python ../stage5-implementation/dual/tail_bounds.py
python study/replay.py
python study/audit.py test
python dual/compare.py test
python stress/transfer.py --test
python stress/verify.py stress
python parity/check.py --smoke
if [[ $mode == --full ]]; then
    mkdir -p "$temp"/{study,dual,stress}
    (
        python study/data6.py pilot "$temp/study"
        cmp study/screen.json "$temp/study/screen.json"
        python study/data6.py 601 1000 3 "$temp/cache"
        python study/learn.py "$temp/cache" "$temp/study"
        python study/data6.py 602 10000 3 "$temp/cache"
        python study/data6.py 603 5000 3 "$temp/cache"
        python study/train.py "$temp/cache" "$temp/study"
        cmp study/locked.json "$temp/study/locked.json"
        python dual/compare.py lock "$temp/cache" "$temp/dual"
        cmp dual/prices.json "$temp/dual/prices.json"
        python study/data6.py 604 50000 4 "$temp/cache"
        python study/evaluate6.py "$temp/cache" "$temp/study"
        python dual/compare.py evaluate "$temp/cache" "$temp/dual"
        python study/audit.py "$temp/cache" "$temp/study"
        python study/figure.py "$temp/study"
        for f in study/*.{json,csv,npz,tex} dual/*.{json,csv}; do cmp "$f" "$temp/$f"; done
    ) & a=$!
    (
        python stress/transfer.py --jobs 2 --out "$temp/stress"
        python stress/verify.py "$temp/stress"
        for f in stress/*.csv; do cmp "$f" "$temp/$f"; done
    ) & b=$!
    python parity/check.py --deploy & c=$!
    fail=0
    for job in "$a" "$b" "$c"; do wait "$job" || fail=1; done
    [[ $fail == 0 ]]
fi
sha256sum --quiet -c evidence.sha256
echo "Stage 6 $mode passed."
