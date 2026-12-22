#!/bin/sh
set -u
NIM=${NIM:-nim}
PY=${PY:-python3}
SAFETY=${SAFETY:-60}
REQUIRE_MANIFEST=${REQUIRE_MANIFEST:-1}
REQUIRE_EXTENDED=${REQUIRE_EXTENDED:-1}
cd "$(dirname "$0")"
LIMIT=17000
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
else
  echo 'no solution.nim'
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
sample=$(basename "$(ls -S in/01_sample*.txt | head -1)" .txt)
run_case "$sample"
[ "$fail" -eq 0 ] || { echo "sample failed"; exit 1; }
echo "sample run OK ${case_ms}ms"
for f in in/*.txt; do
  name=$(basename "$f" .txt)
  [ "$name" = "$sample" ] && continue
  run_case "$name"
done
[ "$fail" -eq 0 ] || exit 1
"$PY" - <<'PY' || fail=1
import pathlib, sys
sys.path.insert(0, ".")
import gen

ok, sc, uc, msg = gen.verify_output(gen.SAMPLE_INPUT, gen.SAMPLE_OUTPUT)
assert ok and sc == 1 and uc == 0, f"statement sample invalid: {ok} {sc} {uc} {msg}"

in_dir = pathlib.Path("in")
out_dir = pathlib.Path("out")
tot_got_y = 0
tot_base_y = 0
tot_got_n = 0
tot_base_n = 0
for ip in sorted(in_dir.glob("*.txt")):
    name = ip.stem
    gp = pathlib.Path(f"got_{name}.txt")
    bp = out_dir / f"{name}.out"
    inp = ip.read_text(encoding="utf-8")
    got = gp.read_text(encoding="utf-8")
    base = bp.read_text(encoding="utf-8")
    ok, gy, gn, msg = gen.verify_output(inp, got)
    if not ok:
        print(f"INVALID {name}: {msg}")
        sys.exit(1)
    bok, by, bn, bmsg = gen.verify_output(inp, base)
    if not bok:
        print(f"INVALID_BASE {name}: {bmsg}")
        sys.exit(1)
    if gy != by or gn != bn:
        print(f"SCORE_DIFF {name}: got Y={gy}/N={gn} base Y={by}/N={bn}")
        sys.exit(1)
    tot_got_y += gy
    tot_base_y += by
    tot_got_n += gn
    tot_base_n += bn
print(f"certificates OK Y={tot_got_y}/{tot_base_y} N={tot_got_n}/{tot_base_n}")
PY
[ "$fail" -eq 0 ] || { rm -f got_*.txt; exit 1; }
for det in "$sample" "08_max_input_t100_n250" "06_random_s00"; do
  [ -f "in/${det}.txt" ] || continue
  guard $CMD < "in/${det}.txt" > "/tmp/CROSSES_det_${det}.txt" 2>/dev/null || { echo "DET RUN FAIL $det"; fail=1; }
  if ! cmp -s "got_${det}.txt" "/tmp/CROSSES_det_${det}.txt"; then
    echo "NONDETERMINISTIC $det"; fail=1
  fi
  rm -f "/tmp/CROSSES_det_${det}.txt"
done
[ "$fail" -eq 0 ] || { rm -f got_*.txt; exit 1; }
echo "determinism OK"
rm -f got_*.txt
echo "slowest case $slow_name ${slow_ms} ms / $LIMIT ms limit (safety ${SAFETY}%)"
msg=$(best "in/${slow_name}.txt" "/tmp/CROSSES_gate.txt"); stat=$?
ms=$(printf '%s' "$msg" | awk '{print $1}')
echo "time gate $msg / $LIMIT ms limit (safety ${SAFETY}%)"
[ "$stat" -eq 0 ] || exit 1
[ $(( ms * 100 )) -ge $(( LIMIT * SAFETY )) ] && { echo "time gate is over the safety margin"; exit 1; }
outgate=$(ls -S out/*.out | head -1)
outname=$(basename "$outgate" .out)
msg=$(best "in/${outname}.txt" "/tmp/CROSSES_iogate.txt"); stat=$?
echo "output gate $msg written / $LIMIT ms limit (hard kill ${TL}s)"
[ "$stat" -eq 0 ] || exit 1
echo "generalized OK"
exit 0
