/* kit2 — seek-safe UI-motion helpers for HyperFrames (GSAP). Sets window.KIT.
   Every helper adds tweens to the passed timeline `tl` at absolute time `t` (seconds).
   Never uses clocks or unseeded randomness. */
(function () {
  const BPM = window.LAUNCH_BPM || 126;     // set window.LAUNCH_BPM before kit2.js to change the grid
  const B = 60 / BPM;                       // 126 BPM: 21 beats = 10 s, 42 = 20 s, 63 = 30 s
  const T = (n) => +(n * B).toFixed(3);

  function rng(seed) {
    let a = seed >>> 0;
    return function () {
      a |= 0; a = (a + 0x6d2b79f5) | 0;
      let t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  /* ---------- text ---------- */
  // character typing into el (textContent)
  function type(tl, el, text, t, dur, ease) {
    const p = { v: 0 };
    el.textContent = "";
    tl.fromTo(p, { v: 0 }, { v: 1, duration: dur, ease: ease || "none",
      onUpdate() { el.textContent = text.slice(0, Math.round(p.v * text.length)); } }, t);
  }
  // split el's text into word spans (keeps spaces); returns spans
  function splitWords(el) {
    const words = el.textContent.split(/(\s+)/);
    el.textContent = "";
    const spans = [];
    words.forEach((w) => {
      if (/^\s+$/.test(w)) { el.appendChild(document.createTextNode(w)); return; }
      const s = document.createElement("span"); s.textContent = w; s.style.display = "inline-block"; el.appendChild(s); spans.push(s);
    });
    return spans;
  }
  function splitChars(el) {
    const txt = el.textContent; el.textContent = "";
    return Array.from(txt).map((c) => {
      const s = document.createElement("span"); s.textContent = c === " " ? " " : c; s.style.display = "inline-block"; el.appendChild(s); return s;
    });
  }
  // LLM-style streaming: words fade/blur in one after another
  function stream(tl, el, t, dur) {
    const spans = splitWords(el);
    tl.fromTo(spans, { opacity: 0, filter: "blur(6px)", y: 6 }, { opacity: 1, filter: "blur(0px)", y: 0, duration: 0.22, ease: "power2.out",
      stagger: { amount: Math.max(0.01, dur - 0.22) } }, t);
    return spans;
  }
  // big-word reveal: letters rise out of blur with a gradient sweep feel
  function blurReveal(tl, el, t, dur, opts) {
    const chars = splitChars(el);
    const o = opts || {};
    tl.fromTo(chars, { opacity: 0, filter: "blur(18px)", y: o.y ?? 30, scale: o.scale ?? 1.1 }, { opacity: 1, filter: "blur(0px)", y: 0, scale: 1,
      duration: o.charDur ?? 0.45, ease: "expo.out", stagger: { amount: Math.max(0.01, (dur ?? 0.5) - (o.charDur ?? 0.45)) } }, t);
    return chars;
  }
  // scramble to final text
  function scramble(tl, el, finalText, t, dur, charset) {
    const cs = charset || "abcdefghijklmnopqrstuvwxyz0123456789#%&*";
    const r = rng(finalText.length * 97 + 13);
    const noise = Array.from({ length: 64 }, () => cs[Math.floor(r() * cs.length)]);
    const p = { v: 0 };
    tl.fromTo(p, { v: 0 }, { v: 1, duration: dur, ease: "none", onUpdate() {
      const n = Math.floor(p.v * finalText.length);
      let s = finalText.slice(0, n);
      for (let i = n; i < finalText.length; i++) s += finalText[i] === " " ? " " : noise[(i * 7 + Math.floor(p.v * 40)) % noise.length];
      el.textContent = s;
    } }, t);
  }
  // "thinking…" shimmer: element needs class .shimmer (gradient text); sweeps background position
  function shimmer(tl, el, t, dur, cycles) {
    const n = cycles || Math.max(1, Math.round(dur / 0.9));
    tl.fromTo(el, { backgroundPosition: "200% 0" }, { backgroundPosition: "-200% 0", duration: dur / n, ease: "none", repeat: n - 1 }, t);
  }
  // number count
  function count(tl, el, from, to, t, dur, fmt, ease) {
    const p = { v: from };
    tl.fromTo(p, { v: from }, { v: to, duration: dur, ease: ease || "expo.out",
      onUpdate() { el.textContent = fmt ? fmt(p.v) : Math.round(p.v).toString(); } }, t);
  }
  function blink(tl, el, t, n, period) {
    const per = period || B;
    for (let i = 0; i < n; i++) { tl.set(el, { opacity: 0 }, t + i * per + per * 0.5); tl.set(el, { opacity: 1 }, t + (i + 1) * per); }
  }
  // code reveal: el contains child .ln lines; each line wipes in left→right
  function codeLines(tl, lines, t, perLine, gap) {
    lines.forEach((ln, i) => tl.fromTo(ln, { clipPath: "inset(0 100% 0 0)" }, { clipPath: "inset(0 0% 0 0)", duration: perLine, ease: "steps(" + Math.max(4, Math.round(perLine * 40)) + ")" }, t + i * (gap ?? perLine * 0.8)));
  }

  /* ---------- interaction ---------- */
  function press(tl, el, t, depth) {
    tl.to(el, { scale: depth || 0.92, duration: 0.07, ease: "power2.out" }, t);
    tl.to(el, { scale: 1, duration: 0.32, ease: "elastic.out(1.1,0.45)" }, t + 0.07);
  }
  // cursor along points: [[x,y,time], ...]; cursor tip is at element's top-left
  function cursorPath(tl, cur, pts) {
    tl.set(cur, { x: pts[0][0], y: pts[0][1] }, pts[0][2]);
    for (let i = 1; i < pts.length; i++) {
      const [x, y, tt] = pts[i], d = Math.max(0.05, tt - pts[i - 1][2]);
      tl.to(cur, { x, y, duration: d, ease: "power3.inOut" }, pts[i - 1][2]);
    }
  }
  function click(tl, cur, t) {
    tl.to(cur, { scale: 0.8, duration: 0.06, ease: "power2.out" }, t);
    tl.to(cur, { scale: 1, duration: 0.2, ease: "power2.out" }, t + 0.06);
  }
  // expanding ring at (x,y) inside parent (absolute coords)
  function ripple(tl, parent, x, y, t, color, size) {
    const r = document.createElement("div");
    const s = size || 90;
    Object.assign(r.style, { position: "absolute", left: x - s / 2 + "px", top: y - s / 2 + "px", width: s + "px", height: s + "px", borderRadius: "50%",
      border: `3px solid ${color || "#fff"}`, pointerEvents: "none", opacity: 0, zIndex: 60 });
    parent.appendChild(r);
    tl.fromTo(r, { scale: 0.3, opacity: 0.9 }, { scale: 1.8, opacity: 0, duration: 0.5, ease: "expo.out", immediateRender: false }, t);
    return r;
  }
  function toast(tl, el, t, hold) {
    tl.fromTo(el, { y: 60, opacity: 0, scale: 0.96 }, { y: 0, opacity: 1, scale: 1, duration: 0.4, ease: "expo.out" }, t);
    if (hold) tl.to(el, { y: -20, opacity: 0, duration: 0.25, ease: "power2.in" }, t + hold);
  }
  function progress(tl, bar, t, dur, to) {
    tl.fromTo(bar, { scaleX: 0, transformOrigin: "0% 50%" }, { scaleX: to ?? 1, duration: dur, ease: "power2.inOut" }, t);
  }

  /* ---------- generative backdrops (canvas) ---------- */
  // returns {draw(time)} ; bind with bindCanvas(tl, fx, t0, dur)
  function particles(canvas, opts) {
    const o = Object.assign({ mode: "stars", n: 600, seed: 3, color: "255,255,255", hue: null, speed: 1, cx: 0.5, cy: 0.5, radius: 0.36 }, opts || {});
    const ctx = canvas.getContext("2d"), W = canvas.width, H = canvas.height, r = rng(o.seed);
    const P = Array.from({ length: o.n }, () => ({ x: r(), y: r(), z: r(), a: r() * Math.PI * 2, s: 0.3 + r() * 1.4, k: r() }));
    function col(p, alpha) {
      if (o.hue) { const h = o.hue[0] + (o.hue[1] - o.hue[0]) * p.k; return `hsla(${h},90%,72%,${alpha})`; }
      return `rgba(${o.color},${alpha})`;
    }
    function draw(t) {
      ctx.clearRect(0, 0, W, H);
      const cx = W * o.cx, cy = H * o.cy;
      for (const p of P) {
        if (o.mode === "stars") {
          const x = ((p.x + t * 0.01 * o.speed * p.s) % 1) * W, y = p.y * H;
          const tw = 0.4 + 0.6 * Math.abs(Math.sin(t * 2 * p.s + p.a));
          ctx.fillStyle = col(p, 0.15 + 0.6 * p.z * tw); ctx.fillRect(x, y, 1 + p.z * 1.6, 1 + p.z * 1.6);
        } else if (o.mode === "warp") {
          const life = (p.z + t * 0.35 * o.speed) % 1, d = Math.pow(life, 2.2) * Math.hypot(W, H) * 0.7;
          const x = cx + Math.cos(p.a) * d, y = cy + Math.sin(p.a) * d, tail = 18 + 160 * life * life;
          ctx.strokeStyle = col(p, Math.min(1, life * 1.6)); ctx.lineWidth = 0.6 + 2 * life;
          ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x - Math.cos(p.a) * tail, y - Math.sin(p.a) * tail); ctx.stroke();
        } else if (o.mode === "sphere") {
          const lat = Math.asin(2 * p.y - 1), lon = p.a + t * 0.35 * o.speed;
          const R = Math.min(W, H) * o.radius * (0.92 + 0.08 * p.k);
          const x = Math.cos(lat) * Math.sin(lon), z = Math.cos(lat) * Math.cos(lon), y = Math.sin(lat);
          const a = 0.08 + 0.75 * Math.max(0, z);
          ctx.fillStyle = col(p, a); const s = 1 + 1.8 * Math.max(0, z);
          ctx.fillRect(cx + x * R, cy - y * R * 0.98, s, s);
        } else if (o.mode === "swirl") {
          const ang = p.a + t * (0.6 + p.s * 0.4) * o.speed, rad = (0.05 + p.z * 0.95) * Math.min(W, H) * o.radius * 1.4;
          const x = cx + Math.cos(ang) * rad * 1.35, y = cy + Math.sin(ang) * rad * 0.55;
          ctx.fillStyle = col(p, 0.15 + 0.7 * (1 - p.z)); const s = 1 + p.s;
          ctx.fillRect(x, y, s, s);
        } else if (o.mode === "rise") {
          const y = (1 - ((p.y + t * 0.05 * o.speed * p.s) % 1)) * H, x = p.x * W + Math.sin(t + p.a) * 12;
          ctx.fillStyle = col(p, 0.1 + 0.5 * p.z); ctx.beginPath(); ctx.arc(x, y, 1 + p.z * 2.5, 0, 6.283); ctx.fill();
        }
      }
    }
    return { draw };
  }
  function bindCanvas(tl, fx, t0, dur) {
    const p = { t: 0 };
    tl.fromTo(p, { t: 0 }, { t: dur, duration: dur, ease: "none", onUpdate() { fx.draw(p.t); } }, t0);
    fx.draw(0);
  }
  // waveform: bars = array of elements; animates heights deterministically for dur
  function waveform(tl, bars, t0, dur, amp, seed) {
    const r = rng(seed || 5), ph = bars.map(() => r() * 6.28), fq = bars.map(() => 3 + r() * 6);
    const p = { t: 0 };
    tl.fromTo(p, { t: 0 }, { t: dur, duration: dur, ease: "none", onUpdate() {
      bars.forEach((b, i) => {
        const env = Math.sin(Math.PI * Math.min(1, p.t / dur));
        const v = 0.15 + 0.85 * Math.abs(Math.sin(p.t * fq[i] + ph[i]) * Math.sin(p.t * 1.7 + i * 0.4)) * env * (amp ?? 1);
        b.style.transform = `scaleY(${v.toFixed(3)})`;
      });
    } }, t0);
  }

  // film grain on an element with a noise background
  function grain(tl, el, dur, seed) {
    const r = rng(seed || 7), steps = Math.floor(dur * 24);
    for (let i = 0; i < steps; i++) tl.set(el, { backgroundPosition: `${Math.floor(r() * 400)}px ${Math.floor(r() * 400)}px` }, i / 24);
  }

  window.KIT = { B, T, rng, type, splitWords, splitChars, stream, blurReveal, scramble, shimmer, count, blink, codeLines,
    press, cursorPath, click, ripple, toast, progress, particles, bindCanvas, waveform, grain };
})();
