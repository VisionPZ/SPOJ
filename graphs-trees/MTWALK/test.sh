#!/usr/bin/env bash
set -e
LIMIT=1000
TL=$(( (LIMIT + 999) / 1000 + 1 ))
CC=${CC:-g++}
STD=${STD:-c++11}

guard() {
    timeout -k 1 "${TL}s" "$@"
}

echo "=== Compiler ==="
$CC --version | head -1

echo "=== Compile ==="
mkdir -p build
guard $CC -O2 -std=$STD -o build/sol solution.cpp

echo "=== Generate test cases ==="
python3 gen.py

PASS=0
FAIL=0
for infile in in/*.txt; do
    base=$(basename "$infile" .txt)
    exp="out/${base}.txt"
    if [ ! -f "$exp" ]; then
        echo "  no expected output for $base, skip"
        continue
    fi
    start=$(date +%s%N)
    guard build/sol < "$infile" > build/out.txt
    rc=$?
    end=$(date +%s%N)
    t_ms=$(( (end - start) / 1000000 ))
    if [ $rc -ge 124 ]; then
        echo "  FAIL $base TIMEOUT killed at ${t_ms}ms (judge $LIMIT ms)"
        FAIL=$((FAIL + 1))
        continue
    fi
    if cmp -s build/out.txt "$exp"; then
        echo "  OK $base (${t_ms}ms)"
        PASS=$((PASS + 1))
    else
        echo "  FAIL $base (${t_ms}ms) output mismatch"
        FAIL=$((FAIL + 1))
    fi
done

echo "=== Gates ==="

# time gate on worst-case
best=9999
for run in 1 2 3; do
    start=$(date +%s%N)
    guard build/sol < in/5_io_max.txt > build/time_gate.txt
    rc=$?
    end=$(date +%s%N)
    t_ms=$(( (end - start) / 1000000 ))
    if [ $rc -ge 124 ]; then
        echo "  time gate run $run: TIMEOUT killed at ${t_ms}ms"
    else
        echo "  time gate run $run: ${t_ms}ms"
        if [ $t_ms -lt $best ]; then best=$t_ms; fi
    fi
done
echo "  worst case $best ms / $LIMIT ms (hard kill at ${TL}s)"

# output gate
start=$(date +%s%N)
guard build/sol < in/5_io_max.txt > build/output_gate.txt
rc=$?
end=$(date +%s%N)
t_ms=$(( (end - start) / 1000000 ))
bytes=$(wc -c < build/output_gate.txt)
echo "  output gate ${t_ms}ms ${bytes} bytes / $LIMIT ms (hard kill ${TL}s)"

echo "=== Summary ==="
echo "  $PASS passed, $FAIL failed"
exit $FAIL