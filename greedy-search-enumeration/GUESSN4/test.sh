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
TL=$(( (LIMIT + 999) / 1000 + 1 ))
command -v timeout >/dev/null || { echo 'timeout command missing, refusing to run unbounded'; exit 1; }
guard() { timeout -k 1 "${TL}s" "$@"; }
rm -rf build .nimcache got_*.txt det_*.txt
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
    echo "RUNTIME_FAIL $1 exit=$code"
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
run "$sample"
[ "$fail" -eq 0 ] || { echo "sample failed"; exit 1; }
echo "sample run OK ${case_ms}ms"
for f in in/*.txt; do
  name=$(basename "$f" .txt)
  [ "$name" = "$sample" ] && continue
  run "$name"
done
[ "$fail" -eq 0 ] || { rm -f got_*.txt det_*.txt; exit 1; }
"$PY" - <<'PY' || fail=1
import pathlib, sys
sys.path.insert(0, ".")
import gen

ok, stmt_score, _, msg = gen.verify_certificate(gen.SAMPLE_INPUT, gen.SAMPLE_STMT_OUTPUT, require_all_valid=False)
assert ok and stmt_score == 4629, f"statement sample mismatch: {ok} {stmt_score} {msg}"

in_dir = pathlib.Path("in")
out_dir = pathlib.Path("out")
beat = 0
tie = 0
tot_got = 0
tot_base = 0
for ip in sorted(in_dir.glob("*.txt")):
    name = ip.stem
    gp = pathlib.Path(f"got_{name}.txt")
    bp = out_dir / f"{name}.out"
    inp = ip.read_text(encoding="utf-8")
    got = gp.read_text(encoding="utf-8")
    base = bp.read_text(encoding="utf-8")
    ok, gscore, gqs, msg = gen.verify_certificate(inp, got)
    if not ok:
        print(f"INVALID {name}: {msg}")
        sys.exit(1)
    bok, bscore, bqs, bmsg = gen.verify_certificate(inp, base)
    if not bok:
        print(f"INVALID_BASE {name}: {bmsg}")
        sys.exit(1)
    if gscore > bscore:
        print(f"WORSE {name}: got={gscore} > base={bscore}")
        sys.exit(1)
    if name in gen.MUST_BEAT_CASES and gscore >= bscore:
        print(f"NOT_BETTER {name}: got={gscore} >= base={bscore}")
        sys.exit(1)
    cases = gen.parse_input(inp)
    for ci, (n, m) in enumerate(cases):
        exp_q = gen.expected_best_q(n)
        if gqs[ci] != exp_q:
            print(f"SUBOPTIMAL {name} case {ci} n={n}: got q={gqs[ci]} expected {exp_q}")
            sys.exit(1)
    tot_got += gscore
    tot_base += bscore
    if gscore < bscore:
        beat += 1
    else:
        tie += 1
print(f"verify OK beat={beat} tie={tie} score={tot_got} vs hamming={tot_base}")
PY
[ "$fail" -eq 0 ] || { rm -f got_*.txt det_*.txt; exit 1; }
for check_case in "$sample" "$slow_name" "08_max_input_t40_n10000_m20000" "09_max_output_t10_n65536_m48" "20_heuristic_trap_n16385_to_20480"; do
  [ -f "in/${check_case}.txt" ] || continue
  guard $CMD < "in/${check_case}.txt" > "det_${check_case}.txt" 2>/dev/null || { fail=1; break; }
  cmp -s "got_${check_case}.txt" "det_${check_case}.txt" || { echo "NONDETERMINISTIC $check_case"; fail=1; break; }
done
rm -f got_*.txt det_*.txt
[ "$fail" -eq 0 ] || exit 1
echo "slowest case $slow_name ${slow_ms} ms / $LIMIT ms limit (safety ${SAFETY}%)"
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
echo "generalized OK"
exit 0
