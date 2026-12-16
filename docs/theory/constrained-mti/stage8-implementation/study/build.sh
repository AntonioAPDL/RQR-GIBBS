#!/bin/bash
set -eu
cd "$(dirname "$0")"
g++ -Wall -O3 -ffp-contract=off -fPIC -shared -std=c++17 fit.cpp -o "${MTI8_LIB:?set temporary shared object path}"
