#!/usr/bin/env bash
set -u
SELF=$(readlink -f "$0" 2>/dev/null || echo "$0")
REPO=$(cd "$(dirname "$SELF")" && pwd)
while [ "$REPO" != "/" ] && [ ! -d "$REPO/skills/spoj" ]; do REPO=$(dirname "$REPO"); done
CODE=""
DIR=""
LEGACY=0
MAX_SOURCE=0
MIN_CLASSES=20
MIN_CASES=60
MIN_SEEDS=32
REQUIRE_EXTENDED=1
SKIP_COMMENTS=0
while [ $# -gt 0 ]; do
  case "$1" in
    --dir) DIR=$2; shift 2 ;;
    --legacy) LEGACY=1; REQUIRE_EXTENDED=0; shift ;;
    --max-source) MAX_SOURCE=$2; shift 2 ;;
    --min-classes) MIN_CLASSES=$2; shift 2 ;;
    --min-cases) MIN_CASES=$2; shift 2 ;;
    --min-seeds) MIN_SEEDS=$2; shift 2 ;;
    --no-require-extended) REQUIRE_EXTENDED=0; shift ;;
    --require-extended) REQUIRE_EXTENDED=1; shift ;;
    --skip-comments) SKIP_COMMENTS=1; shift ;;
    -h|--help)
      echo "usage: bin/pre_submit.sh CODE [--dir DIR] [--legacy] [--max-source N] [--min-classes N] [--min-cases N] [--min-seeds N]"
      exit 2 ;;
    --*) echo "unknown flag $1"; exit 2 ;;
    *) CODE=$1; shift ;;
  esac
done
if [ -z "$DIR" ]; then
  [ -n "$CODE" ] || { echo "usage: bin/pre_submit.sh CODE [--dir DIR]"; exit 2; }
  DIR=$(find "$REPO" -mindepth 2 -maxdepth 3 -type d -name "$CODE" -not -path '*/.pi/*' -not -path '*/.git/*' | head -1)
fi
[ -n "$DIR" ] && [ -d "$DIR" ] || { echo "problem dir not found"; exit 2; }
DIR=$(cd "$DIR" && pwd)
CODE=${CODE:-$(basename "$DIR")}
cd "$DIR" || exit 2
SRC=""
for candidate in solution.nim solution.cpp solution.cc solution.cxx solution.c solution.py; do
  [ -f "$candidate" ] && SRC=$candidate && break
done
[ -n "$SRC" ] || { echo "no solution source in $DIR"; exit 2; }
EXT=${SRC##*.}
case "$EXT" in
  nim) LANG_NAME=NIM ;;
  cpp|cc|cxx) LANG_NAME=CPP ;;
  c) LANG_NAME=C ;;
  py) LANG_NAME=PYTHON3 ;;
  *) LANG_NAME=UNKNOWN ;;
esac
fail=0
note() { printf '%s\n' "$*"; }
if ! grep -q '^## Problem$' README.md 2>/dev/null ||
   ! grep -q '^## Idea$' README.md 2>/dev/null ||
   ! grep -q '^## Why It Works$' README.md 2>/dev/null ||
   ! grep -q '^## Code$' README.md 2>/dev/null ||
   ! grep -q '^## Complexity$' README.md 2>/dev/null; then
  note "FAIL README headings missing"; fail=1
fi
if [ "$SKIP_COMMENTS" = 0 ]; then
  case "$EXT" in
    nim|py)
      if grep -nE '^[[:space:]]*#' "$SRC" | grep -vE '^1:#!' >/dev/null; then
        note "FAIL comments in $SRC"; fail=1
      fi ;;
    c|cpp|cc|cxx)
      if grep -nE '//|/\*' "$SRC" >/dev/null; then
        note "FAIL comments in $SRC"; fail=1
      fi ;;
  esac
fi
SOURCE_BYTES=$(wc -c < "$SRC")
LIMIT_BYTES=$MAX_SOURCE
if [ "$LIMIT_BYTES" -eq 0 ] && [ -f "$REPO/.spoj/source_limits.tsv" ]; then
  LIMIT_BYTES=$(awk -F'\t' -v c="$CODE" '$1==c{print $2}' "$REPO/.spoj/source_limits.tsv" | head -1)
