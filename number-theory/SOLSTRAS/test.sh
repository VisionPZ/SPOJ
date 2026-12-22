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
LIMIT=1000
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
run_case() {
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
    echo "CRASH $1 exit=$code"
    rm -f "got_$1.txt"; fail=1; return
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
sample=$(basename "$(ls in/01_sample*.txt | head -1)" .txt)
run_case "$sample"
[ "$fail" -eq 0 ] || { echo "sample failed"; exit 1; }
echo "sample OK"
for f in in/*.txt; do
  name=$(basename "$f" .txt)
  [ "$name" = "$sample" ] && continue
  run_case "$name"
done
[ "$fail" -eq 0 ] || exit 1
"$PY" - <<'PY' || fail=1
import math
import pathlib
import sys
sys.path.insert(0, ".")
import gen

ok, ex_score, ex_detail, ex_msg = gen.verify_certificate("", "0\n0\n561\n")
assert ok and abs(ex_score - 3.0 / math.log10(561)) < 1e-9, f"example mismatch: {ok} {ex_score} {ex_msg}"

in_dir = pathlib.Path("in")
out_dir = pathlib.Path("out")
first_out = None
first_score = 0.0
first_detail = {}
base_score = 0.0
checked_base = False
for ip in sorted(in_dir.glob("*.txt")):
    name = ip.stem
    gp = pathlib.Path(f"got_{name}.txt")
    bp = out_dir / f"{name}.out"
    inp = ip.read_text(encoding="utf-8")
    got = gp.read_text(encoding="utf-8")
    base = bp.read_text(encoding="utf-8")
    if not checked_base:
        bok, base_score, _, bmsg = gen.verify_certificate(inp, base, require_full_lines=True)
        if not bok:
            print(f"INVALID_BASE {name}: {bmsg}")
            sys.exit(1)
        checked_base = True
    if first_out is None:
        ok, first_score, first_detail, msg = gen.verify_certificate(inp, got, require_full_lines=True)
        if not ok:
            print(f"INVALID {name}: {msg}")
            sys.exit(1)
        if first_score + 1e-9 < base_score:
            print(f"WORSE {name}: got={first_score:.3f} < base={base_score:.3f}")
            sys.exit(1)
        if first_detail["nonzero_lines"] != 168:
            print(f"MISSING_PRIMES {name}: {first_detail['nonzero_lines']} != 168")
            sys.exit(1)
        first_out = got
    elif got != first_out:
        print(f"INCONSISTENT {name}: output depends on ignored stdin")
        sys.exit(1)
print(f"certificates OK nonzero=168 max_digits={first_detail['max_digits']} score={first_score:.3f} base={base_score:.3f}")
PY
[ "$fail" -eq 0 ] || { rm -f got_*.txt; exit 1; }
for det in "$sample" "08_max_input_ignored_4096" "06_random_s00"; do
  [ -f "in/${det}.txt" ] || continue
  guard $CMD < "in/${det}.txt" > "/tmp/SOLSTRAS_det_${det}.txt" 2>/dev/null || { echo "DET RUN FAIL $det"; fail=1; }
  if ! cmp -s "got_${det}.txt" "/tmp/SOLSTRAS_det_${det}.txt"; then
    echo "NONDETERMINISTIC $det"; fail=1
  fi
  rm -f "/tmp/SOLSTRAS_det_${det}.txt"
done
[ "$fail" -eq 0 ] || { rm -f got_*.txt; exit 1; }
echo "determinism OK"
rm -f got_*.txt
echo "slowest case $slow_name ${slow_ms} ms / $LIMIT ms limit (safety ${SAFETY}%)"
msg=$(best "in/${slow_name}.txt" "/tmp/SOLSTRAS_gate.txt"); stat=$?
ms=$(printf '%s' "$msg" | awk '{print $1}')
echo "time gate $msg / $LIMIT ms limit (safety ${SAFETY}%)"
[ "$stat" -eq 0 ] || exit 1
[ $(( ms * 100 )) -ge $(( LIMIT * SAFETY )) ] && { echo "time gate is over the safety margin"; exit 1; }
outgate=$(ls -S out/*.out | head -1)
outname=$(basename "$outgate" .out)
msg=$(best "in/${outname}.txt" "/tmp/SOLSTRAS_iogate.txt"); stat=$?
echo "output gate $msg written / $LIMIT ms limit (hard kill ${TL}s)"
[ "$stat" -eq 0 ] || exit 1
for stress in /tmp/SOLSTRAS_big.txt /tmp/SOLSTRAS_io_big.txt /tmp/SOLSTRAS_io_parse.txt; do
  [ -f "$stress" ] || continue
  msg=$(best "$stress" "/tmp/SOLSTRAS_stress.txt"); stat=$?
  echo "stress $stress $msg / $LIMIT ms limit"
  [ "$stat" -eq 0 ] || exit 1
done
[ "$fail" -eq 0 ] || exit 1
echo "generalized OK"
exit 0
