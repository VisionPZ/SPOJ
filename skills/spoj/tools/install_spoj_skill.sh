#!/bin/sh
set -eu
SELF=$(readlink -f "$0" 2>/dev/null || echo "$0")
REPO=$(cd "$(dirname "$SELF")/../../.." && pwd)
SRC="$REPO/skills/spoj/SKILL.md"
[ -f "$SRC" ] || { echo "missing $SRC"; exit 1; }
want=$(sha256sum "$SRC" | awk '{print $1}')
for dest_dir in \
  "$HOME/.config/opencode/skills/spoj" \
  "$HOME/.gemini/skills/spoj" \
  "$HOME/.gemini/antigravity-cli/skills/spoj" \
  "$HOME/.pi/agent/pi-hermes-memory/skills/spoj"; do
  mkdir -p "$dest_dir"
  cp "$SRC" "$dest_dir/SKILL.md"
  cp -r "$REPO/skills/spoj/tools" "$REPO/skills/spoj/templates" "$dest_dir/"
  got=$(sha256sum "$dest_dir/SKILL.md" | awk '{print $1}')
  [ "$got" = "$want" ] || { echo "FAIL checksum mismatch $dest_dir/SKILL.md"; exit 1; }
  echo "installed $dest_dir/SKILL.md $got"
done
