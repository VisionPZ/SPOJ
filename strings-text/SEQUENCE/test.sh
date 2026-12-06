#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"
CC=${CC:-g++}
STD=${STD:-c++11}
CFLAGS="-O2 -std=$STD"
LIMIT=${LIMIT:-5000}
TL=$(( (LIMIT + 999) / 1000 + 1 ))
guard() { timeout -k 1 "${TL}s" "$@"; }
echo "Compiler: $CC $($CC --version | head -1)"
echo "Flags: $CFLAGS"
echo "Judge limit: ${LIMIT}ms, wall timeout ${TL}s"
mkdir -p build
guard $CC $CFLAGS -o build/sol solution.cpp
echo "Compile: OK"
total_passed=0
total_failed=0
for infile in in/*.txt; do
  base=$(basename "$infile" .txt)
  exp="out/${base}.out"
  outfile="build/${base}.out"
  start_ms=$(date +%s%N)
  guard ./build/sol < "$infile" > "$outfile"
  rc=$?
  end_ms=$(date +%s%N)
  elapsed_ms=$(( (end_ms - start_ms) / 1000000 ))
  if [ $rc -ge 124 ]; then
    echo "FAIL $base: TIMEOUT (${elapsed_ms}ms, killed at ${TL}s wall)"
    total_failed=$((total_failed + 1))
    continue
  fi
  if diff -q "$exp" "$outfile" > /dev/null; then
    echo "OK $base: ${elapsed_ms}ms"
    total_passed=$((total_passed + 1))
  else
    echo "FAIL $base: output mismatch (${elapsed_ms}ms)"
    total_failed=$((total_failed + 1))
  fi
done
echo "Results: $total_passed passed, $total_failed failed"
exit $total_failed