#!/usr/bin/env bash
# usage: [WORKERS=4] ship.sh <project-dir> [bed preset] [out.mp4]
# check -> render 60 fps silent -> cue-driven mix (-14 LUFS / -1.5 dBTP) -> mux
set -euo pipefail
SK="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
D="$(cd "${1:?project dir}" && pwd)"; BED="${2:-bright}"; OUT="${3:-$D/renders/$(basename "$D").mp4}"
mkdir -p "$(dirname "$OUT")"; OUT="$(cd "$(dirname "$OUT")" && pwd)/$(basename "$OUT")"   # absolute: we cd below
# GPU on a Mac; cloud containers have none, so leave the renderer on its default there
[ "$(uname)" = Darwin ] && export PRODUCER_BROWSER_GPU_MODE="${PRODUCER_BROWSER_GPU_MODE:-hardware}"
python3 -c "import numpy, scipy" 2>/dev/null || python3 -m pip install -q numpy scipy
cd "$D"
npx --yes hyperframes@0.8.152 check . 2>&1 | tail -4
npx --yes hyperframes@0.8.152 render . --skill=general-video -f 60 -q looks -w "${WORKERS:-auto}" -o ./renders/silent.mp4 --quiet 2>&1 | tail -2
python3 "$SK/scripts/sound/mix.py" "$D" --bed "$BED" --out "$OUT"
