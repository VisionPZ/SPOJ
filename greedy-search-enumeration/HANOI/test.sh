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
echo "sample OK ${case_ms}ms"
for f in in/*.txt; do
  name=$(basename "$f" .txt)
  [ "$name" = "$sample" ] && continue
  run_case "$name"
  cls=$(printf '%s' "$name" | cut -d_ -f1)
  bytes=$(wc -c < "got_$name.txt" 2>/dev/null || echo 0)
  [ "$fail" -eq 0 ] && echo "$cls $name OK ${case_ms}ms ${bytes}b"
done
[ "$fail" -eq 0 ] || exit 1
"$PY" - <<'PY' || fail=1
import pathlib, sys
sys.path.insert(0, ".")
import gen

ok, _, _, msg = gen.verify_certificate(gen.SAMPLE_INPUT, gen.baseline_oracle(gen.SAMPLE_INPUT))
assert ok, f"baseline sample invalid: {msg}"

in_dir = pathlib.Path("in")
out_dir = pathlib.Path("out")
beat = 0
tie = 0
tot_g = 0
tot_b = 0
must_beat = {
    "05_adversarial_n5_m100_d4",
    "05_adversarial_n6_m100_d5",
    "09_max_output_t1000_n100_m100_stack",
    "20_heuristic_trap_traps_fan_fs_bfs",
}
for ip in sorted(in_dir.glob("*.txt")):
    name = ip.stem
    inp = ip.read_text(encoding="utf-8")
    got = pathlib.Path(f"got_{name}.txt").read_text(encoding="utf-8")
    base = (out_dir / f"{name}.out").read_text(encoding="utf-8")
    ok, gsc, gpc, gmsg = gen.verify_certificate(inp, got)
    if not ok:
        print(f"INVALID {name}: {gmsg}")
        sys.exit(1)
    bok, bsc, _, bmsg = gen.verify_certificate(inp, base)
    if not bok:
        print(f"INVALID_BASE {name}: {bmsg}")
        sys.exit(1)
    if gsc > bsc:
        print(f"WORSE {name}: got={gsc} > base={bsc}")
        sys.exit(1)
    if name in must_beat and gsc >= bsc:
        print(f"NOT_BETTER {name}: got={gsc} >= base={bsc}")
        sys.exit(1)
    if name.startswith(("01_sample", "02_tiny", "07_exhaustive")):
        cases = gen.parse_input(inp)
        for ci, (n, k, m, d, pairs) in enumerate(cases):
            if (n == 3 and m <= 4) or (n == 4 and m <= 2):
                opt = gen.exact_bfs_moves(n, k, m, d, pairs)
                if gpc[ci] != opt:
                    print(f"SUBOPT {name} case {ci+1}: got={gpc[ci]} opt={opt}")
                    sys.exit(1)
    tot_g += gsc
    tot_b += bsc
    if gsc < bsc:
        beat += 1
    else:
        tie += 1
print(f"certificates OK beat={beat} tie={tie} got_moves={tot_g} base_moves={tot_b}")
PY
[ "$fail" -eq 0 ] || { rm -f got_*.txt; exit 1; }
for det in "$sample" "08_max_input_t1000_n100_m100_d99" "06_random_s00"; do
  [ -f "in/${det}.txt" ] || continue
  guard $CMD < "in/${det}.txt" > "/tmp/HANOI_det_${det}.txt" 2>/dev/null || { echo "DET RUN FAIL $det"; fail=1; }
  if ! cmp -s "got_${det}.txt" "/tmp/HANOI_det_${det}.txt"; then
    echo "NONDETERMINISTIC $det"; fail=1
  fi
  rm -f "/tmp/HANOI_det_${det}.txt"
done
[ "$fail" -eq 0 ] || { rm -f got_*.txt; exit 1; }
rm -f got_*.txt
echo "slowest case $slow_name ${slow_ms} ms / $LIMIT ms limit (safety ${SAFETY}%)"
msg=$(best "in/${slow_name}.txt" "/tmp/HANOI_gate.txt"); stat=$?
ms=$(printf '%s' "$msg" | awk '{print $1}')
echo "time gate $msg / $LIMIT ms limit (safety ${SAFETY}%)"
[ "$stat" -eq 0 ] || exit 1
[ $(( ms * 100 )) -ge $(( LIMIT * SAFETY )) ] && { echo "time gate is over the safety margin"; exit 1; }
outgate=$(ls -S out/*.out | head -1)
outname=$(basename "$outgate" .out)
msg=$(best "in/${outname}.txt" "/tmp/HANOI_iogate.txt"); stat=$?
echo "output gate $msg written / $LIMIT ms limit (hard kill ${TL}s)"
[ "$stat" -eq 0 ] || exit 1
for stress in /tmp/HANOI_big.txt /tmp/HANOI_io_big.txt /tmp/HANOI_io_parse.txt; do
  [ -f "$stress" ] || continue
  msg=$(best "$stress" "/tmp/HANOI_stress.txt"); stat=$?
  echo "stress $stress $msg / $LIMIT ms limit"
  [ "$stat" -eq 0 ] || exit 1
done
[ "$fail" -eq 0 ] || exit 1
echo "generalized OK"
exit 0
