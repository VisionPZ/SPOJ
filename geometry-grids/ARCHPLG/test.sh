#!/bin/bash
set -e
TIMELIMIT=40000
TL=$(( (TIMELIMIT + 999) / 1000 + 1 ))
CC=g++
CFLAGS="-O2 -std=c++17"
SRC=solution.cpp
BIN=build/sol

guard() {
  timeout -k 1 "${TL}s" "$@"
}

best() {
  local best_t=999999
  for r in 1 2 3; do
    local t0 t1
    t0=$(date +%s%N)
    guard "$@" > /dev/null 2>&1
    local rc=$?
    t1=$(date +%s%N)
    if [ $rc -ge 124 ]; then
      echo "TIMEOUT killed at ${TL}s wall (judge $TIMELIMIT ms)"
      return 124
    fi
    local elapsed=$(( (t1 - t0) / 1000000 ))
    [ $elapsed -lt $best_t ] && best_t=$elapsed
  done
  echo "$best_t"
}

echo "=== ARCHPLG test ==="

echo "compiler: $($CC --version | head -1)"

echo ""
echo "--- compile ---"
guard time -p $CC $CFLAGS -o $BIN $SRC
echo "compile OK"

echo ""
echo "--- gen tests ---"
guard python3 gen.py
echo "gen.py OK"

echo ""
echo "--- run tests ---"
all_pass=1
for inp in in/*.txt; do
  base=$(basename "$inp" .txt)
  out_file=out/"$base".out
  [ -f "$out_file" ] || continue
  if guard $BIN < "$inp" | diff - "$out_file" > /dev/null 2>&1; then
    echo "  $base OK"
  else
    echo "  $base FAIL"
    all_pass=0
  fi
done

echo ""
echo "--- time gate (worst case) ---"
biggest=""
biggest_size=0
for inp in in/*.txt; do
  sz=$(wc -c < "$inp")
  [ $sz -gt $biggest_size ] && biggest_size=$sz && biggest=$inp
done
if [ -n "$biggest" ]; then
  bt=$(best $BIN < "$biggest")
  echo "worst case $(basename $biggest) $bt ms / ${TIMELIMIT}ms limit (hard kill ${TL}s)"
fi

echo ""
echo "--- output gate ---"
if [ -n "$biggest" ]; then
  t0=$(date +%s%N)
  guard $BIN < "$biggest" > /tmp/archplg_gate_out.txt
  rc=$?
  t1=$(date +%s%N)
  elapsed=$(( (t1 - t0) / 1000000 ))
  bytes=$(wc -c < /tmp/archplg_gate_out.txt)
  echo "output gate ${elapsed}ms ${bytes} bytes / ${TIMELIMIT}ms limit (hard kill ${TL}s)"
fi

echo ""
if [ $all_pass -eq 1 ]; then
  echo "all tests OK"
  exit 0
else
  echo "some tests FAIL"
  exit 1
fi