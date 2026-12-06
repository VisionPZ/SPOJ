#!/bin/sh
set -u
CXX=${CXX:-g++}
cd "$(dirname "$0")"
LIMIT=1000
TL=$(( (LIMIT + 999) / 1000 + 1 ))
command -v timeout >/dev/null || { echo 'timeout command missing, refusing to run unbounded'; exit 1; }
guard() { timeout -k 1 "${TL}s" "$@"; }
rm -rf build got_*.txt
mkdir -p build
"$CXX" --version 2>&1 | head -1
timeout 600s "$CXX" -O2 -std=c++14 -o build/solution solution.cpp || exit 1
[ -f gen.py ] || { echo 'gen.py missing'; exit 1; }
timeout 300s python3 gen.py >/dev/null || { echo 'gen.py failed or ran over 300 s'; exit 1; }
fail=0
run() {
  guard build/solution < "in/$1.txt" > "got_$1.txt" 2>/dev/null
  code=$?
  if [ "$code" -ge 124 ]; then
    echo "TIMEOUT $1 killed at ${TL}s wall (judge ${LIMIT} ms)"
    rm -f "got_$1.txt"; fail=1; return
  fi
  if python3 check.py "in/$1.txt" "got_$1.txt"; then
    rm -f "got_$1.txt"
  else
    echo "FAIL $1"; rm -f "got_$1.txt"; fail=1
  fi
}
best() {
  best_ms=99999999; best_bytes=0; attempt=1; timed_out=0
  while [ "$attempt" -le 3 ]; do
    start_ns=$(date +%s%N)
    guard build/solution < "$1" > "$2"; code=$?
    end_ns=$(date +%s%N)
    elapsed_ms=$(( (end_ns - start_ns) / 1000000 ))
    [ "$elapsed_ms" -lt "$best_ms" ] && best_ms=$elapsed_ms
    best_bytes=$(wc -c < "$2")
    [ "$code" -ge 124 ] && timed_out=1
    attempt=$((attempt + 1))
  done
  [ "$timed_out" -eq 0 ] || { echo "TIMEOUT killed at ${TL}s wall (judge ${LIMIT} ms)"; return 124; }
  printf "%s ms %s bytes" "$best_ms" "$best_bytes"
}
run 1_sample
[ "$fail" -eq 0 ] || { echo "sample failed"; exit 1; }
echo "sample OK"
worst=0
for f in in/*.txt; do
  name=$(basename "$f" .txt); [ "$name" = "1_sample" ] && continue
  start_ns=$(date +%s%N); run "$name"; end_ns=$(date +%s%N)
  ms=$(( (end_ns - start_ns) / 1000000 )); [ "$ms" -gt "$worst" ] && worst=$ms
done
echo "worst case $worst ms / $LIMIT ms limit"
[ "$fail" -eq 0 ] || exit 1
[ "$worst" -ge "$LIMIT" ] && { echo "too slow"; exit 1; }
code=$(basename "$(pwd)")
time_msg=$(best in/4_random.txt "/tmp/${code}_time.txt"); time_status=$?
[ "$time_status" -eq 0 ] || { echo "time gate TIMEOUT killed at ${TL}s wall (judge ${LIMIT} ms)"; exit 1; }
time_ms=$(printf '%s' "$time_msg" | cut -d' ' -f1)
[ "$time_ms" -lt "$LIMIT" ] || { echo "time gate FAIL ${time_msg} / ${LIMIT} ms limit"; exit 1; }
echo "time gate ${time_msg} / ${LIMIT} ms limit (hard kill ${TL}s)"
output_msg=$(best in/5_io.txt "/tmp/${code}_gate.txt"); output_status=$?
[ "$output_status" -eq 0 ] || { echo "output gate TIMEOUT killed at ${TL}s wall (judge ${LIMIT} ms)"; exit 1; }
python3 check.py in/5_io.txt "/tmp/${code}_gate.txt" || { echo "output gate FAIL"; exit 1; }
output_ms=$(printf '%s' "$output_msg" | cut -d' ' -f1)
[ "$output_ms" -lt "$LIMIT" ] || { echo "output gate FAIL ${output_msg} / ${LIMIT} ms limit"; exit 1; }
echo "output gate ${output_msg} / ${LIMIT} ms limit (hard kill ${TL}s)"
echo "generalized OK"
exit 0
