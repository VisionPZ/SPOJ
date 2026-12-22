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
verify_case() {
  python3 - "in/$1.txt" "out/$1.out" "got_$1.txt" <<'PY'
import collections
import re
import sys

in_path, exp_path, got_path = sys.argv[1:4]
tokens = [int(t) for t in open(in_path, "r", encoding="utf-8").read().split()]
n, m, a, b = tokens[0], tokens[1], tokens[2] - 1, tokens[3] - 1
costs = tokens[4:4 + n]
adj = [[] for _ in range(n)]
pos = 4 + n
for _ in range(m):
    u, v = tokens[pos] - 1, tokens[pos + 1] - 1
    adj[u].append(v)
    adj[v].append(u)
    pos += 2

exp_raw = open(exp_path, "r", encoding="utf-8").read().strip().split()
exp_cost = sum(costs[int(x) - 1] for x in exp_raw)

got_raw = open(got_path, "r", encoding="utf-8").read()
if not re.fullmatch(r"(?:[1-9][0-9]*)(?: [1-9][0-9]*)*\n", got_raw):
    sys.exit(1)
got_nodes = [int(x) for x in got_raw[:-1].split(" ")]
for i, v in enumerate(got_nodes):
    if v < 1 or v > n:
        sys.exit(1)
    if i > 0 and v <= got_nodes[i - 1]:
        sys.exit(1)
got_set = {v - 1 for v in got_nodes}
if sum(costs[v] for v in got_set) != exp_cost:
    sys.exit(1)
if a in got_set or b in got_set:
    sys.exit(0)
seen = [False] * n
seen[a] = True
q = collections.deque([a])
while q:
    cur = q.popleft()
    if cur == b:
        sys.exit(1)
    for nxt in adj[cur]:
        if not seen[nxt] and nxt not in got_set:
            seen[nxt] = True
            q.append(nxt)
sys.exit(0)
PY
}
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
  if verify_case "$1"; then
    rm -f "got_$1.txt"
  else
    echo "FAIL $1"; rm -f "got_$1.txt"; fail=1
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
for stress in /tmp/$(basename "$(pwd)")_big.txt /tmp/$(basename "$(pwd)")_io_big.txt /tmp/$(basename "$(pwd)")_io_parse.txt; do
  [ -f "$stress" ] || continue
  msg=$(best "$stress" "/tmp/$(basename "$(pwd)")_stress.txt"); stat=$?
  echo "stress $stress $msg / $LIMIT ms limit"
  [ "$stat" -eq 0 ] || exit 1
done
[ "$fail" -eq 0 ] || exit 1
echo "generalized OK"
exit 0
