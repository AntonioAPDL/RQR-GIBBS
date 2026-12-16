#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
"${CXX:-g++}" -std=c++17 -O2 -Wall -Wextra -Wpedantic -UNDEBUG audit.cpp -lgmpxx -lgmp -o "$work/audit"
"$work/audit" fixtures > "$work/fixtures.tsv"
"$work/audit" > "$work/results.txt"
for f in results.txt fixtures.tsv; do
    if [[ "${1:-}" == "--write" ]]; then cp "$work/$f" "$f"
    else cmp "$f" "$work/$f"; fi
done
cat results.txt
