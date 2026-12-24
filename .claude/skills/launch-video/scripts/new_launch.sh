#!/usr/bin/env bash
# usage: new_launch.sh <project-dir> <name> <theme: clean|omni|cosmic|glow> [seconds: 10|20|30] [shape: wide|tall]
# wide = 1920x1080 (default), tall = 1080x1920 (Reels / TikTok / Shorts)
set -euo pipefail
SK="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
D="${1:?project dir}"; N="${2:?name}"; TH="${3:-clean}"; DUR="${4:-20}"; SHAPE="${5:-wide}"
case "$SHAPE" in wide) W=1920; H=1080;; tall) W=1080; H=1920;; *) echo "shape must be wide or tall"; exit 1;; esac
[ -e "$D/index.html" ] && { echo "refusing: $D already has index.html"; exit 1; }
mkdir -p "$D"; cp -R "$SK/template/." "$D/"
for f in index.html assets/film.js assets/base.css cues.json package.json; do
  # -i.bak works with both GNU and BSD sed
  sed -i.bak -e "s/__NAME__/$N/g" -e "s/__THEMESHORT__/$TH/g" -e "s/__THEME__/t-$TH/g" -e "s/__DUR__/$DUR/g" -e "s/__W__/$W/g" -e "s/__H__/$H/g" "$D/$f"
  rm -f "$D/$f.bak"
done
echo "{\"id\":\"$N\",\"name\":\"$N\"}" > "$D/meta.json"
echo "scaffolded $D  (theme t-$TH, ${W}x${H}, ${DUR}s = $(python3 -c "print(round($DUR/(60/126)))") beats @126 BPM)"
