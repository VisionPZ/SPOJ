#!/bin/sh
set -u
CXX=${CXX:-g++}
cd "$(dirname "$0")"
LIMIT=3000
TL=$(( (LIMIT + 999) / 1000 + 1 ))
guard() { timeout -k 1 "${TL}s" "$@"; }
rm -rf build got_*.txt
"$CXX" --version 2>&1 | head -1
mkdir -p build
timeout 600s "$CXX" -O2 -std=c++14 -o build/solution solution.cpp || exit 1
timeout 300s python3 gen.py >/dev/null || exit 1
fail=0
run() {
  guard build/solution < "in/$1.txt" > "got_$1.txt" 2>/dev/null
  code=$?
  if [ "$code" -ge 124 ]; then echo "TIMEOUT $1"; rm -f "got_$1.txt"; fail=1; return; fi
  if cmp -s "out/$1.out" "got_$1.txt"; then rm -f "got_$1.txt"; else echo "FAIL $1"; rm -f "got_$1.txt"; fail=1; fi
}
run 1_sample
[ "$fail" -eq 0 ] || exit 1
echo "sample OK"
worst=0
for f in in/*.txt; do
  name=$(basename "$f" .txt); [ "$name" = "1_sample" ] && continue
  t0=$(date +%s%N); run "$name"; t1=$(date +%s%N)
  ms=$(( (t1 - t0) / 1000000 )); [ "$ms" -gt "$worst" ] && worst=$ms
done
echo "worst case $worst ms / $LIMIT ms limit"
[ "$fail" -eq 0 ] || exit 1
echo "generalized OK"
exit 0
