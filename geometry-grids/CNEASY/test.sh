#!/usr/bin/env bash
set -euo pipefail

CC=${CC:-gcc}
SOLUTION=${SOLUTION:-solution.c}
EXECUTABLE=build/sol
LIMIT=${LIMIT:-1000}
TL=$(( (LIMIT + 999) / 1000 + 1 ))

guard() {
    timeout -k 1 "${TL}s" "$@"
}

"$CC" --version | head -1
mkdir -p build .nimcache
guard "$CC" -O2 -std=c99 -o "$EXECUTABLE" "$SOLUTION"

echo '=== sample ==='
guard ./"$EXECUTABLE" < in/1_sample.txt > out/1_sample.txt
if cmp -s out/1_sample.txt out/1_sample.out; then
    echo 'sample OK'
else
    echo 'sample FAIL'
    diff out/1_sample.txt out/1_sample.out | head -20
    exit 1
fi

echo '=== edge cases ==='
guard ./"$EXECUTABLE" < in/2_edges.txt > out/2_edges.txt
if cmp -s out/2_edges.txt out/2_edges.out; then
    echo 'edge cases OK'
else
    echo 'edge cases FAIL'
    diff out/2_edges.txt out/2_edges.out | head -20
    exit 1
fi

echo '=== wide ==='
guard ./"$EXECUTABLE" < in/3_wide.txt > out/3_wide.txt
if cmp -s out/3_wide.txt out/3_wide.out; then
    echo 'wide OK'
else
    echo 'wide FAIL'
    diff out/3_wide.txt out/3_wide.out | head -20
    exit 1
fi

echo '=== random ==='
guard ./"$EXECUTABLE" < in/4_random.txt > out/4_random.txt
if cmp -s out/4_random.txt out/4_random.out; then
    echo 'random OK'
else
    echo 'random FAIL'
    diff out/4_random.txt out/4_random.out | head -20
    exit 1
fi

echo '=== io stress ==='
start=$(date +%s%N)
guard ./"$EXECUTABLE" < in/5_io.txt > out/5_io.txt
end=$(date +%s%N)
elapsed_ms=$(( (end - start) / 1000000 ))
bytes=$(wc -c < out/5_io.txt)
if cmp -s out/5_io.txt out/5_io.out; then
    echo "io stress OK (${elapsed_ms} ms, ${bytes} bytes / ${LIMIT} ms limit)"
else
    echo 'io stress FAIL'
    diff out/5_io.txt out/5_io.out | head -20
    exit 1
fi

echo '=== all OK ==='