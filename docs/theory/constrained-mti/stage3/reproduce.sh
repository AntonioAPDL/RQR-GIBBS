#!/usr/bin/env bash
# Invoke from this directory or by path from a checkout of the research branch.
set -euo pipefail
cd "$(dirname "$0")"
mode=${1:---check}
case "$mode" in --check|--pilots|--full) ;; *) echo "Use --check, --pilots or --full" >&2; exit 2;; esac
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
unset PYTHONOPTIMIZE
python -c 'assert __debug__'
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
sha256sum --quiet -c results/evidence.sha256
bash engine/build.sh
Rscript --vanilla engine/example.R
bash tests/run.sh
python results/conditioning.py
python smoke/range_law.py --out "$tmp" >"$tmp/range.log"
python results/envelope.py --out "$tmp" >"$tmp/envelope.log"
cmp "$tmp/range.csv" smoke/range.csv
cmp "$tmp/envelope.csv" results/envelope.csv
python results/check.py
bash history/reproduce.sh winners
python pilot/parity.py --engine ../stage2/mti.R
python pilot/parity.py
python bench/restart.py
if [[ "$mode" != --check ]]; then
    python smoke/run.py --out "$tmp/draws" --keep "$tmp/draws" | tee "$tmp/smoke.log"
    for f in cells design law_check; do cmp "smoke/$f.csv" "$tmp/draws/$f.csv"; done
    python - "$tmp/draws/manifest.json" <<'PY'
import sys,json
assert json.load(open(sys.argv[1]))["records_sha256"] == json.load(open("smoke/manifest.json"))["records_sha256"]
PY
    python bench/budget.py "$tmp/draws" "$tmp/smoke.log" "$tmp"
    python pilot/run.py --cache "$tmp/cache" --out "$tmp/pilot" --jobs 2 --restart-check
    for f in contact focused records replay; do cmp "pilot/$f.csv" "$tmp/pilot/$f.csv"; done
    # Four independent pairs of R/Python processes. Set MTI_JOBS=1 for serial execution.
    printf '%s\n' LN Matched LNlight EXP | xargs -P "${MTI_JOBS:-2}" -n1 python pilot/parity.py --full --key
fi
if [[ "$mode" == --full ]]; then bash bench/run.sh "$tmp/bench"; fi
sha256sum --quiet -c results/evidence.sha256
echo "Stage 3 $mode completed."
