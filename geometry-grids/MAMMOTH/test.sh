#!/bin/sh
set -u
CXX=${CXX:-g++}
PY=${PY:-python3}
SAFETY=${SAFETY:-60}
REQUIRE_MANIFEST=${REQUIRE_MANIFEST:-1}
REQUIRE_EXTENDED=${REQUIRE_EXTENDED:-1}
cd "$(dirname "$0")"
LIMIT=4715
TL=$(( (LIMIT + 999) / 1000 + 1 ))
command -v timeout >/dev/null || { echo 'timeout command missing, refusing to run unbounded'; exit 1; }
guard() { timeout -k 1 "${TL}s" "$@"; }
rm -rf build .nimcache got_*.txt
mkdir -p build
[ -f gen.py ] || { echo 'gen.py missing'; exit 1; }
timeout 600s "$PY" gen.py >/dev/null || { echo 'gen.py failed or ran over 600 s'; exit 1; }
ROOT=$(cd "$(dirname "$0")" && pwd)
while [ "$ROOT" != "/" ] && [ ! -d "$ROOT/skills/spoj" ] && [ ! -f "$ROOT/bin/hardcase_audit.py" ]; do ROOT=$(dirname "$ROOT"); done
AUDIT="$ROOT/skills/spoj/tools/hardcase_audit.py"
[ -f "$AUDIT" ] || AUDIT="$ROOT/bin/hardcase_audit.py"
if [ "$REQUIRE_MANIFEST" = 1 ] && [ -f "$AUDIT" ]; then
  if [ "$REQUIRE_EXTENDED" = 1 ]; then
    "$PY" "$AUDIT" . --require-extended --min-classes 20 --min-cases 60 --min-seeds 32 || { echo 'manifest audit failed'; exit 1; }
  else
    "$PY" "$AUDIT" . || { echo 'manifest audit failed'; exit 1; }
  fi
