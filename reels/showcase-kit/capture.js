/* Run from a reel's folder (it reads journey.js there): node ../showcase-kit/capture.js <desktop|mobile> <outDir> [fromFrame] [toFrame] [every] [siteUrl]
   Plays the real page on a hand-cranked clock (rAF, timers, dates, CSS animations) and shoots every frame. */
const { chromium } = require('playwright'); const fs = require('fs'), path = require('path'); const J = require(path.resolve('journey.js'));
const [, , dev, out, a = 0, b = J.FPS * J.DUR, every = 1, url = process.env.SITE || J.URL] = process.argv;
const D = J.device[dev], FPS = J.FPS, N = J.FPS * J.DUR; fs.mkdirSync(out, { recursive: true });

function clock() {
  if (window !== window.top) return;   // embedded pages (a form from another service) keep real time
  const real = { raf: requestAnimationFrame.bind(window) };
  let seed = 716; Math.random = () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; };   // the same dice for every worker
  const T0 = 1767225600000; let now = 0, id = 1; const timers = new Map(); let rafs = new Map();
  performance.now = () => now;
  const RD = Date; window.Date = class extends RD { constructor(...x) { if (x.length) super(...x); else super(T0 + now); } static now() { return T0 + now; } };
  window.setTimeout = (f, d = 0, ...x) => { timers.set(id, { f, at: now + (+d || 0), x }); return id++; };
  window.setInterval = (f, d = 0, ...x) => { timers.set(id, { f, at: now + d, every: Math.max(1, d), x }); return id++; };
  window.clearTimeout = window.clearInterval = (i) => { timers.delete(i); };
  window.requestAnimationFrame = (f) => { rafs.set(id, f); return id++; };
  window.cancelAnimationFrame = (i) => { rafs.delete(i); };
  /* 3D is slow to draw without a graphics card: leave it out for frames nobody will shoot */
  for (const C of [window.WebGL2RenderingContext, window.WebGLRenderingContext]) if (C) for (const k of ['drawElements', 'drawArrays', 'drawElementsInstanced', 'drawArraysInstanced']) { const g = C.prototype[k]; if (g) C.prototype[k] = function (...x) { if (!window.__skip3d) return g.apply(this, x); }; }
  /* background videos follow the page clock too: play() only notes that it is running, and each shot seeks to the right moment */
  const M = HTMLVideoElement.prototype, stop = HTMLMediaElement.prototype.pause;
  M.play = function () { if (!this.__on) { this.__on = true; stop.call(this); if (this.readyState < 2) { this.preload = 'auto'; this.load(); } } return Promise.resolve(); };
  M.pause = function () { this.__on = false; stop.call(this); };
  const videos = (dt) => Promise.all([...document.querySelectorAll('video')].filter((v) => v.__on).map((v) => {
    v.__t = (v.__t || 0) + dt / 1000; const b = v.getBoundingClientRect(); if (window.__skip3d || !v.duration || b.bottom < 0 || b.top > innerHeight) return;
    return new Promise((ok) => { v.addEventListener('seeked', ok, { once: true }); v.currentTime = v.__t % v.duration + .001; }); }));
  const seen = new WeakSet();
  const css = (dt) => document.getAnimations().forEach((an) => {
    if (!(an.timeline instanceof DocumentTimeline) || !an.effect) return;   // scroll-linked ones follow the page by themselves
    if (!seen.has(an)) { seen.add(an); an.pause(); an.currentTime = 0; }   // scripts may stamp a start time from our clock, the browser counts in its own
    const end = an.effect.getComputedTiming().endTime, t = (an.currentTime || 0) + dt;
    if (t >= end) an.finish(); else an.currentTime = t;
  });
  window.__step = async (dt, y) => {
    if (y != null) scrollTo({ top: y, behavior: 'instant' });
    await new Promise((r) => real.raf(r));              // scroll events have now been delivered
    now += dt;
    [...timers].sort((p, q) => p[1].at - q[1].at).forEach(([i, t]) => { if (t.at <= now && timers.has(i)) { if (t.every) t.at += t.every; else timers.delete(i); t.f(...t.x); } });
    const q = rafs; rafs = new Map(); q.forEach((f) => f(now));
    css(dt); await videos(dt);
    await new Promise((r) => real.raf(r)); css(0);      // catch transitions this frame started, at their first frame
  };
}
const ease = { out: (t) => 1 - (1 - t) ** 3, late: (t) => Math.pow(ease.soft(t), 1.7),
  inout: (t) => t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2,
  soft: (t) => { const k = .16, m = 1 / (1 - k); return t < k ? m * t * t / (2 * k) : t > 1 - k ? 1 - m * (1 - t) ** 2 / (2 * k) : m * (t - k / 2); } };

