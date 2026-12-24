#!/usr/bin/env bash
# usage: [WORKERS=4] build.sh <episode number>   check -> render -> sound -> out/dayNN.mp4 and out/dayNN-cover.jpg
set -euo pipefail
H="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"; N="${1:?episode number 1-8}"; W="$H/renders/ep$N"; mkdir -p "$W" "$H/out"
cp -r "$H/assets" "$H/index.html" "$H/hyperframes.json" "$H/package.json" "$H/meta.json" "$W/"
echo "window.EP = $N;" > "$W/assets/ep.js"
# read the episode's length, bed and cues, and write cues.json
read -r DAY DUR BED < <(node - "$H" "$N" "$W" <<'JS'
const fs = require("fs"), [, , h, n, w] = process.argv; global.window = global; global.document = { createElement: () => ({ getContext: () => new Proxy({}, { get: () => () => ({ addColorStop() {} }), set: () => true }) }) }; global.Path2D = class {};
for (const f of ["kit2", "set", "episodes"]) (0, eval)(fs.readFileSync(`${h}/assets/${f}.js`, "utf8"));
const e = window.EPISODES[n - 1], B = 60 / 126, end = e.end || 19, r = (x) => Math.round(x * 1000) / 1000, c = [...e.cues, [end, "whoosh_fast", -9], [end + .7, "impact_soft", -5], [end + 1.2, "pop", -10], [end + 1.8, "pop", -12], [end + 2.4, "chime", -9]];
fs.writeFileSync(`${w}/cues.json`, JSON.stringify({ theme: "clean", drop: r(e.drop * B), stop: null, cues: c.map(([b, s, g, d]) => ({ t: r(b * B + (d || 0)), s, g })).sort((a, b) => a.t - b.t) }));
console.log(String(e.day).padStart(2, "0"), e.dur || 12, e.bed);
JS
)
sed -i "s/data-duration=\"12\"/data-duration=\"$DUR\"/g" "$W/index.html"
"$H/../../.claude/skills/launch-video/scripts/ship.sh" "$W" "$BED" "$H/out/day$DAY.mp4"
NODE_PATH="${NODE_PATH:-$(npm root -g)}" node -e '
const { chromium } = require("playwright"); (async () => { const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1080, height: 1920 } }); await p.goto("file://" + process.argv[1] + "/index.html?cover=1"); await p.evaluate(async () => { await document.fonts.ready; }); await p.reload(); await p.waitForTimeout(300); await p.screenshot({ path: process.argv[2], type: "jpeg", quality: 92 }); await b.close(); })();' "$W" "$H/out/day$DAY-cover.jpg"
