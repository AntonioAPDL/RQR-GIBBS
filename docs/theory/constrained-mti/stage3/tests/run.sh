#!/usr/bin/env bash
# Run from stage3. No writes to original reference scripts or fixtures.
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
if [[ ! -s engine/mti3.so || engine/kernel.cpp -nt engine/mti3.so ]]; then
  bash engine/build.sh
fi

# Fingerprint the frozen theory and fixture inputs before the runs.
sha256sum -c tests/baseline.sha256
(
 cd ../stage1
 python check_stage.py
 python penalized.py
)
(
 cd ../stage2
 python empirical.py --exact-only
 python scan_check.py
 python check_tables.py
 python fixtures.py "$tmp"
 Rscript --vanilla test_mti.R "$tmp"
)
python integer_probe.py
python tests/oracle.py "$tmp/hulls.csv"
for backend in fast reference; do
  Rscript --vanilla tests/legacy.R "$tmp" "$backend"
  Rscript --vanilla tests/hulls.R "$backend" "$tmp/hulls.csv"
done
Rscript --vanilla tests/inference.R
sha256sum --quiet -c tests/baseline.sha256
