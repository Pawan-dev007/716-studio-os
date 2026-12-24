#!/usr/bin/env bash
# exports the four tip posts to out/tip1.jpg ... tip4.jpg
cd "$(dirname "${BASH_SOURCE[0]}")"; mkdir -p out
NODE_PATH="${NODE_PATH:-$(npm root -g)}" node -e '
const { chromium } = require("playwright"); (async () => { const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1080, height: 1350 } }); p.on("pageerror", (e) => console.log("ERR", e.message)); for (const n of [1, 2, 3, 4]) { await p.goto("file://" + process.cwd() + "/tips.html?n=" + n); await p.waitForTimeout(500); await p.screenshot({ path: `out/tip${n}.jpg`, type: "jpeg", quality: 92 }); } await b.close(); })();'
