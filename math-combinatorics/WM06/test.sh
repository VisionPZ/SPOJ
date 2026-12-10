#!/bin/sh
set -u
CXX=${CXX:-g++}
PY=${PY:-python3}
SAFETY=${SAFETY:-60}
REQUIRE_MANIFEST=${REQUIRE_MANIFEST:-1}
REQUIRE_EXTENDED=${REQUIRE_EXTENDED:-1}
cd "$(dirname "$0")"
LIMIT=8000
TL=$(( (LIMIT + 999) / 1000 + 1 ))
command -v timeout >/dev/null || { echo 'timeout command missing, refusing to run unbounded'; exit 1; }
guard() { timeout -k 1 "${TL}s" "$@"; }
rm -rf build got_*.txt
mkdir -p build
[ -f gen.py ] || { echo 'gen.py missing'; exit 1; }
timeout 600s $PY gen.py >/dev/null || { echo 'gen.py failed or ran over 600 s'; exit 1; }
ROOT=$(cd "$(dirname "$0")" && pwd)
while [ "$ROOT" != "/" ] && [ ! -d "$ROOT/skills/spoj" ] && [ ! -f "$ROOT/bin/hardcase_audit.py" ]; do ROOT=$(dirname "$ROOT"); done
AUDIT="$ROOT/skills/spoj/tools/hardcase_audit.py"
[ -f "$AUDIT" ] || AUDIT="$ROOT/bin/hardcase_audit.py"
if [ "$REQUIRE_MANIFEST" = 1 ] && [ -f "$AUDIT" ]; then
  if [ "$REQUIRE_EXTENDED" = 1 ]; then
    $PY "$AUDIT" . --require-extended --min-classes 20 --min-cases 60 --min-seeds 32 || { echo 'manifest audit failed'; exit 1; }
  else
    $PY "$AUDIT" . || { echo 'manifest audit failed'; exit 1; }
  fi
fi
$CXX --version 2>&1 | head -1
timeout 600s $CXX -O2 -std=c++17 -o build/solution solution.cpp || exit 1
CMD="build/solution"
fail=0
slow_ms=0
slow_name=""
run() {
  name=$1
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
    echo "ERROR $name exit $code"
    rm -f "got_$name.txt"; fail=1; return
  fi
  if $PY gen.py --verify "in/$name.txt" "got_$name.txt" > "build/$name.log" 2>&1; then
    rm -f "got_$name.txt"
  else
    echo "FAIL $name"
    cat "build/$name.log"
    rm -f "got_$name.txt"; fail=1
  fi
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
bytes=$(wc -c < "/tmp/$(basename "$(pwd)")_iogate.txt")
echo "output gate $msg written / $LIMIT ms limit (hard kill ${TL}s)"
[ "$stat" -eq 0 ] || exit 1
[ -f "/tmp/$(basename "$(pwd)")_big.txt" ] || $PY - "$(basename "$(pwd)")" <<'EOF'
import random
import sys

name = sys.argv[1]
rng = random.Random(424242)
n = 2199
values = list(range(1, n + 1))
rng.shuffle(values)
init = [v if rng.random() < 0.5 else -v for v in values]
rng.shuffle(values)
target = [v if rng.random() < 0.5 else -v for v in values]
with open(f"/tmp/{name}_big.txt", "w") as handle:
    handle.write(f"{n}\n")
    handle.write(" ".join(str(v) for v in init) + "\n")
    handle.write(" ".join(str(v) for v in target) + "\n")
    handle.write("0\n")
EOF
for stress in /tmp/$(basename "$(pwd)")_big.txt; do
  [ -f "$stress" ] || continue
  msg=$(best "$stress" "/tmp/$(basename "$(pwd)")_stress.txt"); stat=$?
  echo "stress $stress $msg / $LIMIT ms limit"
  [ "$stat" -eq 0 ] || exit 1
  ms=$(printf '%s' "$msg" | awk '{print $1}')
  [ $(( ms * 100 )) -ge $(( LIMIT * SAFETY )) ] && { echo "stress gate is over the safety margin"; exit 1; }
done
[ "$fail" -eq 0 ] || exit 1
echo "generalized OK"
exit 0
