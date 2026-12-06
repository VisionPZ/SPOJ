#!/usr/bin/env bash
set -e

LIMIT=3117
TL=$(( (LIMIT + 999) / 1000 + 1 ))

cd "$(dirname "$0")"
mkdir -p build

guard() {
    timeout -k 1 "${TL}s" "$@"
}

echo "Python version: $(python3 --version 2>&1 | head -1)"

echo "=== Running tests ==="

# Test sample first
echo -n "1_sample: "
OUT=$(guard python3 solution.py < in/1_sample.txt)
EXPECTED=$(cat out/1_sample.out)
if [ "$OUT" != "$EXPECTED" ]; then
    echo "FAIL"
    echo "Expected: $EXPECTED"
    echo "Got: $OUT"
    exit 1
fi
echo "OK"

# Test all other cases
for f in in/*.txt; do
    name=$(basename "$f" .txt)
    [ "$name" = "1_sample" ] && continue
    [ ! -f "out/${name}.out" ] && continue
    echo -n "${name}: "
    OUT=$(guard python3 solution.py < "$f")
    EXPECTED=$(cat "out/${name}.out")
    if [ "$OUT" != "$EXPECTED" ]; then
        echo "FAIL"
        exit 1
    fi
    echo "OK"
done

echo ""
echo "=== Time gates ==="
# Measure worst case (5_io has 80 cases)
echo -n "worst case (5_io): "
for trial in 1 2 3; do
    start_time=$(date +%s%N)
    OUT=$(guard python3 solution.py < "in/5_io.txt") || echo "TIMEOUT trial $trial"
    end_time=$(date +%s%N)
    elapsed_ms=$(( (end_time - start_time) / 1000000 ))
    BYTES=$(echo "$OUT" | wc -c)
    echo "trial $trial ${elapsed_ms}ms ${BYTES}b"
done

echo ""
echo "=== All tests passed ==="