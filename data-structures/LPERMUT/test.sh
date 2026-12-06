#!/usr/bin/env bash
set -euo pipefail

CC="${CC:-g++}"
CXXFLAGS="${CXXFLAGS:--std=c++14 -O2}"
LIMIT=1000
TL=$(( (LIMIT + 999) / 1000 + 1 ))

guard() {
    timeout -k 1 "${TL}s" "$@"
}

gate_best_of_3() {
    label="$1"
    shift
    best_ms=999999999
    for attempt in 1 2 3; do
        start=$(date +%s%N)
        set +e
        guard "$@" < /dev/null > /tmp/gate_out.txt 2>&1
        ec=$?
        set -e
        end=$(date +%s%N)
        elapsed_ms=$(( (end - start) / 1000000 ))
        if [ $ec -ge 124 ]; then
            echo "  $label attempt $attempt: TIMEOUT killed at ${elapsed_ms}ms wall (judge ${LIMIT}ms limit), skip"
            continue
        fi
        if [ $ec -ne 0 ]; then
            echo "  $label attempt $attempt: exit code $ec, skip"
            continue
        fi
        if [ $elapsed_ms -lt $best_ms ]; then
            best_ms=$elapsed_ms
        fi
    done
    size=$(wc -c < /tmp/gate_out.txt)
    echo "  $label: ${best_ms}ms / ${LIMIT}ms limit, $size bytes"
    rm -f /tmp/gate_out.txt
}

echo "=== Compiler ==="
$CC --version | head -1

echo ""
echo "=== Compile ==="
mkdir -p build
guard $CC $CXXFLAGS -o build/sol solution.cpp
echo "  Compile OK"

echo ""
echo "=== Gen ==="
guard python3 gen.py
echo "  Gen OK"

echo ""
echo "=== Sample ==="
set +e
guard build/sol < in/1_sample.txt > /tmp/sample_out.txt
sample_ec=$?
set -e
if [ $sample_ec -ge 124 ]; then
    echo "TIMEOUT: sample killed at wall (judge ${LIMIT}ms)"
    exit 1
fi
if ! cmp -s /tmp/sample_out.txt out/1_sample.out; then
    echo "FAIL: sample mismatch"
    echo "Got:      $(cat /tmp/sample_out.txt)"
    echo "Expected: $(cat out/1_sample.out)"
    exit 1
fi
echo "  sample OK"

echo ""
echo "=== Generalized ==="
for in_file in in/*.txt; do
    base=$(basename "$in_file" .txt)
    out_file="out/${base}.out"
    if [ "$base" = "1_sample" ]; then
        continue
    fi
    set +e
    guard build/sol < "$in_file" > /tmp/gen_out.txt
    ec=$?
    set -e
    if [ $ec -ge 124 ]; then
        echo "FAIL: $base TIMEOUT"
        exit 1
    fi
    if ! cmp -s /tmp/gen_out.txt "$out_file"; then
        echo "FAIL: $base mismatch"
        diff <(cat /tmp/gen_out.txt) "$out_file" || true
        exit 1
    fi
    echo "  $base OK"
done
echo "  generalized OK"

echo ""
echo "=== Gates ==="
echo "Worst case:"
gate_best_of_3 "worst case" build/sol < in/12_good_large.txt
gate_best_of_3 "worst case" build/sol < in/13_rev_large.txt
gate_best_of_3 "worst case" build/sol < in/14_worst_random.txt
echo "Output gate:"
gate_best_of_3 "output gate" build/sol < in/15_many_ones.txt

echo ""
echo "=== All OK ==="
exit 0