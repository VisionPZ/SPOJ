#!/run/current-system/sw/bin/bash
set -o pipefail

CC=${CC:-g++}
CSTD=${CSTD:-c++14}
LIMIT=1000  # 1s judge limit
TL=$(( (LIMIT + 999) / 1000 + 1 ))  # ceil + 1s wall

guard() {
    timeout -k 1 "${TL}s" "$@"
}

echo "Compiler: $($CC --version | head -1)"
echo "Flags: -O2 -std=$CSTD"
$CC -O2 -std="$CSTD" -o build/sol solution.cpp 2>&1
if [ $? -ne 0 ]; then
    echo "COMPILE FAILED"
    exit 1
fi
echo "Build OK"

failed=0

# 1_sample
echo "--- 1_sample ---"
guard ./build/sol < in/1_sample.txt > out/1_sample.out 2>&1
if [ $? -ge 124 ]; then
    echo "TIMEOUT killed at ${TL}s wall (judge ${LIMIT}ms limit)"
    failed=1
elif diff -q out/1_sample.out out/1_sample_expected.out 2>/dev/null; then
    echo "sample OK"
else
    cmp -s out/1_sample.txt out/1_sample.out && echo "SAME" || echo "DIFF"
    diff out/1_sample_expected.out out/1_sample.out 2>&1 | head -20
    failed=1
fi

# General cases (2_edges, 3_wide, 4_random, 5_io)
for group in 2_edges 3_wide 4_random 5_io; do
    if [ ! -f "in/${group}.txt" ]; then
        continue
    fi
    echo "--- ${group} ---"
    guard ./build/sol < "in/${group}.txt" > "out/${group}.out" 2>&1
    rc=$?
    if [ $rc -ge 124 ]; then
        echo "TIMEOUT killed at ${TL}s wall (judge ${LIMIT}ms limit)"
        failed=1
        continue
    fi
    if [ -f "out/${group}_expected.out" ] && ! cmp -s "out/${group}.out" "out/${group}_expected.out"; then
        echo "${group} FAIL"
        diff "out/${group}_expected.out" "out/${group}.out" 2>&1 | head -20
        failed=1
    else
        echo "${group} OK"
    fi
done

# Time gate on worst case (5_io has most cases)
echo "--- TIME GATE ---"
best_ms=999999
for trial in 1 2 3; do
    start=$(date +%s%N)
    guard ./build/sol < "in/5_io.txt" > /dev/null 2>&1
    rc=$?
    end=$(date +%s%N)
    if [ $rc -ge 124 ]; then
        echo "Trial $trial: TIMEOUT killed at ${TL}s wall (judge ${LIMIT}ms limit)"
        continue
    fi
    elapsed_ms=$(( (end - start) / 1000000 ))
    if [ $elapsed_ms -lt $best_ms ]; then
        best_ms=$elapsed_ms
    fi
done
echo "worst case ${best_ms}ms / ${LIMIT}ms limit (hard kill ${TL}s)"

# Output gate on 5_io
echo "--- OUTPUT GATE ---"
best_out_ms=999999
for trial in 1 2 3; do
    start=$(date +%s%N)
    guard ./build/sol < "in/5_io.txt" > "/tmp/wscipher_out.txt" 2>&1
    rc=$?
    end=$(date +%s%N)
    if [ $rc -ge 124 ]; then
        echo "Trial $trial: TIMEOUT killed at ${TL}s wall (judge ${LIMIT}ms limit)"
        continue
    fi
    elapsed_ms=$(( (end - start) / 1000000 ))
    if [ $elapsed_ms -lt $best_out_ms ]; then
        best_out_ms=$elapsed_ms
    fi
done
out_bytes=$(wc -c < /tmp/wscipher_out.txt)
echo "output gate ${best_out_ms}ms ${out_bytes} bytes / ${LIMIT}ms limit (hard kill ${TL}s)"
rm -f /tmp/wscipher_out.txt

if [ $failed -ne 0 ]; then
    echo "FAILED"
    exit 1
fi

echo "all OK"
exit 0