#!/bin/sh
set -eu
SELF=$(readlink -f "$0" 2>/dev/null || echo "$0")
REPO=$(cd "$(dirname "$SELF")/../../.." && pwd)
SRC="$REPO/skills/spoj/SKILL.md"
[ -f "$SRC" ] || { echo "missing $SRC"; exit 1; }
want=$(sha256sum "$SRC" | awk '{print $1}')
for dest in \
  "$HOME/.config/opencode/skills/spoj/SKILL.md" \
  "$HOME/.gemini/antigravity-cli/skills/spoj/SKILL.md" \
  "$HOME/.pi/agent/pi-hermes-memory/skills/spoj/SKILL.md"; do
  mkdir -p "$(dirname "$dest")"
  cp "$SRC" "$dest"
  got=$(sha256sum "$dest" | awk '{print $1}')
  [ "$got" = "$want" ] || { echo "FAIL checksum mismatch $dest"; exit 1; }
  echo "installed $dest $got"
done
