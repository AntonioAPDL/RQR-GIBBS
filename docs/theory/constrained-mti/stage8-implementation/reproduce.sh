#!/bin/bash
# Clone/build on a writable checkout. Optional retained historical traces via MTI8_MENUS.
set -euo pipefail
cd "$(dirname "$0")"
unset PYTHONOPTIMIZE
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
export MTI8_LIB="$tmp/fit8.so"
mode=${1:---check}
[[ $mode == --full || $mode == --check ]]
sha256sum -c --quiet evidence.sha256
bash study/build.sh
python theory/exact_checks.py
python prior/check.py
mkdir "$tmp/primary"
cp study/{results,contrasts,keys,shared_test}.csv "$tmp/primary"
(
    python study/audit.py "$tmp/primary"
    cmp study/interpolate.csv "$tmp/primary/interpolate.csv"
) & audit=$!
bash validation/run.sh & exact=$!
jobs=("$audit" "$exact")
if [[ $mode == --full ]]; then
    bash ../stage4-implementation/study/build.sh
    python rates/rates.py --verify & jobs+=("$!")
    python rates/agreement.py --verify & jobs+=("$!")
    (python history/archive.py
     if [[ -n ${MTI8_MENUS:-} ]]; then python history/archive.py --menus "$MTI8_MENUS"; fi) & jobs+=("$!")
    (
        python rates/plot.py "$tmp/shifts.svg"
        cmp rates/shifts.svg "$tmp/shifts.svg"
        python study/experiment.py evaluate "$tmp" 5
        for f in keys results contrasts;do cmp "study/$f.csv" "$tmp/$f.csv";done
        python study/shared.py train "$tmp" 5
        for f in shared_lock shared_train;do cmp "study/$f.csv" "$tmp/$f.csv";done
        python study/shared.py test "$tmp" 5
        cmp study/shared_test.csv "$tmp/shared_test.csv"
    ) & jobs+=("$!")
fi
rc=0
for id in "${jobs[@]}"; do wait "$id" || rc=1;done
[[ "$rc" == 0 ]]
sha256sum -c --quiet evidence.sha256
echo "Stage 8 $mode passed."
