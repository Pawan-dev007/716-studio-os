/* snow.js - the full-screen snow layer: it piles up on the UI, buries it, gets plowed, and settles for the end card.
   draw(beat, seconds) is pure. LV is shared with film.js so DOM and canvas agree on positions. */
window.makeSnow = function (canvas, logo) {
  const g = canvas.getContext("2d"), W = 1080, H = 1920, TAU = Math.PI * 2, rng = KIT.rng;
  const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), sm = (a, b, x) => { x = cl((x - a) / (b - a)); return x * x * (3 - 2 * x); }, lin = (a, b, x) => cl((x - a) / (b - a)), lerp = (a, b, k) => a + (b - a) * k;
  const off = (w, h, fn) => { const c = document.createElement("canvas"); c.width = w; c.height = h; fn(c.getContext("2d")); return c; };
  const disc = (c, x, y, r) => { c.beginPath(); c.arc(x, y, Math.max(0, r), 0, TAU); c.fill(); };
  const rr = (x, y, w, h, r) => { g.beginPath(); g.roundRect(x, y, w, h, r); };
  const R = (seed, n, k) => { const r = rng(seed); return Array.from({ length: n }, () => Array.from({ length: k }, () => r())); };

  const FIELD = off(W, H, (c) => { const r = rng(5); c.fillStyle = "#EDF3F8"; c.fillRect(0, 0, W, H);
    for (let i = 0; i < 150; i++) { const x = r() * W, y = r() * H, q = 90 + r() * 260, a = c.createRadialGradient(x, y, 0, x, y, q); a.addColorStop(0, i % 2 ? "rgba(255,255,255,.7)" : "rgba(168,194,220,.26)"); a.addColorStop(1, "rgba(255,255,255,0)"); c.fillStyle = a; c.fillRect(x - q, y - q, q * 2, q * 2); }
    for (let i = 0; i < 5000; i++) { c.fillStyle = i % 3 ? "rgba(255,255,255,.95)" : "rgba(140,172,204,.45)"; const s = 1.5 + r() * 2.5; c.fillRect(r() * W, r() * H, s, s); } });
  const PUFF = off(200, 200, (c) => { let a = c.createRadialGradient(118, 124, 10, 100, 100, 98); a.addColorStop(0, "#EAF1F7"); a.addColorStop(.72, "#D6E2ED"); a.addColorStop(.93, "#C6D6E4"); a.addColorStop(1, "rgba(198,214,228,0)"); c.fillStyle = a; disc(c, 100, 100, 98); a = c.createRadialGradient(72, 66, 4, 84, 80, 92); a.addColorStop(0, "#FFFFFF"); a.addColorStop(.55, "rgba(252,254,255,.95)"); a.addColorStop(1, "rgba(240,246,251,0)"); c.fillStyle = a; disc(c, 100, 100, 98); });
  const puff = (x, y, r) => { if (r > .5) g.drawImage(PUFF, x - r, y - r, r * 2, r * 2); };
  const ASPH = off(W, H, (c) => { const r = rng(6); c.fillStyle = "#3C4044"; c.fillRect(0, 0, W, H); for (let i = 0; i < 26000; i++) { c.fillStyle = ["#4C5155", "#303438", "#5C6166", "#43484C", "#6E747A"][(r() * 5) | 0]; const s = 1.5 + r() * 3.4; c.fillRect(r() * W, r() * H, s, s); }
    c.filter = "blur(26px)"; c.fillStyle = "rgba(255,255,255,.045)"; c.fillRect(250, 0, 120, H); c.fillRect(710, 0, 120, H); c.filter = "none";
    for (let i = 0; i < 90; i++) { c.fillStyle = `rgba(235,243,250,${.10 + r() * .25})`; const x = 130 + r() * 820; c.fillRect(x, r() * H, 2 + r() * 3, 40 + r() * 190); } });
  const FL = R(9, 300, 4), LP = R(10, 220, 4), CR = R(11, 90, 4);

  const LV = { card: { x: 72, y: 612, w: 936, h: 590 },
    top: (b) => (b < 27 ? (b < 4.5 ? lerp(1770, 1526, sm(-1, 4.5, b)) : b < 7.7 ? lerp(1526, 1470, sm(4.5, 7.7, b)) : lerp(1470, -330, Math.pow(lin(7.7, 9.15, b), 1.9))) : lerp(2050, -330, Math.pow(lin(26.7, 27.9, b), 1.3))),
    blade: (b) => (b < 10 ? -500 : -160 + 3900 * Math.pow(lin(10, 13.7, b), 1.12)) };
  const crest = (x, b) => 30 * Math.sin(x * .0062 + 1.1 + b * .05) + 15 * Math.sin(x * .017 + 2.2) + 6 * Math.sin(x * .041);

  function heap(top, b, seed) {
    if (top > H + 60) return; g.save(); g.beginPath(); g.moveTo(0, H); for (let x = 0; x <= W; x += 20) g.lineTo(x, top + crest(x, b)); g.lineTo(W, H); g.closePath(); g.save(); g.shadowColor = "rgba(10,24,50,.35)"; g.shadowBlur = 40; g.shadowOffsetY = -8; g.fillStyle = "#EDF3F8"; g.fill(); g.restore(); g.clip(); g.drawImage(FIELD, 0, 0);
    const q = g.createLinearGradient(0, top - 40, 0, top + 380); q.addColorStop(0, "rgba(255,255,255,.95)"); q.addColorStop(.35, "rgba(214,227,240,.55)"); q.addColorStop(1, "rgba(214,227,240,0)"); g.fillStyle = q; g.fillRect(0, top - 60, W, 460); g.restore();
    for (let i = 0; i < 58; i++) { const c = CR[(i + seed) % 90], x = i / 57 * W, r = 18 + c[2] * c[2] * 58; puff(x + c[0] * 26 - 13, top + crest(x, b) + r * .62 + c[1] * 10, r); }
    const m = g.createLinearGradient(0, top + 30, 0, top + 170); m.addColorStop(0, "rgba(243,247,250,0)"); m.addColorStop(.6, "rgba(243,247,250,.9)"); m.addColorStop(1, "rgba(243,247,250,0)"); g.fillStyle = m; g.fillRect(0, top + 30, W, 140);
  }
  /* zones: boxes [x0,y0,x1,y1] where text sits; flakes fade out inside them */
  const calm = (x, y, zs) => { let k = 1; for (const z of zs || []) { const d = Math.max(z[0] - x, x - z[2], z[1] - y, y - z[3]); k = Math.min(k, cl(d / 50, .06)); } return k; };
  function flakes(time, amt, dark, wind, zs) { for (const p of FL) { if (p[2] > amt) continue; const z = .25 + p[3] * .75, y = ((p[1] + time * .24 * (.45 + z)) % 1) * 2020 - 50, x = ((p[0] + time * (.03 + wind) * z + .014 * Math.sin(time * 1.7 + p[2] * 20)) % 1) * 1180 - 50; g.globalAlpha = (dark ? .45 + .5 * z : .30 + .4 * z) * calm(x, y, zs); g.fillStyle = dark ? "#FFFFFF" : "#B7CDE1"; disc(g, x, y, 2 + z * z * 11); } g.globalAlpha = 1; }

  function truck(blade, b) {
    const jig = Math.sin(b * 23) * .35; g.save(); g.translate(540 + jig * 2, blade); g.scale(5.12, 5.12); g.translate(0, -132);
    const box = (x, y, w, h, r, c) => { g.fillStyle = c; rr(x, y, w, h, r); g.fill(); };
    g.save(); g.filter = "blur(26px)"; g.fillStyle = "rgba(5,12,20,.6)"; rr(-36, -100, 92, 214, 16); g.fill(); g.restore();
    for (const [x, y] of [[-47, -72], [35, -72], [-47, 47], [35, 47]]) { box(x, y, 12, 41, 4, "#15181A"); g.strokeStyle = "#2C3135"; g.lineWidth = 1; for (let k = 3; k < 41; k += 5) { g.beginPath(); g.moveTo(x, y + k); g.lineTo(x + 12, y + k); g.stroke(); } }
    let q = g.createLinearGradient(-42, 0, 42, 0); q.addColorStop(0, "#54B04C"); q.addColorStop(.12, "#3C9A3B"); q.addColorStop(.55, "#2F8433"); q.addColorStop(1, "#1C5A23"); g.fillStyle = q; rr(-42, -104, 84, 206, 15); g.fill();
    g.strokeStyle = "rgba(0,0,0,.28)"; g.lineWidth = .8; rr(-40.5, -102.5, 81, 203, 14); g.stroke();
    /* bed, salt spreader, logo on the cover */
    box(-35, -98, 70, 84, 5, "#12301A"); box(-32, -95, 64, 78, 4, "#F3F0E7"); if (logo.complete && logo.naturalWidth) g.drawImage(logo, -27, -78, 54, 54 * logo.naturalHeight / logo.naturalWidth);
    g.fillStyle = "rgba(255,255,255,.9)"; for (let i = 0; i < 16; i++) disc(g, -30 + CR[i][0] * 60, -95 + CR[i][1] * 8, 1.6 + CR[i][2] * 3.2);
    /* cab */
    box(-37, -10, 74, 70, 12, "#0F2416"); q = g.createLinearGradient(-30, 0, 30, 40); q.addColorStop(0, "#4BAA46"); q.addColorStop(1, "#27742C"); g.fillStyle = q; rr(-31, 0, 62, 40, 8); g.fill();
    box(-28, -8, 56, 7, 3, "#7FA9BC"); q = g.createLinearGradient(-30, 42, 24, 58); q.addColorStop(0, "#CBE6F1"); q.addColorStop(.5, "#8DBACD"); q.addColorStop(1, "#5E90A6"); g.fillStyle = q; g.beginPath(); g.moveTo(-29, 42); g.lineTo(29, 42); g.lineTo(33, 57); g.quadraticCurveTo(0, 62, -33, 57); g.closePath(); g.fill();
    g.strokeStyle = "#1b2a2e"; g.lineWidth = 1.1; const wp = Math.sin(b * Math.PI) * 7; g.beginPath(); g.moveTo(-14, 58); g.lineTo(-20 + wp, 45); g.moveTo(10, 58); g.lineTo(4 + wp, 45); g.stroke();
    box(-55, 36, 13, 9, 3, "#1F6A28"); box(42, 36, 13, 9, 3, "#1F6A28");
    /* hood, lights */
    g.strokeStyle = "rgba(0,0,0,.22)"; g.lineWidth = 1; g.beginPath(); g.moveTo(-24, 64); g.lineTo(-20, 95); g.moveTo(24, 64); g.lineTo(20, 95); g.stroke(); g.fillStyle = "rgba(255,255,255,.16)"; rr(-34, 64, 8, 32, 4); g.fill(); box(-18, 97, 36, 5, 2, "#1a1e20");
    box(-38, 95, 15, 7, 3, "#FFF7DA"); box(23, 95, 15, 7, 3, "#FFF7DA");
    const on = .5 + .5 * Math.sin(b * TAU); box(-21, 13, 42, 11, 5.5, on > .5 ? "#FFD071" : "#E28A1C"); g.save(); g.globalCompositeOperation = "screen"; q = g.createRadialGradient(0, 18, 2, 0, 18, 62); q.addColorStop(0, `rgba(255,180,60,${.75 * on})`); q.addColorStop(1, "rgba(0,0,0,0)"); g.fillStyle = q; g.fillRect(-62, -44, 124, 124); g.restore();
    /* arms + blade */
    box(-23, 100, 7, 22, 2, "#2E3336"); box(16, 100, 7, 22, 2, "#2E3336"); g.fillStyle = "#454B4F"; g.fillRect(-5, 100, 10, 20);
    q = g.createLinearGradient(0, 112, 0, 139); q.addColorStop(0, "#FFC27A"); q.addColorStop(.3, "#EE8F35"); q.addColorStop(.7, "#D4721A"); q.addColorStop(1, "#7E400C"); g.fillStyle = q; g.beginPath(); g.moveTo(-88, 122); g.quadraticCurveTo(0, 106, 88, 122); g.lineTo(90, 137); g.quadraticCurveTo(0, 121, -90, 137); g.closePath(); g.fill();
    g.strokeStyle = "rgba(90,40,5,.45)"; g.lineWidth = 1.2; for (let x = -66; x <= 66; x += 22) { const o = -12 * (1 - (x / 88) * (x / 88)); g.beginPath(); g.moveTo(x, 122 + o * .66); g.lineTo(x, 135 + o * .66); g.stroke(); }
    g.restore();
  }

  function draw(b, time) {
    g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.clearRect(0, 0, W, H);
    if (b < 10) {
      const top = LV.top(b), C = LV.card; flakes(time * (1 + .0 * b), .55 + .45 * sm(0, 6, b), true, .05 * sm(5, 8, b), [[60, 214, 860, 560], [90, 640, 990, 1180], [84, 1240, 996, 1440]]);
      /* snow settling on the weather card */
      const th = 64 * sm(.7, 7.5, b); if (th > 1 && top > C.y - 80) { g.save(); g.beginPath(); g.moveTo(C.x + 6, C.y + 26); for (let x = 0; x <= C.w; x += 13) { const e = Math.pow(Math.sin(Math.PI * cl(x / C.w)), .32); g.lineTo(C.x + x, C.y + 14 - th * e * (.8 + .22 * Math.sin(x * .021 + 2) + .1 * Math.sin(x * .06))); } g.lineTo(C.x + C.w - 6, C.y + 26); g.quadraticCurveTo(C.x + C.w / 2, C.y + 12, C.x + 6, C.y + 26); g.closePath(); const q = g.createLinearGradient(0, C.y - 60, 0, C.y + 26); q.addColorStop(0, "#FFFFFF"); q.addColorStop(.6, "#EDF4FA"); q.addColorStop(1, "#BFD2E4"); g.fillStyle = q; g.shadowColor = "rgba(5,12,30,.45)"; g.shadowBlur = 14; g.shadowOffsetY = 8; g.fill(); g.restore(); }
      heap(top, b, 0);
      const l = b - 4.92; if (l > 0 && l < 1.6) for (let i = 0; i < 46; i++) { const c = LP[i], u = l / (1 + c[3] * .6); if (u > 1) continue; g.globalAlpha = 1 - u; puff(110 + c[0] * 860 + (c[1] - .5) * 260 * u, 1476 - (60 + 240 * c[2]) * u * (1.5 - u) + 160 * u * u, 7 + c[3] * 17); } g.globalAlpha = 1;
      if (b > 9.15) g.drawImage(FIELD, 0, 0);
    } else if (b < 16.2) {
      const bl = LV.blade(b), x0 = 88, x1 = 992;
      if (bl < H + 300) { g.save(); g.beginPath(); g.rect(0, Math.max(0, bl - 26), W, H); g.clip(); g.drawImage(FIELD, 0, 0); g.restore(); }
      /* side strips stay white */
      for (const s of [0, 1]) { const end = Math.min(H, bl); if (end <= 0) break; g.save(); g.beginPath(); const e = (y) => (s ? x1 : x0) + 13 * Math.sin(y * .013 + s) + 7 * Math.sin(y * .037 + 2 * s); g.moveTo(s ? W : 0, -10); for (let y = -10; y <= end; y += 24) g.lineTo(e(y), y); g.lineTo(s ? W : 0, end); g.closePath(); g.shadowColor = "rgba(5,10,18,.6)"; g.shadowBlur = 22; g.shadowOffsetX = s ? -4 : 9; g.fillStyle = "#EDF3F8"; g.fill(); g.clip(); g.shadowColor = "transparent"; g.drawImage(FIELD, 0, 0); g.restore(); }
      for (let i = 0; i < 150; i++) { const y = (i * 1.0 / 150) * 2020 - 40; if (y > bl - 30) break; const c = LP[i], d = LP[(i + 70) % 220], k = cl((bl - y) / 160, .4, 1); puff(x0 - 34 + c[0] * 52, y + c[1] * 30, (20 + c[2] * c[2] * 46) * k); puff(x1 + 34 - d[0] * 52, y + d[1] * 30, (20 + d[2] * d[2] * 46) * k); }
      if (bl < H + 400) { const gr = cl((bl + 100) / 1700); for (let i = 0; i < 70; i++) { const c = LP[i + 100], u = i / 69 - .5, bow = 1 - 4 * u * u; puff(540 + u * 990 + Math.sin(b * 9 + i) * 7, bl + 34 + bow * (26 + gr * 150) * c[1] + c[0] * 26, 34 + gr * 52 * (.5 + c[2]) + c[3] * 16); }
        for (let i = 0; i < 110; i++) { const c = LP[i], p = (c[0] + b * 1.25) % 1, sd = i % 2 ? 1 : -1; g.globalAlpha = (1 - p) * .95; puff(540 + sd * (330 + p * 330 * (.4 + c[1])), bl + 50 - p * 240 * c[2] + p * 160 * c[3], 6 + c[3] * 24 * (1 - p * .5)); } g.globalAlpha = 1; }
      if (bl - 1300 < H) truck(bl, b);
      flakes(time, .16, true, 0, [[150, 640, 930, 1120]]);
    } else if (b > 26.6) {
      const top = LV.top(b);
      if (b < 27.95) { flakes(time * 1.4, sm(26.4, 27.4, b), true, .06); heap(top, b, 20); }
      if (b > 27.6) { g.globalAlpha = sm(27.6, 28.1, b); const q = g.createLinearGradient(0, 0, 0, H); q.addColorStop(0, "#E3ECF4"); q.addColorStop(.5, "#F6FAFC"); q.addColorStop(1, "#E9F1F7"); g.fillStyle = q; g.fillRect(0, 0, W, H); g.save(); const a = g.globalAlpha; flakes(time, .42, false, 0, [[70, 260, 1010, 780], [120, 800, 960, 1540]]); g.globalAlpha = a; heap(lerp(2050, 1660, 1 - Math.pow(1 - lin(27.7, 28.6, b), 3)), 27.9, 40); g.restore(); g.globalAlpha = 1; }
    }
  }
  /* the little drift the shovel is planted in */
  const mound = (c) => { for (const [n, lift] of [[9, 0], [12, 22], [10, 46]]) { const o = Array.from({ length: n }, (_, i) => i).sort((a, b) => LP[a + n][0] - LP[b + n][0]); for (const i of o) { const p = LP[i + lift], u = i / (n - 1) - .5, h = 1 - 4 * u * u, r = 24 + p[2] * 18 + 22 * h; c.drawImage(PUFF, 230 + u * (300 + lift * 1.6) + (p[0] - .5) * 24 - r, 62 + lift + (1 - h) * (46 - lift * .6) - r + p[1] * 10, r * 2, r * 2); } } };
  return { draw, LV, ASPH, mound };
};