fi
"$CXX" --version 2>&1 | head -1
timeout 600s "$CXX" -O2 -std=c++98 -Wall -Wextra -o build/solution_c98 solution.cpp || exit 1
timeout 600s "$CXX" -O2 -std=c++17 -Wall -Wextra -o build/solution solution.cpp || exit 1
CMD="build/solution"
fail=0
slow_ms=0
slow_name=""
total_ref=0
total_got=0
verify_case() {
  "$PY" - "$1" "$2" "$3" <<'PY'
import sys
import gen
inp = open(sys.argv[1], "r", encoding="utf-8").read()
ref = open(sys.argv[2], "r", encoding="utf-8").read()
got = open(sys.argv[3], "r", encoding="utf-8").read()
ok_r, msg_r, sc_r, fl_r = gen.verify_certificate(inp, ref)
if not ok_r:
    print(f"REF_INVALID {msg_r}")
    sys.exit(2)
ok_g, msg_g, sc_g, fl_g = gen.verify_certificate(inp, got)
if not ok_g:
    print(f"GOT_INVALID {msg_g}")
    sys.exit(3)
for idx, (fr, fg) in enumerate(zip(fl_r, fl_g), start=1):
    if fr and not fg:
        print(f"REGRESSION case {idx}")
        sys.exit(4)
print(f"{sc_r} {sc_g}")
PY
}
run() {
  t0=$(date +%s%N)
  guard $CMD < "in/$1.txt" > "got_$1.txt" 2>/dev/null
  code=$?
  t1=$(date +%s%N)
  case_ms=$(( (t1 - t0) / 1000000 ))
  if [ "$case_ms" -gt "$slow_ms" ]; then
    slow_ms=$case_ms
    slow_name=$1
  fi
  if [ "$code" -ge 124 ]; then
    echo "TIMEOUT $1 killed at ${TL}s wall (judge ${LIMIT} ms)"
    rm -f "got_$1.txt"; fail=1; return
  fi
  if [ "$code" -ne 0 ]; then
    echo "FAIL $1 exit=$code"
    rm -f "got_$1.txt"; fail=1; return
  fi
  vmsg=$(verify_case "in/$1.txt" "out/$1.out" "got_$1.txt")
  vcode=$?
  if [ "$vcode" -ne 0 ]; then
    echo "FAIL $1 $vmsg"
    rm -f "got_$1.txt"; fail=1; return
  fi
  sc_r=$(printf '%s' "$vmsg" | awk '{print $1}')
  sc_g=$(printf '%s' "$vmsg" | awk '{print $2}')
  total_ref=$((total_ref + sc_r))
  total_got=$((total_got + sc_g))
  rm -f "got_$1.txt"
}
best() {
  w=99999999; b=0; k=1; to=0
  while [ $k -le 3 ]; do
    t0=$(date +%s%N)
    guard $CMD < "$1" > "$2"; code=$?
    t1=$(date +%s%N)
    ms=$(( (t1 - t0) / 1000000 )); [ "$ms" -lt "$w" ] && w=$ms
    b=$(wc -c < "$2"); [ "$code" -ge 124 ] && to=1
    k=$((k + 1))
  done
  [ "$to" -eq 0 ] || { echo "TIMEOUT killed at ${TL}s wall"; return 124; }
  printf "%s ms %s bytes\n" "$w" "$b"
}
sample=$(basename "$(ls -S in/01_sample*.txt | head -1)" .txt)
run "$sample"
[ "$fail" -eq 0 ] || { echo "sample failed"; exit 1; }
echo "sample OK"
for f in in/*.txt; do
  name=$(basename "$f" .txt)
  [ "$name" = "$sample" ] && continue
  cls=$(printf '%s' "$name" | cut -d_ -f1)
  run "$name"
  bytes=$(wc -c < "out/$name.out")
  [ "$fail" -eq 0 ] && echo "$cls $name OK ${case_ms}ms ${bytes}b"
done
for dcase in "$sample" "13_long_run_t40_hard_mix"; do
  [ -f "in/$dcase.txt" ] || continue
  guard $CMD < "in/$dcase.txt" > "got_det1.txt" || { echo "FAIL determinism $dcase"; fail=1; }
  guard $CMD < "in/$dcase.txt" > "got_det2.txt" || { echo "FAIL determinism $dcase"; fail=1; }
  cmp -s got_det1.txt got_det2.txt || { echo "FAIL non-deterministic $dcase"; fail=1; }
  rm -f got_det1.txt got_det2.txt
done
echo "score ref=$total_ref got=$total_got"
echo "slowest case $slow_name ${slow_ms} ms / $LIMIT ms limit (safety ${SAFETY}%)"
[ "$fail" -eq 0 ] || exit 1
msg=$(best "in/${slow_name}.txt" "/tmp/$(basename "$(pwd)")_gate.txt"); stat=$?
ms=$(printf '%s' "$msg" | awk '{print $1}')
echo "time gate $msg / $LIMIT ms limit (safety ${SAFETY}%)"
[ "$stat" -eq 0 ] || exit 1
[ $(( ms * 100 )) -ge $(( LIMIT * SAFETY )) ] && { echo "time gate is over the safety margin"; exit 1; }
outgate=$(ls -S out/*.out | head -1)
outname=$(basename "$outgate" .out)
msg=$(best "in/${outname}.txt" "/tmp/$(basename "$(pwd)")_iogate.txt"); stat=$?
echo "output gate $msg written / $LIMIT ms limit (hard kill ${TL}s)"
[ "$stat" -eq 0 ] || exit 1
for stress in /tmp/$(basename "$(pwd)")_big.txt /tmp/$(basename "$(pwd)")_io_big.txt /tmp/$(basename "$(pwd)")_io_parse.txt; do
  [ -f "$stress" ] || continue
  msg=$(best "$stress" "/tmp/$(basename "$(pwd)")_stress.txt"); stat=$?
  echo "stress $stress $msg / $LIMIT ms limit"
  [ "$stat" -eq 0 ] || exit 1
done
[ "$fail" -eq 0 ] || exit 1
echo "generalized OK"
exit 0
