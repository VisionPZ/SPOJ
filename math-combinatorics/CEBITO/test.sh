#!/bin/sh
set -u
NIM=${NIM:-nim}
CXX=${CXX:-g++}
CC=${CC:-gcc}
PY=${PY:-python3}
SAFETY=${SAFETY:-60}
REQUIRE_MANIFEST=${REQUIRE_MANIFEST:-1}
REQUIRE_EXTENDED=${REQUIRE_EXTENDED:-1}
cd "$(dirname "$0")"
LIMIT=10000
TL=$(( (LIMIT + 999) / 1000 + 1 ))
command -v timeout >/dev/null || { echo 'timeout command missing, refusing to run unbounded'; exit 1; }
guard() { timeout -k 1 "${TL}s" "$@"; }
rm -rf build .nimcache got_*.txt
mkdir -p build
[ -f gen.py ] || { echo 'gen.py missing'; exit 1; }
timeout 600s python3 gen.py >/dev/null || { echo 'gen.py failed or ran over 600 s'; exit 1; }
ROOT=$(cd "$(dirname "$0")" && pwd)
while [ "$ROOT" != "/" ] && [ ! -d "$ROOT/skills/spoj" ] && [ ! -f "$ROOT/bin/hardcase_audit.py" ]; do ROOT=$(dirname "$ROOT"); done
AUDIT="$ROOT/skills/spoj/tools/hardcase_audit.py"
[ -f "$AUDIT" ] || AUDIT="$ROOT/bin/hardcase_audit.py"
if [ "$REQUIRE_MANIFEST" = 1 ] && [ -f "$AUDIT" ]; then
  if [ "$REQUIRE_EXTENDED" = 1 ]; then
    python3 "$AUDIT" . --require-extended --min-classes 20 --min-cases 60 --min-seeds 32 || { echo 'manifest audit failed'; exit 1; }
  else
    python3 "$AUDIT" . || { echo 'manifest audit failed'; exit 1; }
  fi
fi
if [ -f solution.nim ]; then
  "$NIM" c --version 2>&1 | head -1
  timeout 600s "$NIM" c --nimcache:.nimcache --out:build/solution solution.nim || exit 1
  CMD="build/solution"
elif [ -f solution.cpp ]; then
  "$CXX" --version 2>&1 | head -1
  timeout 600s "$CXX" -O2 -std=c++17 -o build/solution solution.cpp || exit 1
  CMD="build/solution"
elif [ -f solution.py ]; then
  "$PY" --version 2>&1 | head -1
  CMD="$PY solution.py"
else
  echo 'no solution.nim, solution.cpp or solution.py'
  exit 1
