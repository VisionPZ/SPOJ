#!/usr/bin/env bash
set -euo pipefail

LIMIT=2000
TL=$(( (LIMIT + 999) / 1000 + 1 ))

CXX=${CXX:-g++}
CXXFLAGS="-std=c++14 -O2"

guard() {
    timeout -k 1 "${TL}s" "$@"
}

echo "Compiler: $($CXX --version | head -1)"
echo "Flags: $CXXFLAGS"
echo "Time limit: ${LIMIT} ms  (hard kill ${TL}s)"

mkdir -p build
guard $CXX $CXXFLAGS -o build/sol solution.cpp
echo "Compilation OK"

run() {
    local infile="$1"
    local outfile="$2"
    guard build/sol < "$infile" > build/out.txt
    if cmp -s build/out.txt "$outfile"; then
        return 0
    else
        return 1
    fi
}

echo "--- 1_sample ---"
if run in/1_sample.txt out/1_sample.out; then
    echo "sample OK"
else
    echo "sample FAIL"
    exit 1
fi

echo "--- Generalized ---"
for case in 2_edges 3_wide 4_random 5_io; do
    if run "in/${case}.txt" "out/${case}.out"; then
        echo "  ${case} OK"
    else
        echo "  ${case} FAIL"
        exit 1
    fi
done
echo "generalized OK"

# Worst-case timing
echo "--- Worst case timing ---"
startTime=$(date +%s%N)
guard build/sol < in/4_random.txt > /dev/null
endTime=$(date +%s%N)
elapsedMs=$(( (endTime - startTime) / 1000000 ))
echo "worst case $elapsedMs ms / ${LIMIT} ms"

# IO gate - max output
echo "--- IO gate ---"
startTime=$(date +%s%N)
guard build/sol < in/5_io.txt > build/io_output.txt
endTime=$(date +%s%N)
ioMs=$(( (endTime - startTime) / 1000000 ))
byteCount=$(wc -c < build/io_output.txt)
echo "output gate ${ioMs} ms ${byteCount} bytes / ${LIMIT} ms limit (hard kill ${TL}s)"

echo ""
echo "All tests passed"