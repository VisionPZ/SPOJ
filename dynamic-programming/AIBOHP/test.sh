#!/usr/bin/env bash
set -e

CC=${CC:-g++}
NIM=${NIM:-nim}
LIMIT=8000  # 8s
TL=$(( (LIMIT + 999) / 1000 + 1 ))

guard() {
    timeout -k 1 "${TL}s" "$@"
}

echo "Compiler: $($CC --version | head -1)"
echo "Limit: ${LIMIT}ms wall +1s"

mkdir -p build

guard $CC -O2 -std=c++14 -o build/sol solution.cpp
echo "Compile OK"

# Run sample first
echo -n "1_sample ... "
guard ./build/sol < in/1_sample.txt > out/1_sample_actual.txt
if cmp -s out/1_sample.out out/1_sample_actual.txt; then
    echo "OK"
else
    echo "FAIL"
    exit 1
fi

# Run all other cases
echo "Generalized cases:"
for infile in in/*.txt; do
    base=$(basename "$infile" .txt)
    expected="out/${base}.out"
    actual="out/${base}_actual.txt"
    [ -f "$expected" ] || continue
    [ "$base" = "1_sample" ] && continue
    echo -n "  $base ... "
    start=$(date +%s%N)
    guard ./build/sol < "$infile" > "$actual"
    end=$(date +%s%N)
    elapsed_ms=$(( (end - start) / 1000000 ))
    if cmp -s "$expected" "$actual"; then
        echo "OK  (${elapsed_ms}ms)"
    else
        echo "FAIL (${elapsed_ms}ms)"
        exit 1
    fi
done

# Worst-case timing (longest string)
echo -n "Worst case ... "
longest=$(ls in/*.txt | xargs wc -c | sort -n | tail -2 | head -1 | awk '{print $2}')
start=$(date +%s%N)
for _ in 1 2 3; do
    guard ./build/sol < "$longest" > /dev/null
done
end=$(date +%s%N)
worst_ms=$(( (end - start) / 3000000 ))
echo "${worst_ms}ms / ${LIMIT}ms limit (best of 3)"

# Output gate
echo -n "Output gate ... "
outfile=$(mktemp)
start=$(date +%s%N)
guard ./build/sol < "$longest" > "$outfile"
end=$(date +%s%N)
gate_ms=$(( (end - start) / 1000000 ))
bytes=$(wc -c < "$outfile")
rm -f "$outfile"
echo "${gate_ms}ms ${bytes} bytes / ${LIMIT}ms limit"

echo ""
echo "All OK"