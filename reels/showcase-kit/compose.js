/* Run from a reel's folder: node ../showcase-kit/compose.js <captureDir> <out.mp4|outDir> [from] [to]  puts both captures on the board. A list of frames "120,900" makes stills. */
const { chromium } = require('playwright'), { spawn } = require('child_process'), fs = require('fs'), path = require('path'), J = require(path.resolve('journey.js'));
const [, , cap, out, a = '0', b = J.FPS * J.DUR] = process.argv, dir = 'file://' + path.resolve(cap);
(async () => {
  const br = await chromium.launch({ args: ['--allow-file-access-from-files', '--force-color-profile=srgb'] }), p = await br.newPage({ viewport: { width: 1080, height: 1920 } });
  p.on('pageerror', (e) => console.log('pageerror', e.message)); await p.goto('file://' + path.resolve('board.html'));
  const V = (d) => [J.device[d].viewport.width, J.device[d].viewport.height], T = (d) => JSON.parse(fs.readFileSync(`${cap}/${d}/track.json`));
  await p.evaluate((c) => setup(c), { dir, dur: J.DUR, fps: J.FPS, wipe: J.WIPE, taps: J.pointer.filter((x) => x.tap).map((x) => x.tap), size: { desktop: V('desktop'), mobile: V('mobile') }, track: { desktop: T('desktop'), mobile: T('mobile') } });
  if (!out.endsWith('.mp4')) { fs.mkdirSync(out, { recursive: true }); for (const f of a.split(',')) { await p.evaluate((f) => frame(f), +f); await p.screenshot({ path: `${out}/${f.padStart(5, '0')}.png` }); } return br.close(); }
  const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-c:v', 'mjpeg', '-framerate', J.FPS, '-i', '-', '-vf', 'scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p', '-c:v', 'libx264', '-preset', 'fast', '-crf', '12', '-threads', '1', out], { stdio: ['pipe', 'inherit', 'inherit'] });
  for (let f = +a; f < +b; f++) { await p.evaluate((f) => frame(f), f); const s = await p.screenshot({ type: 'jpeg', quality: 97 }); if (!ff.stdin.write(s)) await new Promise((r) => ff.stdin.once('drain', r)); }
  ff.stdin.end(); await new Promise((r) => ff.on('close', r)); await br.close();
})().catch((e) => { console.error(e); process.exit(1); });
