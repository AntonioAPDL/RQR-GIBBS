#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
inc="$(Rscript --vanilla -e 'cat(R.home("include"))')"
out="mti3.so.$$"
trap 'rm -f "$out"' EXIT
"${CXX:-g++}" -std=c++17 -O3 -Wall -Wextra -Wpedantic -fPIC -shared \
  -fno-fast-math -ffp-contract=off -I"$inc" kernel.cpp -lgmpxx -lgmp -o "$out"
mv "$out" mti3.so
