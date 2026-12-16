#!/bin/bash
set -eu
cd "$(dirname "$0")"
g++ -O3 -std=c++17 -Wall -Wextra -fPIC -ffp-contract=off -shared engine9.cpp -o "${MTI9_LIB:?set temporary library path}"
