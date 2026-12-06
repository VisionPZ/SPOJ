#!/bin/sh
set -u
if [ -z "${NIM:-}" ]; then
  if command -v nim >/dev/null 2>&1; then
    NIM=nim
  elif [ -x "$HOME/.choosenim/toolchains/nim-0.19.4/bin/nim" ]; then
    NIM="$HOME/.choosenim/toolchains/nim-0.19.4/bin/nim"
  elif [ -x "$HOME/.nimble/bin/nim" ]; then
    NIM="$HOME/.nimble/bin/nim"
  else
    NIM=nim
  fi
fi
cd "$(dirname "$0")"
LIMIT=1000
TL=$(( (LIMIT + 999) / 1000 + 1 ))
command -v timeout >/dev/null || { echo 'timeout command missing, refusing to run unbounded'; exit 1; }
guard() { timeout -k 1 "${TL}s" "$@"; }
rm -rf build .nimcache got_*.txt
"$NIM" c --version 2>&1 | head -1
timeout 600s "$NIM" c -d:release --nimcache:.nimcache --out:build/solution solution.nim || exit 1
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
  if cmp -s "out/$1.out" "got_$1.txt"; then
    rm -f "got_$1.txt"
  else
    echo "FAIL $1"; rm -f "got_$1.txt"; fail=1
  fi
}
best() {
  w=99999999; b=0; k=1; to=0
  while [ $k -le 3 ]; do
    t0=$(date +%s%N)
    guard build/solution < "$1" > "$2"; code=$?
    t1=$(date +%s%N)
    ms=$(( (t1 - t0) / 1000000 )); [ "$ms" -lt "$w" ] && w=$ms
    b=$(wc -c < "$2"); [ "$code" -ge 124 ] && to=1
    k=$((k + 1))
  done
  [ "$to" -eq 0 ] || { echo "TIMEOUT killed at ${TL}s wall"; return 124; }
  printf "%s ms %s bytes\n" "$w" "$b"
}
run 1_sample
[ "$fail" -eq 0 ] || { echo "sample failed"; exit 1; }
echo "sample OK"
worst=0
for f in in/*.txt; do
  name=$(basename "$f" .txt); [ "$name" = "1_sample" ] && continue
  t0=$(date +%s%N); run "$name"; t1=$(date +%s%N)
  ms=$(( (t1 - t0) / 1000000 )); [ "$ms" -gt "$worst" ] && worst=$ms
done
echo "worst case $worst ms / $LIMIT ms limit"
[ "$fail" -eq 0 ] || exit 1
[ "$worst" -ge "$LIMIT" ] && { echo "too slow"; exit 1; }
code=$(basename "$(pwd)")
gate=$(ls -S in/*.txt | head -1)
msg=$(best "$gate" "/tmp/${code}_gate.txt"); stat=$?
echo "output gate $msg / $LIMIT ms limit (hard kill ${TL}s)"
[ "$stat" -eq 0 ] || exit 1
for stress in /tmp/${code}_big.txt /tmp/${code}_io_big.txt /tmp/${code}_io_parse.txt; do
  [ -f "$stress" ] || continue
  msg=$(best "$stress" "/tmp/${code}_stress.txt"); stat=$?
  echo "stress $stress $msg / $LIMIT ms limit"
  [ "$stat" -eq 0 ] || exit 1
done
rm -f "/tmp/${code}_gate.txt" "/tmp/${code}_stress.txt"
[ "$fail" -eq 0 ] || exit 1
echo "generalized OK"
exit 0
