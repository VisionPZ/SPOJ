#!/usr/bin/env bash
set -euo pipefail

LIMIT=2500
TL=$(( (LIMIT + 999) / 1000 + 1 ))

CC=${CC:-g++}
STD=${STD:-c++14}

TIMEOUT_BIN=$(command -v timeout 2>/dev/null || echo "timeout")

guard() {
    "$TIMEOUT_BIN" -k 1 "$TL" "$@"
}

run_with_timeout() {
    local t="$1"; shift
    "$TIMEOUT_BIN" -k 1 "$t" "$@"
}

echo "Compiler: $($CC --version | head -1)"
echo ""

# Build
echo "Compiling..."
rm -rf .nimcache build
mkdir -p build
"$TIMEOUT_BIN" 600 $CC -std=$STD -O2 -o build/sol solution.cxx -DONLINE_JUDGE
echo ""

ALL_OK=1

# Sample
guard ./build/sol < in/1_sample.txt > out/1_sample.run 2>/dev/null
if cmp out/1_sample.run out/1_sample.out > /dev/null 2>&1; then
    echo "sample OK"
else
    echo "sample FAIL"
    diff out/1_sample.run out/1_sample.out
    ALL_OK=0
fi

# Generalized tests
for f in in/*.txt; do
    base=$(basename "$f" .txt)
    [ "$base" = "1_sample" ] && continue
    guard ./build/sol < "in/${base}.txt" > "out/${base}.run" 2>/dev/null
    if cmp "out/${base}.run" "out/${base}.out" > /dev/null 2>&1; then
        echo "$base OK"
    else
        echo "$base FAIL"
        diff "out/${base}.run" "out/${base}.out"
        ALL_OK=0
    fi
done

echo ""

# Time gates
echo "--- Time gates ---"
for gate_input in in/*.txt; do
    base=$(basename "$gate_input" .txt)
    best_ms=99999999
    best_bytes=0
    for run_idx in 1 2 3; do
        started=$(date +%s%N)
        if run_with_timeout $(($TL + 2)) ./build/sol < "$gate_input" > /tmp/hknap_gate 2>/dev/null; then
            ended=$(date +%s%N)
            elapsed=$(( (ended - started) / 1000000 ))
            if [ "$elapsed" -lt "$best_ms" ]; then best_ms=$elapsed; fi
        else
            echo "$base run $run_idx killed (timeout)"
        fi
    done
    bytes=$(wc -c < /tmp/hknap_gate 2>/dev/null || echo 0)
    if [ "$bytes" -gt "$best_bytes" ]; then best_bytes=$bytes; fi
    echo "$base best $best_ms ms / $LIMIT ms limit $best_bytes bytes"
done

echo ""

if [ "$ALL_OK" = "1" ]; then
    echo "All OK"
    exit 0
else
    echo "FAIL"
    exit 1
fi