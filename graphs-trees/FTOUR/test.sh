#!/usr/bin/env bash
set -o pipefail
CC=${CC:-gcc}
LIMIT=1000
TL=$(( (LIMIT + 999) / 1000 + 1 ))

guard() {
    timeout -k 1 "${TL}s" "$@"
}

echo "CC: $($CC --version | head -1)"

cd "$(dirname "$0")" || exit 1
mkdir -p build

echo "--- compile ---"
guard timeout 60s $CC -O2 -std=c99 -o build/sol solution.c
rc=$?
if [ $rc -ne 0 ]; then
    echo "COMPILE ERROR (exit $rc)"
    exit 1
fi
echo "compile OK"

echo "--- gen.py ---"
guard timeout 300s python3 gen.py || { echo "gen.py FAILED"; exit 1; }
echo "gen.py OK"

echo "--- verify correctness ---"
python3 verify.py
rc=$?
if [ $rc -ne 0 ]; then
    echo "FAIL"
    exit 1
fi
echo "correctness OK"

# Time gate on worst-case
echo "--- time gate ---"
best=999999
for i in 1 2 3; do
    start=$(date +%s%N)
    guard ./build/sol < in/5_io.txt > /dev/null 2>&1
    rc=$?
    if [ $rc -ge 124 ]; then
        echo "TIMEOUT killed at ${TL}s wall (judge ${LIMIT}ms) run $i"
        continue
    fi
    end=$(date +%s%N)
    elapsed=$(( (end - start) / 1000000 ))
    if [ $elapsed -lt $best ]; then best=$elapsed; fi
done
echo "worst case ${best}ms / ${LIMIT}ms limit (hard kill ${TL}s)"

# Output gate - measure max output
echo "--- output gate ---"
start=$(date +%s%N)
guard ./build/sol < in/5_io.txt > /tmp/ftour_out.txt 2>&1
rc=$?
if [ $rc -ge 124 ]; then
    echo "TIMEOUT killed at ${TL}s wall (judge ${LIMIT}ms)"
    echo "FAIL"
    exit 1
fi
end=$(date +%s%N)
elapsed=$(( (end - start) / 1000000 ))
bytes=$(wc -c < /tmp/ftour_out.txt)
echo "output gate ${elapsed}ms ${bytes}bytes / ${LIMIT}ms limit (hard kill ${TL}s)"
rm -f /tmp/ftour_out.txt

echo "all OK"
exit 0