fi
if [ "$LEGACY" = 0 ] && [ -f "$REPO/skills/spoj/tools/hardcase_audit.py" ]; then
  AUDIT_ARGS="--min-classes $MIN_CLASSES --min-cases $MIN_CASES --min-seeds $MIN_SEEDS"
  [ "$REQUIRE_EXTENDED" = 1 ] && AUDIT_ARGS="$AUDIT_ARGS --require-extended"
  python3 "$REPO/skills/spoj/tools/hardcase_audit.py" "$DIR" $AUDIT_ARGS || fail=1
fi
if [ -n "${LIMIT_BYTES:-}" ] && [ "$LIMIT_BYTES" -gt 0 ] && [ "$SOURCE_BYTES" -gt "$LIMIT_BYTES" ]; then
  note "FAIL source $SOURCE_BYTES bytes over the $LIMIT_BYTES byte judge cap"; fail=1
fi
if [ -f "$REPO/.spoj/allowed_langs.tsv" ]; then
  allowed=$(awk -F'\t' -v c="$CODE" '$1==c{print $2}' "$REPO/.spoj/allowed_langs.tsv" | head -1)
  if [ -n "$allowed" ] && ! printf '%s' ",$allowed," | grep -q ",$LANG_NAME,"; then
    note "FAIL language $LANG_NAME is not enabled for $CODE ($allowed)"; fail=1
  fi
fi
START=$(date +%s)
LOG=$(mktemp /tmp/pre_submit_${CODE}_XXXX.log)
if [ "$fail" -eq 0 ]; then
  REQUIRE_MANIFEST=$((1 - LEGACY)) timeout 1800 ./test.sh > "$LOG" 2>&1
  rc=$?
else
  rc=97
fi
END=$(date +%s)
if [ "$fail" -eq 0 ] && [ "$rc" -ne 0 ]; then fail=1; fi
if [ -f "$LOG" ]; then tail -20 "$LOG"; fi
mkdir -p "$REPO/.spoj/gate"
GATE="$REPO/.spoj/gate/$CODE.json"
python3 - "$CODE" "$DIR" "$SRC" "$LANG_NAME" "$SOURCE_BYTES" "$LIMIT_BYTES" "$rc" "$fail" "$START" "$END" "$LOG" "$GATE" <<'PY'
import datetime
import hashlib
import json
import pathlib
import sys

(code, directory, source, language, source_bytes, limit_bytes, rc, failed,
 start, end, log_path, gate_path) = sys.argv[1:13]
source_path = pathlib.Path(directory) / source
digest = hashlib.sha256(source_path.read_bytes()).hexdigest()
manifest_path = pathlib.Path(directory) / "in" / "MANIFEST.json"
manifest = json.loads(manifest_path.read_text()) if manifest_path.exists() else {}
log = pathlib.Path(log_path).read_text(errors="replace") if pathlib.Path(log_path).exists() else ""
report = {
    "code": code,
    "directory": directory,
    "passed": int(failed) == 0 and int(rc) == 0,
    "source": source,
    "language": language,
    "source_bytes": int(source_bytes),
    "source_limit_bytes": int(limit_bytes or 0),
    "source_sha256": digest,
    "cases": manifest.get("case_count", 0),
    "classes": sorted({case["class"] for case in manifest.get("cases", [])}),
    "suite_level": manifest.get("suite_level", 1),
    "random_seed_count": manifest.get("random_seed_count", 0),
    "coverage_classes": len({case["class"] for case in manifest.get("cases", [])}) + len(manifest.get("skips", {})),
    "test_exit": int(rc),
    "duration_s": int(end) - int(start),
    "finished_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    "gate_version": 1,
    "log_tail": log[-4000:],
}
pathlib.Path(gate_path).write_text(json.dumps(report, indent=2) + "\n")
print(f"gate {'PASS' if report['passed'] else 'FAIL'}: {gate_path}")
PY
rm -f "$LOG"
exit "$fail"
