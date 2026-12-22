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
LIMIT=20000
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
elif [ -f solution.cc ] || [ -f solution.cxx ]; then
  SRC=$(ls solution.cc solution.cxx 2>/dev/null | head -1)
  "$CXX" --version 2>&1 | head -1
  timeout 600s "$CXX" -O2 -std=c++17 -o build/solution "$SRC" || exit 1
  CMD="build/solution"
elif [ -f solution.c ]; then
  "$CC" --version 2>&1 | head -1
  timeout 600s "$CC" -O2 -o build/solution solution.c || exit 1
  CMD="build/solution"
elif [ -f solution.py ]; then
  "$PY" --version 2>&1 | head -1
  CMD="$PY solution.py"
else
  echo 'no solution.nim, solution.cpp, solution.c or solution.py'
  exit 1
fi
fail=0
slow_ms=0
slow_name=""
run_case() {
  name=$1
  mode=${2:-adversarial}
  msg=$(python3 gen.py --judge "$CMD" --input "in/$name.txt" --expected "out/$name.out" --mode "$mode" --timeout 60 2>&1)
  code=$?
  if [ "$code" -ne 0 ]; then
    echo "FAIL $name ($mode): $msg"
    fail=1
    return
  fi
  ms=$(printf '%s' "$msg" | sed -n 's/.*ms=\([0-9]*\).*/\1/p')
  [ -n "$ms" ] || ms=0
  if [ "$ms" -gt "$slow_ms" ]; then
    slow_ms=$ms
    slow_name=$name
  fi
  cls=$(printf '%s' "$name" | cut -d_ -f1)
  echo "$cls $name $msg"
}
sample=$(basename "$(ls -S in/01_sample*.txt | head -1)" .txt)
run_case "$sample" adversarial
[ "$fail" -eq 0 ] || { echo "sample failed"; exit 1; }
echo "sample OK"
for f in in/*.txt; do
  name=$(basename "$f" .txt)
  [ "$name" = "$sample" ] && continue
  run_case "$name" adversarial
done
for mode in tie_no always_yes always_no random; do
  run_case "$sample" "$mode"
  run_case "20_heuristic_trap_refinement_and_top3" "$mode"
done
echo "slowest case $slow_name ${slow_ms} ms / $LIMIT ms limit (safety ${SAFETY}%)"
[ "$fail" -eq 0 ] || exit 1
gate_ms=99999999
k=1
while [ "$k" -le 3 ]; do
  msg=$(python3 gen.py --judge "$CMD" --input "in/${slow_name}.txt" --expected "out/${slow_name}.out" --mode adversarial --timeout 60 2>&1) || { echo "FAIL gate $slow_name: $msg"; exit 1; }
  ms=$(printf '%s' "$msg" | sed -n 's/.*ms=\([0-9]*\).*/\1/p')
  [ -n "$ms" ] || ms=0
  [ "$ms" -lt "$gate_ms" ] && gate_ms=$ms
  k=$((k + 1))
done
echo "time gate ${gate_ms} ms / $LIMIT ms limit (safety ${SAFETY}%)"
[ $(( gate_ms * 100 )) -ge $(( LIMIT * SAFETY )) ] && { echo "time gate is over the safety margin"; exit 1; }
echo "generalized OK"
exit 0