(async () => {
  const br = await chromium.launch({ args: ['--force-color-profile=srgb', '--disable-frame-rate-limit', '--disable-gpu-vsync'] });
  const ctx = await br.newContext({ viewport: D.viewport, deviceScaleFactor: D.scale, isMobile: D.mobile, hasTouch: D.mobile });
  const p = await ctx.newPage(); p.on('pageerror', (e) => console.log('pageerror', e.message));
  await p.route('**/*', (r) => (r.request().method() === 'GET' ? r.continue() : r.abort()));   // look, never send
  /* J.VIDEOS: make.sh keeps a copy of each in which every frame can be jumped to, served here in ranges */
  if (J.VIDEOS) await p.route('**/*.mp4*', (r) => { const f = path.join(process.env.VDIR, path.basename(new URL(r.request().url()).pathname)), n = fs.statSync(f).size, m = /bytes=(\d+)-(\d*)/.exec(r.request().headers().range || 'bytes=0-');
    const s = +m[1], e = m[2] ? +m[2] : n - 1, body = Buffer.alloc(e - s + 1), h = fs.openSync(f); fs.readSync(h, body, 0, body.length, s); fs.closeSync(h);
    return r.fulfill({ status: 206, body, headers: { 'content-type': 'video/mp4', 'accept-ranges': 'bytes', 'content-range': `bytes ${s}-${e}/${n}` } }); });
  await p.addInitScript(clock); await p.goto(url); 
  /* some apps only draw after a few ticks: give them tiny ticks until the page and its photos are there */
  const pump = async (n, dt = 0) => { for (let i = 0; i < n; i++) { await p.evaluate((d) => window.__step(d), dt); await p.waitForTimeout(20); } };
  for (let i = 0; i < 200 && !(await p.$(J.READY)); i++) await pump(1, 8);
  if (!(await p.$(J.READY))) throw Error('page never showed ' + J.READY);
  await p.evaluate(async () => { const im = [...document.images]; im.forEach((i) => { i.loading = 'eager'; i.decoding = 'sync'; }); await document.fonts.ready; await Promise.all(im.map((i) => i.decode().catch(() => {}))); });
  await pump(20);
  await p.waitForFunction(() => [...document.querySelectorAll('video')].every((v) => !v.__on || v.readyState >= 3), null, { polling: 50 });
  /* J.FRAME = { sel, ready }: an embedded form. Wait until it is there and has stopped changing height */
  let form = null;
  if (J.FRAME) { const h = await p.waitForSelector(J.FRAME.sel, { state: 'attached' }); form = await h.contentFrame(); await form.waitForSelector(J.FRAME.ready, { timeout: 40000 });
    for (let i = 0, same = 0, was = 0; i < 400 && same < 60; i++) { await pump(1); const n = await h.evaluate((e) => e.offsetHeight); same = n === was ? same + 1 : 0; was = n; } }
  if (J.PREP) await p.evaluate(J.PREP);
  const top = (sel, al, n = 0) => p.evaluate(([sel, al, n]) => { const e = document.querySelector(sel); if (!e) throw Error('no ' + sel);
    let t = 0, o = e; while (o) { t += o.offsetTop; o = o.offsetParent; }        // layout position: ignores transforms and sticky
    const y = al ? t + e.offsetHeight - innerHeight : t; return Math.max(0, Math.min(y + n * innerHeight, document.documentElement.scrollHeight - innerHeight)); }, [sel, al, n]);
  const spot = async ([sel, fx, fy], inForm) => { if (!inForm) return spotIn(p, [sel, fx, fy]); const [ox, oy] = await spotIn(p, [J.FRAME.sel, 0, 0]), q = await spotIn(form, [sel, fx, fy]); return [q[0] + ox, q[1] + oy, q[2], q[3]]; };
  const spotIn = (w, [sel, fx, fy]) => w.evaluate(([sel, fx, fy]) => { const r = document.querySelector(sel).getBoundingClientRect(); return [r.left + r.width * fx, r.top + r.height * fy, r.width, r.height]; }, [sel, fx, fy]);
  for (let i = 0; i < -J.START * FPS; i++) await p.evaluate((d) => window.__step(d), 1000 / FPS);   // a page clock that starts early
  let y = 0, seg = null, cur = [D.viewport.width * .82, D.viewport.height * .8], typing = null, mv = null; const track = [], log = [];
  const acts = J.pointer.filter((x) => !x.only || x.only === dev).map((x) => ({ ...x }));
  for (let f = 0; f < N; f++) {
    const t = f / FPS; if (f >= b) break;
    if (t < J.START) { track.push(null); if (f >= a && f % every === 0) await shot(f); continue; }
    /* scroll */
    let sy = null; const k = D.scroll.find((s) => t >= s[0] && t < s[1]);
    if (k) { if (!seg || seg.k !== k) { seg = { k, y0: await p.evaluate(() => scrollY), y1: await top(...k[2]) }; log.push([k[2][0], Math.round(seg.y0), Math.round(seg.y1)]); }
      sy = y = seg.y0 + (seg.y1 - seg.y0) * ease[k[3]]((t - k[0]) / (k[1] - k[0])); }
    else if (seg) { sy = seg.y1; seg = null; }
    /* D.swipe = [from, to, box, pixels, ease]: a finger pushing a row sideways */
    for (const w of D.swipe || []) if (t >= w[0] && t < w[1] + 1 / FPS) { if (w.x0 == null) w.x0 = await p.evaluate((s) => document.querySelector(s).scrollLeft, w[2]);
      await p.evaluate(([s, x]) => { document.querySelector(s).scrollLeft = x; }, [w[2], w.x0 + w[3] * ease[w[4]](Math.min(1, (t - w[0]) / (w[1] - w[0])))]); }
    /* pointer: glides in over the last 0.7 s before it is due, along a slight arc */
    const act = acts.find((x) => !x.done && t >= x.at - (dev === 'mobile' ? .02 : .7));
    if (act) {
      if (!mv || mv.act !== act) mv = { act, from: cur, t0: t };
      const [tx, ty, w, h] = await spot(act.to, act.form), q = Math.min(1, (t - mv.t0) / Math.max(.01, act.at - mv.t0)), e = ease.inout(q);
      const arc = Math.sin(Math.PI * e) * 14; if (!act.hit) cur = [mv.from[0] + (tx - mv.from[0]) * e, mv.from[1] + (ty - mv.from[1]) * e - arc];
      if (act.tap && t >= act.tap && !act.hit) { act.hit = true; log.push([t.toFixed(2), 'tap', act.to[0], Math.round(cur[0]), Math.round(cur[1]), Math.round(w), Math.round(h)]);
        const ok = await p.evaluate(([x, y, s]) => { const e = document.elementFromPoint(x, y); return !!e && (!!e.closest(s) || !!e.querySelector(s)); }, [...cur, act.form ? J.FRAME.sel : act.to[0]]); if (!ok) log.push(['MISSED', act.to[0]]);
        { if (act.type) { await (act.form ? form : p).evaluate((s) => document.querySelector(s).focus({ preventScroll: true }), act.to[0]); typing = { s: act.type, i: 0, t: t + .18, cps: act.cps }; }
          else { await p.evaluate((s) => { const e = document.querySelector(s); if (e.type === 'submit') e.focus({ preventScroll: true }); e.click(); }, act.to[0]); } } }
      if (t >= (act.tap ? act.tap + .12 : act.at)) act.done = true;
    }
    if (!D.mobile) await p.mouse.move(cur[0], cur[1]);
    if (typing && t >= typing.t) { await p.keyboard.insertText(typing.s[typing.i++]); typing.t += 1 / typing.cps; if (typing.i >= typing.s.length) typing = null; }
    const near = Math.max(+a, Math.ceil(f / every) * every) - f;            // frames until the next one that is shot
    await p.evaluate(([dt, y, skip]) => { window.__skip3d = skip; return window.__step(dt, y); }, [1000 / FPS, sy, near > 2]);
    track.push([+cur[0].toFixed(2), +cur[1].toFixed(2)]);
    if (f >= a && f % every === 0) await shot(f);
  }
  async function shot(f) { await p.screenshot({ path: `${out}/${String(f).padStart(5, '0')}.jpg`, type: 'jpeg', quality: 94, caret: 'initial' }); }
  if (+b >= N) fs.writeFileSync(`${out}/track.json`, JSON.stringify(track));
  if (+b >= N) console.log(dev, log.map((l) => l.join(' ')).join('\n'));
  await br.close();
})().catch((e) => { console.error(e); process.exit(1); });
