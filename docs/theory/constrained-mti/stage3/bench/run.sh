#!/usr/bin/env bash
# Run after bash engine/build.sh from stage3. Optional output directory.
set -eu
out=${1:-bench}
mkdir -p "$out"
scratch=$(mktemp -d)
trap 'rm -rf "$scratch"' EXIT
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
# Backend order is randomized for a full run. One process per backend.
for variant in $(printf '%s\n' fast reference | shuf); do
  Rscript --vanilla bench/work.R "$variant" "$scratch/$variant.csv"
done
python bench/analyze.py "$scratch" "$out"
python bench/restart.py
Rscript --vanilla bench/pressure.R
