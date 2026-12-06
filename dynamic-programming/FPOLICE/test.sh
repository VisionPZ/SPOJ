#!/usr/bin/env bash
set -euo pipefail

CXX=${CXX:-g++}
LIMIT=3000
TL=$(( (LIMIT + 999) / 1000 + 1 ))

run_guard() {
    timeout -k 1 "${TL}s" "$@"
}

compile_guard() {
    timeout 600 "$@"
}

gen_guard() {
    timeout 300 "$@"
}

echo "CXX: $($CXX --version | head -1)"

cd "$(dirname "$0")"

rm -rf build 2>/dev/null || true
mkdir -p build

echo "Compiling..."
compile_guard $CXX -std=c++17 -O2 -o build/sol solution.cpp
echo "Compiled OK."

echo "Generating test data..."
gen_guard python3 gen.py
echo "Generated OK."

total_pass=0
total_fail=0

echo ""
echo "=== Sample ==="
if run_guard ./build/sol < in/1_sample.txt | diff - out/1_sample.out > /dev/null 2>&1; then
    echo "sample OK"
    total_pass=$((total_pass + 1))
else
    echo "sample FAIL"
    total_fail=$((total_fail + 1))
fi

echo ""
echo "=== Generalized cases ==="
for infile in in/*.txt; do
    base=$(basename "$infile" .txt)
    [ "$base" = "1_sample" ] && continue
    expected="out/$base.out"
    [ -f "$expected" ] || continue

    start=$(date +%s%N)
    if run_guard ./build/sol < "$infile" | diff - "$expected" > /dev/null 2>&1; then
        elapsed_ms=$(( ( $(date +%s%N) - start ) / 1000000 ))
        echo "$base OK (${elapsed_ms}ms)"
        total_pass=$((total_pass + 1))
    else
        rc=$?
        if [ $rc -ge 124 ]; then
            echo "$base TIMEOUT"
        else
            echo "$base FAIL"
        fi
        total_fail=$((total_fail + 1))
    fi
done

echo ""
echo "=== Worst-case time gate ==="
worst_in=$(ls -S in/*.txt | head -1)
base=$(basename "$worst_in" .txt)
best_t=999999
for run in 1 2 3; do
    start=$(date +%s%N)
    if run_guard ./build/sol < "$worst_in" > /dev/null 2>&1; then
        elapsed_ms=$(( ( $(date +%s%N) - start ) / 1000000 ))
        [ $elapsed_ms -lt $best_t ] && best_t=$elapsed_ms
    else
        echo "worst case killed on run $run"
        best_t=999999
    fi
done
echo "worst case $best_t ms / $LIMIT ms limit (hard kill ${TL}s)"

echo ""
echo "=== Output/IO gate ==="
io_file="in/5_io.txt"
if [ -f "$io_file" ]; then
    start=$(date +%s%N)
    result=$(run_guard ./build/sol < "$io_file" 2>&1)
    elapsed_ms=$(( ( $(date +%s%N) - start ) / 1000000 ))
    byte_count=$(echo "$result" | wc -c)
    echo "output gate $elapsed_ms ms $byte_count bytes / $LIMIT ms limit (hard kill ${TL}s)"
    if echo "$result" | diff - "out/5_io.out" > /dev/null 2>&1; then
        echo "output gate content OK"
    else
        echo "output gate content FAIL"
        total_fail=$((total_fail + 1))
    fi
fi

echo ""
echo "=== Summary ==="
echo "passed: $total_pass, failed: $total_fail"
[ $total_fail -eq 0 ] && echo "ALL OK" || echo "SOME FAILED"
exit $total_fail