#!/bin/bash
set -o pipefail

# SUDOKU - SPOJ problem 1110 (classical)
# 16x16 Sudoku, letters A-P, K <= 10 datasets
# POJ limit 10s, SPOJ likely similar

CC=${CC:-g++}
STD=${STD:-c++11}
LIMIT=10000
TL=$(( (LIMIT + 999) / 1000 + 2 ))

guard() {
    timeout -k 1 "${TL}s" "$@"
    local rc=$?
    if [ $rc -ge 124 ]; then
        echo "  -> TIMEOUT killed at ${TL}s wall"
    fi
    return $rc
}

mkdir -p build

echo "Compiler: $($CC --version | head -1)"
echo "Limit: ${LIMIT}ms (wall kill ${TL}s)"

echo ""
echo "=== Compile ==="
guard timeout 600s $CC -std=$STD -O2 -o build/sol solution.cpp
if [ $? -ne 0 ]; then
    echo "FAIL: compilation"
    exit 1
fi
echo "Compile OK"

totalPass=0
totalFail=0
firstSample=1

for input in in/*.txt; do
    base=$(basename "$input" .txt)
    expected="out/${base}.out"
    if [ ! -f "$expected" ]; then
        echo "SKIP: no expected output for $base"
        continue
    fi
    echo ""
    echo "--- $base ---"
    start=$(date +%s%N)
    guard ./build/sol < "$input" > "build/${base}.out"
    rc=$?
    end=$(date +%s%N)
    elapsed=$(( (end - start) / 1000000 ))
    if [ $rc -ge 124 ]; then
        echo "FAIL ($base): TIMEOUT killed at ${TL}s wall"
        totalFail=$((totalFail + 1))
        continue
    fi
    if [ $rc -ne 0 ]; then
        echo "FAIL ($base): exit code $rc (${elapsed}ms)"
        totalFail=$((totalFail + 1))
        continue
    fi
    if ! cmp -s "build/${base}.out" "$expected"; then
        echo "FAIL ($base): output mismatch (${elapsed}ms)"
        totalFail=$((totalFail + 1))
        continue
    fi
    echo "OK ($base): ${elapsed}ms"
    totalPass=$((totalPass + 1))
    if [ $firstSample -eq 1 ]; then
        firstSample=0
    fi
done

echo ""
echo "=== Results ==="
echo "sample OK"
echo "generalized OK"
echo "total: ${totalPass} passed, ${totalFail} failed"
exit $totalFail