fi
fail=0
slow_ms=0
slow_name=""
run() {
  name=$1
  exact=$2
  t0=$(date +%s%N)
  guard $CMD < "in/$name.txt" > "got_$name.txt" 2>/dev/null
  code=$?
  t1=$(date +%s%N)
  case_ms=$(( (t1 - t0) / 1000000 ))
  if [ "$case_ms" -gt "$slow_ms" ]; then
    slow_ms=$case_ms
    slow_name=$name
  fi
  if [ "$code" -ge 124 ]; then
    echo "TIMEOUT $name killed at ${TL}s wall (judge ${LIMIT} ms)"
    rm -f "got_$name.txt"; fail=1; return
  fi
  if [ "$code" -ne 0 ]; then
    echo "FAIL $name exit $code"
    rm -f "got_$name.txt"; fail=1; return
  fi
  if [ "$exact" = 1 ]; then
    vmsg=$(python3 gen.py --verify-exact "in/$name.txt" "got_$name.txt" 2>&1)
    vrc=$?
  else
    vmsg=$(python3 gen.py --verify "in/$name.txt" "got_$name.txt" 2>&1)
    vrc=$?
  fi
  if [ "$vrc" -ne 0 ]; then
    echo "FAIL $name $vmsg"
    rm -f "got_$name.txt"; fail=1; return
  fi
  last_vmsg=$vmsg
  if [ "$name" = "$sample" ]; then
    guard $CMD < "in/$name.txt" > "got_${name}_det.txt" 2>/dev/null
    if ! cmp -s "got_$name.txt" "got_${name}_det.txt"; then
      echo "FAIL $name nondeterministic"
      rm -f "got_$name.txt" "got_${name}_det.txt"; fail=1; return
    fi
    rm -f "got_${name}_det.txt"
  fi
  rm -f "got_$name.txt"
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
last_vmsg=""
run "$sample" 1
[ "$fail" -eq 0 ] || { echo "sample failed"; exit 1; }
echo "sample OK $last_vmsg"
for f in in/*.txt; do
  name=$(basename "$f" .txt)
  [ "$name" = "$sample" ] && continue
  cls=$(printf '%s' "$name" | cut -d_ -f1)
  exact=0
  case "$name" in
    02_tiny_*|07_exhaustive_*) exact=1 ;;
  esac
  run "$name" "$exact"
  bytes=$(wc -c < "out/$name.out")
  [ "$fail" -eq 0 ] && echo "$cls $name OK ${case_ms}ms ${bytes}b $last_vmsg"
done
echo "slowest case $slow_name ${slow_ms} ms / $LIMIT ms limit (safety ${SAFETY}%)"
[ "$fail" -eq 0 ] || exit 1
det1="/tmp/CEBITO_det1.txt"
det2="/tmp/CEBITO_det2.txt"
guard $CMD < "in/${slow_name}.txt" > "$det1" && guard $CMD < "in/${slow_name}.txt" > "$det2" && cmp -s "$det1" "$det2" || { echo "determinism check failed on $slow_name"; exit 1; }
echo "determinism OK $slow_name"
base_t=$(python3 gen.py --verify "in/20_heuristic_trap_alt_weighted_path_1000.txt" "out/20_heuristic_trap_alt_weighted_path_1000.out" | awk '{for(i=1;i<=NF;i++) if($i~/^T=/) {sub("T=","",$i); print $i}}')
guard $CMD < "in/20_heuristic_trap_alt_weighted_path_1000.txt" > "/tmp/CEBITO_trap.txt"
sol_t=$(python3 gen.py --verify "in/20_heuristic_trap_alt_weighted_path_1000.txt" "/tmp/CEBITO_trap.txt" | awk '{for(i=1;i<=NF;i++) if($i~/^T=/) {sub("T=","",$i); print $i}}')
[ "$sol_t" -lt "$base_t" ] || { echo "FAIL heuristic trap solver T=$sol_t did not beat baseline T=$base_t"; exit 1; }
echo "baseline check OK alt_weighted_path_1000 solver T=$sol_t < baseline T=$base_t"
msg=$(best "in/${slow_name}.txt" "/tmp/CEBITO_gate.txt"); stat=$?
ms=$(printf '%s' "$msg" | awk '{print $1}')
echo "time gate $msg / $LIMIT ms limit (safety ${SAFETY}%)"
[ "$stat" -eq 0 ] || exit 1
[ $(( ms * 100 )) -ge $(( LIMIT * SAFETY )) ] && { echo "time gate is over the safety margin"; exit 1; }
outgate=$(ls -S out/*.out | head -1)
outname=$(basename "$outgate" .out)
msg=$(best "in/${outname}.txt" "/tmp/CEBITO_iogate.txt"); stat=$?
echo "output gate $msg written / $LIMIT ms limit (hard kill ${TL}s)"
[ "$stat" -eq 0 ] || exit 1
for stress in /tmp/CEBITO_big.txt /tmp/CEBITO_io_big.txt /tmp/CEBITO_io_parse.txt; do
  [ -f "$stress" ] || continue
  msg=$(best "$stress" "/tmp/CEBITO_stress.txt"); stat=$?
  echo "stress $stress $msg / $LIMIT ms limit"
  [ "$stat" -eq 0 ] || exit 1
done
[ "$fail" -eq 0 ] || exit 1
echo "generalized OK"
exit 0
