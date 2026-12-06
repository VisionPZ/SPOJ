#!/usr/bin/env bash
set -euo pipefail

LIMIT=1000
TL=$(( (LIMIT + 999) / 1000 + 1 ))

CC=g++
CXXFLAGS="-O2 -std=c++14"

guard() {
  timeout -k 1 "${TL}s" "$@"
}

mkdir -p in out build

echo "Compiler: $($CC --version | head -1)"
guard $CC $CXXFLAGS -o build/sol solution.cpp
echo "compile OK"

python3 gen.py
echo "gen.py OK"

run_case() {
  local name="$1"
  guard ./build/sol < "in/${name}.txt" > "out/${name}.out.tmp"
  if cmp -s "out/${name}.out" "out/${name}.out.tmp"; then
    echo "  ${name} OK"
    rm "out/${name}.out.tmp"
  else
    echo "  ${name} FAIL"
    diff "out/${name}.out" "out/${name}.out.tmp" || true
    rm -f "out/${name}.out.tmp"
    exit 1
  fi
}

run_case "1_sample"
echo "sample OK"

run_case "2_edges"
run_case "3_wide"
run_case "4_random"
echo "generalized OK"

# Time gate on worst case
start=$(date +%s%N)
guard ./build/sol < in/3_wide.txt > /dev/null
end=$(date +%s%N)
elapsed=$(( (end - start) / 1000000 ))
echo "worst case ${elapsed} ms / ${LIMIT} ms limit (hard kill $((${TL}+1))s)"

# Output gate on max output
start=$(date +%s%N)
guard ./build/sol < in/5_io.txt > /tmp/favdice_out.txt
end=$(date +%s%N)
elapsed=$(( (end - start) / 1000000 ))
byte_count=$(wc -c < /tmp/favdice_out.txt)
rm -f /tmp/favdice_out.txt
echo "output gate ${elapsed} ms ${byte_count} bytes / ${LIMIT} ms limit (hard kill $((${TL}+1))s)"

echo "all OK"