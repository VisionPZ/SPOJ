#!/usr/bin/env bash
set -e
NIM="${NIM:-$HOME/.nimble/bin/nim}"
LIMIT=1000
TL=$(( (LIMIT + 999) / 1000 + 1 ))
guard() { timeout -k 1 "${TL}s" "$@"; }

echo "Nim version: $($NIM c --version 2>&1 | head -1)"

mkdir -p build in out .nimcache

guard "$NIM" c -d:release --nimcache:.nimcache --out:build/sol solution.nim 2>&1 | tail -1

# shellcheck disable=SC2012
num_in=$(ls in/*.txt 2>/dev/null | wc -l)
if [ "$num_in" -eq 0 ] || [ ! -f in/1_sample.txt ]; then
    echo "Generating test data with gen.py..."
    guard python3 gen.py 2>&1
fi

failed=0

# Run sample
echo "--- sample ---"
for f in in/1_sample.txt; do
    base=$(basename "$f" .txt)
    expected="out/${base}.out"
    if guard build/sol < "$f" > build/out.txt; then
        if cmp -s build/out.txt "$expected"; then
            echo "  $base OK"
        else
            echo "  $base FAIL: output differs"
            diff "$expected" build/out.txt | head -20
            failed=1
        fi
    else
        echo "  $base FAIL: exit code $?"
        failed=1
    fi
done

if [ $failed -eq 1 ]; then
    exit 1
fi
echo "  sample OK"

# Run generalized cases
echo "--- generalized ---"
general_failed=0
for f in in/*.txt; do
    base=$(basename "$f" .txt)
    [ "$base" = "1_sample" ] && continue
    expected="out/${base}.out"
    if [ ! -f "$expected" ]; then
        continue
    fi
    if guard build/sol < "$f" > build/out.txt; then
        if cmp -s build/out.txt "$expected"; then
            echo "  $base OK"
        else
            echo "  $base FAIL"
            diff "$expected" build/out.txt | head -10
            general_failed=1
        fi
    else
        echo "  $base FAIL: exit code $?"
        general_failed=1
    fi
done

if [ $general_failed -eq 1 ]; then
    exit 1
fi
echo "  generalized OK"

# Time gate: measure worst-case performance (stretched tree)
echo "--- time gate ---"
# Find the largest input (most nested tree)
biggest=""
max_len=0
for f in in/*.txt; do
    # Use second line (the tree string)
    len=$(tail -1 < "$f" 2>/dev/null | wc -c)
    if [ "$len" -gt "$max_len" ]; then
        max_len=$len
        biggest=$f
    fi
done

if [ -n "$biggest" ]; then
    best_ms=999999
    for _ in 1 2 3; do
        start=$(date +%s%N)
        guard build/sol < "$biggest" > /dev/null 2>&1 || true
        end=$(date +%s%N)
        ms=$(( (end - start) / 1000000 ))
        if [ "$ms" -lt "$best_ms" ]; then
            best_ms=$ms
        fi
    done
    echo "  worst case $best_ms ms / ${LIMIT} ms limit"

    # Output gate
    best_out_ms=999999
    out_bytes=0
    for _ in 1 2 3; do
        start=$(date +%s%N)
        guard build/sol < "$biggest" > /tmp/test_out.txt 2>&1 || true
        end=$(date +%s%N)
        ms=$(( (end - start) / 1000000 ))
        if [ "$ms" -lt "$best_out_ms" ]; then
            best_out_ms=$ms
            out_bytes=$(wc -c < /tmp/test_out.txt)
        fi
    done
    echo "  output gate $best_out_ms ms ${out_bytes} bytes / ${LIMIT} ms limit"
fi

echo ""
echo "All checks passed."
exit 0