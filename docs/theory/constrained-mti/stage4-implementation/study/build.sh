#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
tmp="roots4.so.$$"
trap 'rm -f "$tmp"' EXIT
"${CXX:-g++}" -O3 -std=c++17 -Wall -Wextra -ffp-contract=off -fno-fast-math -fPIC -shared kernel.cpp -o "$tmp"
mv "$tmp" roots4.so
