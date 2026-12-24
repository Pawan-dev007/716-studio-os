/* yard.js - the top-down property from one-crew-all-year, in winter, full bleed. draw(state) is pure.
   World is 960x960 with M px of bleed on every side. Deterministic: KIT.rng only. */
window.makeYard = function (canvas, logo) {
  const ctx = canvas.getContext("2d"), W = canvas.width, H = canvas.height, S = 960, M = 540, F = S + M * 2, Q = 1.3, TAU = Math.PI * 2;
  const rng = KIT.rng, cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
  const sm = (a, b, x) => { x = cl((x - a) / (b - a)); return x * x * (3 - 2 * x); };
  const lin = (a, b, x) => cl((x - a) / (b - a)), lerp = (a, b, k) => a + (b - a) * k;
  const hex = (h) => [1, 3, 5].map((i) => parseInt(h.substr(i, 2), 16));
  const mix = (a, b, k) => { a = hex(a); b = hex(b); return `rgb(${a.map((v, i) => Math.round(lerp(v, b[i], k))).join()})`; };
  const off = (w, h, fn) => { const c = document.createElement("canvas"); c.width = w; c.height = h; const g = c.getContext("2d"); fn(g); return c; };
  const world = (fn) => off(F * Q, F * Q, (g) => { g.scale(Q, Q); g.translate(M, M); fn(g); });
  const blit = (g, im) => g.drawImage(im, -M, -M, F, F);
  const rr = (g, x, y, w, h, r) => { g.beginPath(); g.roundRect(x, y, w, h, r); };
  const disc = (g, x, y, r) => { g.beginPath(); g.arc(x, y, Math.max(0, r), 0, TAU); g.fill(); };

  /* ---------- geometry ---------- */
  const DX0 = 562, DX1 = 738, DY0 = 392;
  const drive = (g) => { g.beginPath(); g.moveTo(DX0, DY0); g.lineTo(DX1, DY0); g.lineTo(DX1, 838); g.quadraticCurveTo(DX1 + 4, 872, DX1 + 34, 882); g.lineTo(DX0 - 34, 882); g.quadraticCurveTo(DX0 - 4, 872, DX0, 838); g.closePath(); };
  const walk = (g) => { g.beginPath(); g.moveTo(247, 380); g.lineTo(247, 440); g.quadraticCurveTo(247, 494, 300, 494); g.lineTo(DX0, 494); g.lineTo(DX0, 448); g.lineTo(312, 448); g.quadraticCurveTo(293, 448, 293, 430); g.lineTo(293, 380); g.closePath(); };
  const beds = [
    (g) => { g.moveTo(56, 372); g.lineTo(236, 372); g.lineTo(236, 424); g.bezierCurveTo(200, 462, 160, 424, 122, 446); g.bezierCurveTo(90, 462, 52, 440, 56, 372); },
    (g) => { g.moveTo(304, 372); g.lineTo(540, 372); g.lineTo(540, 426); g.bezierCurveTo(500, 446, 470, 412, 428, 428); g.bezierCurveTo(384, 446, 330, 440, 304, 420); g.closePath(); },
    (g) => { g.moveTo(286, 655); g.bezierCurveTo(290, 720, 220, 752, 160, 742); g.bezierCurveTo(84, 738, 50, 690, 58, 640); g.bezierCurveTo(70, 574, 150, 556, 206, 572); g.bezierCurveTo(256, 584, 284, 610, 286, 655); },
    (g) => { g.moveTo(792, 420); g.bezierCurveTo(850, 396, 930, 430, 934, 500); g.bezierCurveTo(938, 566, 880, 600, 832, 578); g.bezierCurveTo(786, 556, 766, 446, 792, 420); },
  ];
  const TREES = [ { x: 168, y: 656, r: 112, s: 3 }, { x: 884, y: 716, r: 82, s: 8 }, { x: 24, y: 70, r: 104, s: 5 }, { x: 900, y: 84, r: 92, s: 9, ever: 1 }, { x: -70, y: 470, r: 96, s: 12 }, { x: 1050, y: 330, r: 100, s: 15 } ];

  /* ---------- static textures ---------- */
  const grass = (base, tones, seed, n, len) => world((g) => {
    const r = rng(seed); g.fillStyle = base; g.fillRect(-M, -M, F, F);
    for (let i = 0; i < 90; i++) { const x = r() * F - M, y = r() * F - M, R = 60 + r() * 140, q = g.createRadialGradient(x, y, 0, x, y, R); q.addColorStop(0, tones[i % tones.length] + "40"); q.addColorStop(1, tones[i % tones.length] + "00"); g.fillStyle = q; g.fillRect(x - R, y - R, R * 2, R * 2); }
    g.lineWidth = 1.5; g.lineCap = "round";
    for (let i = 0; i < n; i++) { const x = r() * F - M, y = r() * F - M, a = -1.2 + r() * .9, l = len * (.5 + r()); g.strokeStyle = tones[(r() * tones.length) | 0] + "88"; g.beginPath(); g.moveTo(x, y); g.lineTo(x + Math.cos(a) * l, y + Math.sin(a) * l); g.stroke(); }
  });
  const G_DULL = grass("#8C9159", ["#7A7F49", "#9DA068", "#A39A66", "#6F7844"], 21, 15000, 8);
  const HARD = world((g) => {           // driveway, walk, sidewalk, street
    const r = rng(41), spk = (x0, y0, w, h, n, c) => { for (let i = 0; i < n; i++) { g.fillStyle = c[(r() * c.length) | 0]; g.fillRect(x0 + r() * w, y0 + r() * h, 1.6, 1.6); } };
    g.fillStyle = "#CFC8B8"; g.fillRect(-M, 798, F, 42);
    g.strokeStyle = "#A9A291"; g.lineWidth = 2; for (let x = -M; x < S + M; x += 62) { g.beginPath(); g.moveTo(x, 798); g.lineTo(x, 840); g.stroke(); }
    g.fillStyle = "#BDB7A8"; g.fillRect(-M, 868, F, 13);
    g.fillStyle = "#54585C"; g.fillRect(-M, 881, F, 320); spk(-M, 881, F, 310, 12000, ["#6A6E72", "#474B4F", "#7C8084"]);
    g.fillStyle = "#E9C24A"; for (let x = -M; x < S + M; x += 120) g.fillRect(x, 1030, 68, 8);
    g.save(); drive(g); g.fillStyle = "#4A4E52"; g.fill(); g.clip(); spk(500, 380, 300, 510, 9000, ["#5C6064", "#3E4246", "#6B6F73"]);
    g.strokeStyle = "#5A5E62"; g.lineWidth = 26; g.globalAlpha = .35; for (const x of [612, 688]) { g.beginPath(); g.moveTo(x, 390); g.lineTo(x, 890); g.stroke(); } g.restore();
    drive(g); g.strokeStyle = "#8E8878"; g.lineWidth = 3; g.stroke();
    g.save(); walk(g); g.fillStyle = "#C9BFA9"; g.fill(); g.clip(); g.strokeStyle = "#A2977F"; g.lineWidth = 2;
    for (let y = 380, k = 0; y < 500; y += 19, k++) { g.beginPath(); g.moveTo(240, y); g.lineTo(570, y); g.stroke(); for (let x = 240 + (k % 2) * 17; x < 570; x += 34) { g.beginPath(); g.moveTo(x, y); g.lineTo(x, y + 19); g.stroke(); } } g.restore();
  });
  const bedPath = (g) => { g.beginPath(); beds.forEach((f) => { f(g); g.closePath(); }); };
  const BED_OLD = world((g) => { const r = rng(51); g.save(); bedPath(g); g.shadowColor = "#7d7a50"; g.shadowBlur = 16; g.fillStyle = "#94865F"; g.fill(); g.shadowBlur = 0; g.clip();
    for (let i = 0; i < 2600; i++) { const x = r() * S, y = 360 + r() * 400; g.save(); g.translate(x, y); g.rotate(r() * TAU); g.fillStyle = ["#7B6A46", "#A8986B", "#6C6440", "#B59C62", "#86794E"][(r() * 5) | 0]; g.fillRect(-7, -1.5, 5 + r() * 12, 3); g.restore(); } g.restore(); });
  const SNOW = world((g) => { const r = rng(61); g.fillStyle = "#EDF3F8"; g.fillRect(-M, -M, F, F);
    for (let i = 0; i < 460; i++) { const x = r() * F - M, y = r() * F - M, R = 40 + r() * 110; let q = g.createRadialGradient(x, y, 0, x, y, R); q.addColorStop(0, i % 2 ? "rgba(255,255,255,.65)" : "rgba(170,195,220,.28)"); q.addColorStop(1, "rgba(255,255,255,0)"); g.fillStyle = q; g.fillRect(x - R, y - R, R * 2, R * 2); }
    g.filter = "blur(5px)"; g.lineWidth = 9; g.strokeStyle = "rgba(140,170,202,.42)"; drive(g); g.stroke(); g.strokeStyle = "rgba(140,170,202,.3)"; walk(g); g.stroke(); bedPath(g); g.stroke();
    g.fillStyle = "rgba(140,170,202,.34)"; g.fillRect(-M, 870, F, 10); g.fillRect(-M, 1200, F, 10); g.fillRect(-M, 1262, F, 7); g.filter = "none";
    for (let i = 0; i < 5200; i++) { g.fillStyle = i % 3 ? "rgba(255,255,255,.9)" : "rgba(150,180,210,.5)"; g.fillRect(r() * F - M, r() * F - M, 2, 2); } });

  const roofShape = (g) => { g.beginPath(); g.rect(64, 104, 486, 280); g.rect(526, 148, 248, 252); };
  const HOUSE = world((g) => {
    g.save(); g.shadowColor = "rgba(16,30,14,.5)"; g.shadowBlur = 26; g.shadowOffsetX = 24; g.shadowOffsetY = 28; g.fillStyle = "#555"; roofShape(g); g.fill(); g.restore();
    const facet = (pts, c, dir) => { g.save(); g.beginPath(); pts.forEach((p, i) => (i ? g.lineTo(...p) : g.moveTo(...p))); g.closePath(); g.fillStyle = c; g.fill(); g.clip(); g.strokeStyle = "rgba(0,0,0,.13)"; g.lineWidth = 2; for (let k = 90; k < 800; k += 13) { g.beginPath(); if (dir) { g.moveTo(k, 90); g.lineTo(k, 420); } else { g.moveTo(40, k); g.lineTo(800, k); } g.stroke(); } g.restore(); };
    facet([[64, 104], [550, 104], [420, 244], [194, 244]], "#7E868E"); facet([[64, 104], [194, 244], [64, 384]], "#8D959C", 1);
    facet([[550, 104], [550, 384], [420, 244]], "#565D65", 1); facet([[64, 384], [194, 244], [420, 244], [550, 384]], "#676E76");
    facet([[526, 148], [650, 148], [650, 400], [526, 400]], "#868E95", 1); facet([[650, 148], [774, 148], [774, 400], [650, 400]], "#5B626A", 1);
    g.strokeStyle = "#A9B0B6"; g.lineWidth = 5; g.lineCap = "round"; g.beginPath(); g.moveTo(194, 244); g.lineTo(420, 244); g.moveTo(650, 150); g.lineTo(650, 398);
    [[64, 104], [64, 384]].forEach((p) => { g.moveTo(...p); g.lineTo(194, 244); }); [[526, 128], [526, 360]].forEach((p) => { g.moveTo(...p); g.lineTo(420, 244); }); g.stroke();
    g.strokeStyle = "#F4F1E8"; g.lineWidth = 6; g.lineCap = "butt"; g.strokeRect(526, 148, 248, 252); g.beginPath(); g.moveTo(526, 384); g.lineTo(64, 384); g.lineTo(64, 104); g.lineTo(550, 104); g.lineTo(550, 148); g.stroke();
    g.fillStyle = "rgba(0,0,0,.3)"; g.fillRect(318, 178, 54, 46); g.fillStyle = "#9A5B42"; g.fillRect(306, 164, 52, 46); g.fillStyle = "#3b2a22"; g.fillRect(318, 175, 28, 24);
    g.save(); g.shadowColor = "rgba(16,30,14,.45)"; g.shadowBlur = 14; g.shadowOffsetX = 9; g.shadowOffsetY = 11; g.fillStyle = "#747B83"; g.fillRect(222, 372, 96, 42); g.restore(); g.strokeStyle = "#F4F1E8"; g.lineWidth = 5; g.strokeRect(222, 372, 96, 42);
  });
  const ROOFSNOW = world((g) => { const r = rng(71); g.save(); g.beginPath(); g.roundRect(68, 108, 460, 272, 20); g.roundRect(530, 152, 240, 244, 20); g.roundRect(225, 370, 90, 41, 12); g.clip(); g.fillStyle = "#F7FAFC"; g.fillRect(40, 80, 760, 350);
    const f = (p, c) => { g.beginPath(); p.forEach((q, i) => (i ? g.lineTo(...q) : g.moveTo(...q))); g.fillStyle = c; g.fill(); };
    g.filter = "blur(7px)"; f([[550, 104], [550, 384], [420, 244]], "#CBDAE7"); f([[64, 384], [194, 244], [420, 244], [550, 384]], "#DFE9F1"); f([[650, 148], [774, 148], [774, 400], [650, 400]], "#CEDCE8"); g.filter = "none";
    for (let i = 0; i < 700; i++) { g.fillStyle = "rgba(160,186,212,.5)"; g.fillRect(60 + r() * 720, 100 + r() * 310, 2, 2); } g.restore(); });

  /* ---------- plants ---------- */
  const blobs = TREES.map((T) => { const r = rng(T.s * 77); return Array.from({ length: 78 }, (_, i) => { const a = r() * TAU, d = Math.sqrt(i / 78) * T.r * .84; return { x: Math.cos(a) * d, y: Math.sin(a) * d, r: T.r * (.17 + r() * .15), k: r(), c: r() }; }).sort((a, b) => (b.x * b.x + b.y * b.y) - (a.x * a.x + a.y * a.y)); });
  const limbs = TREES.map((T) => { const r = rng(T.s * 13), out = []; const go = (x, y, a, l, w, d) => { const x2 = x + Math.cos(a) * l, y2 = y + Math.sin(a) * l; out.push([x, y, x2, y2, w]); if (d < 3) for (let i = 0; i < 2 + (d < 1); i++) go(x2, y2, a + (r() - .5) * 1.5, l * (.62 + r() * .2), w * .6, d + 1); }; for (let i = 0; i < 7; i++) go(0, 0, i / 7 * TAU + r() * .5, T.r * .36, T.r * .085, 0); return out; });
  function tree(i, b, sh) {
    const T = TREES[i], P = T.ever ? 1 : leafOn(b), sway = Math.sin(b * .9 + T.s) * 2.2;
    if (sh) { ctx.save(); ctx.globalAlpha = lerp(.14, .32, P); ctx.fillStyle = "#12260E"; ctx.beginPath(); ctx.ellipse(T.x + T.r * .24, T.y + T.r * .3, T.r * lerp(.7, 1, P), T.r * lerp(.7, .96, P), .4, 0, TAU); ctx.filter = "blur(9px)"; ctx.fill(); ctx.restore(); return; }
    ctx.save(); ctx.translate(T.x + sway, T.y);
    const sn = snowOn(b);
    if (T.ever) {
      for (let k = 0; k < 5; k++) { const R = T.r * (1 - k * .19), n = 13 - k; ctx.fillStyle = ["#1F4A2A", "#265834", "#2E663C", "#377546", "#43864F"][k]; ctx.beginPath(); for (let j = 0; j <= n * 2; j++) { const a = j / (n * 2) * TAU + k * .3, q = j % 2 ? R * .8 : R; ctx.lineTo(Math.cos(a) * q - k * 2, Math.sin(a) * q - k * 2.4); } ctx.fill();
        if (sn > .01) { ctx.globalAlpha = sn * .85; ctx.fillStyle = "#EEF4F8"; ctx.beginPath(); for (let j = 0; j <= n * 2; j++) { const a = j / (n * 2) * TAU + k * .3, q = (j % 2 ? R * .66 : R * .86); ctx.lineTo(Math.cos(a) * q - k * 2 - 4, Math.sin(a) * q - k * 2.4 - 5); } ctx.fill(); ctx.globalAlpha = 1; ctx.fillStyle = "rgba(31,74,42,.75)"; disc(ctx, 0, 0, R * .5); } }
      ctx.restore(); return;
    }
    if (P < .97) { ctx.lineCap = "round"; for (const pass of [0, 1]) for (const [x, y, x2, y2, w] of limbs[i]) { if (pass && sn < .02) break; ctx.strokeStyle = pass ? `rgba(248,251,253,${sn * .9})` : "#5B4836"; ctx.lineWidth = pass ? w * .5 : w; ctx.beginPath(); ctx.moveTo(x - pass * 1.5, y - pass * 1.5); ctx.lineTo(x2 - pass * 1.5, y2 - pass * 1.5); ctx.stroke(); } }
    if (P > .01) { const [ga, gb, k] = leafHue(b); const pal = { bud: ["#7FAE3E", "#A6CE5C"], green: ["#35702A", "#5C9C3C"], fall: ["#C4551A", "#EFA52B"] };
      for (const o of blobs[i]) { const s = cl(P * 1.7 - o.k * .7); if (s <= 0) continue; const kk = cl(k * 1.6 - o.c * .6); ctx.fillStyle = mix(pal[ga][0], pal[gb][0], kk); disc(ctx, o.x, o.y, o.r * s); }
      for (const o of blobs[i]) { const s = cl(P * 1.7 - o.k * .7); if (s <= 0) continue; const kk = cl(k * 1.6 - o.c * .6); ctx.globalAlpha = .55 + o.c * .4; ctx.fillStyle = mix(pal[ga][1], pal[gb][1], kk); disc(ctx, o.x - o.r * .26, o.y - o.r * .3, o.r * .58 * s); } ctx.globalAlpha = 1; }
    ctx.restore();
  }
  const SHR = (() => { const r = rng(91), a = []; [[86, 402], [130, 412], [176, 400], [214, 402], [334, 400], [384, 408], [436, 398], [482, 404], [520, 400], [828, 452], [880, 470], [896, 528], [846, 540]].forEach(([x, y]) => a.push({ x, y, r: 17 + r() * 8, k: r() })); return a; })();
  let SN = 1; const snowOn = () => SN, leafOn = () => 0, leafHue = () => ["bud", "green", 0];
  const LUMP = (() => { const r = rng(103); return Array.from({ length: 160 }, () => [r(), r(), r(), r()]); })();
  const FLK = (() => { const r = rng(109); return Array.from({ length: 420 }, () => ({ x: r(), y: r(), z: .3 + r() * .7, k: r() })); })();
  const tmp = document.createElement("canvas"); tmp.width = tmp.height = F * Q; const tg = tmp.getContext("2d");

  function truck(y, night, b) {
    const g = ctx; g.save(); g.translate(650, y);
    g.save(); g.filter = "blur(8px)"; g.fillStyle = "rgba(10,20,30,.42)"; rr(g, -30, -98, 92, 214, 18); g.fill(); g.restore();
    g.fillStyle = "#1a1c1e"; for (const [x, yy] of [[-46, -70], [34, -70], [-46, 48], [34, 48]]) { rr(g, x, yy, 12, 40, 5); g.fill(); }
    let q = g.createLinearGradient(-42, 0, 42, 0); q.addColorStop(0, "#3F9A3C"); q.addColorStop(.5, "#2F7F31"); q.addColorStop(1, "#1F5F25"); g.fillStyle = q; rr(g, -42, -104, 84, 206, 18); g.fill();
    g.fillStyle = "#17351A"; rr(g, -33, -96, 66, 82, 8); g.fill(); g.fillStyle = "#F3F0E7"; rr(g, -29, -92, 58, 74, 5); g.fill(); if (logo && logo.naturalWidth) g.drawImage(logo, -26, -78, 52, 52 * logo.naturalHeight / logo.naturalWidth);
    g.fillStyle = "#14201a"; rr(g, -35, -8, 70, 66, 14); g.fill(); g.fillStyle = "#37903A"; rr(g, -30, 2, 60, 38, 9); g.fill(); g.fillStyle = "#9CC4D6"; rr(g, -29, 42, 58, 13, 5); g.fill();
    g.fillStyle = "rgba(255,255,255,.18)"; rr(g, -30, 64, 14, 32, 5); g.fill();
    g.fillStyle = "#2B7A2E"; rr(g, -52, 34, 12, 9, 3); g.fill(); rr(g, 40, 34, 12, 9, 3); g.fill();
    g.fillStyle = "#FFF6D5"; rr(g, -36, 97, 16, 7, 3); g.fill(); rr(g, 20, 97, 16, 7, 3); g.fill();
    g.fillStyle = "#3a3d40"; g.fillRect(-22, 100, 8, 22); g.fillRect(14, 100, 8, 22);
    q = g.createLinearGradient(0, 116, 0, 136); q.addColorStop(0, "#F7A64B"); q.addColorStop(.6, "#D4721A"); q.addColorStop(1, "#8E4A10"); g.fillStyle = q; g.beginPath(); g.moveTo(-86, 126); g.quadraticCurveTo(0, 104, 86, 126); g.lineTo(88, 138); g.quadraticCurveTo(0, 118, -88, 138); g.closePath(); g.fill();
    const on = .5 + .5 * Math.sin(b * Math.PI * 2); g.fillStyle = on > .5 ? "#FFD27A" : "#E08A1E"; rr(g, -20, 12, 40, 12, 6); g.fill(); g.restore();
  }

  /* st: { b beat, time, cx, cy, z, rot, blade (world y of the plow, or null), cleared (world y cleared so far), fill 0..1 fresh snow over the cleared part, night 0..1, fall 0..1 } */
  function draw(st) {
    const g = ctx, b = st.b; g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.save();
    g.translate(W / 2, H / 2); g.rotate(st.rot * Math.PI / 180); g.scale(st.z, st.z); g.translate(-st.cx, -st.cy);
    blit(g, G_DULL); blit(g, BED_OLD); blit(g, HARD); TREES.forEach((_, i) => tree(i, b, true));
    for (const s of SHR) { g.fillStyle = "#5C6B3C"; disc(g, s.x, s.y, s.r * .8); }
    /* snow with the cleared strip cut out; fresh snow fills it back in */
    tg.setTransform(1, 0, 0, 1, 0, 0); tg.globalCompositeOperation = "source-over"; tg.globalAlpha = 1; tg.clearRect(0, 0, F * Q, F * Q); tg.drawImage(SNOW, 0, 0); tg.setTransform(Q, 0, 0, Q, M * Q, M * Q); tg.globalCompositeOperation = "destination-out"; tg.fillStyle = "#000";
    const strip = (y1, al) => { if (y1 <= DY0 || al <= 0) return; tg.globalAlpha = al; tg.beginPath(); tg.moveTo(DX0 + 3, DY0); for (let y = DY0; y < y1; y += 14) tg.lineTo(DX0 + 2 + LUMP[(y / 14 | 0) % 160][0] * 7, y); tg.lineTo(DX0 + 4, y1); tg.lineTo(DX1 - 4, y1); for (let y = y1; y > DY0; y -= 14) tg.lineTo(DX1 - 2 - LUMP[(y / 14 | 0) % 160][1] * 7, y); tg.closePath(); tg.fill(); };
    const END = 1140, yb = st.blade == null ? null : Math.min(END, st.blade + 122); strip(END, 1 - st.fill); if (yb != null) { tg.globalCompositeOperation = "destination-out"; strip(yb, 1); }
    g.save(); g.shadowColor = "rgba(60,90,125,.5)"; g.shadowBlur = 5; g.shadowOffsetX = 3; g.shadowOffsetY = 4; g.drawImage(tmp, -M, -M, F, F); g.restore();
    const lump = (x, y, r) => { g.fillStyle = "#B9CCDD"; disc(g, x + r * .16, y + r * .2, r); g.fillStyle = "#E9F0F6"; disc(g, x, y, r * .95); g.fillStyle = "#FFFFFF"; disc(g, x - r * .22, y - r * .25, r * .58); };
    for (let i = 0, y = DY0 + 26; y < 860; y += 9, i++) { const L = LUMP[i % 160], L2 = LUMP[(i + 60) % 160], k = st.bank * (.75 + .25 * L[3]); lump(DX0 - 20 + L[0] * 26, y + L[1] * 14, (6 + L[2] * L[2] * 19) * k); lump(DX1 + 20 - L2[0] * 26, y + L2[1] * 14, (6 + L2[2] * L2[2] * 19) * k); }
    if (st.blade != null) {
      const bl = st.blade + 130, gr = cl((bl - 440) / 420);
      for (let i = 0; i < 26; i++) { const L = LUMP[i + 30], x = 650 + (i / 25 - .5) * 190, bow = 1 - Math.pow((i / 25 - .5) * 2, 2); lump(x + Math.sin(b * 9 + i) * 2, bl + 10 + bow * (8 + gr * 24) * L[1] + L[3] * 6, 12 + gr * 13 * (.6 + L[2] * .6)); }
      for (let i = 0; i < 40; i++) { const L = LUMP[i + 90], p = (L[0] + b * 1.3) % 1, sd = i % 2 ? 1 : -1; g.globalAlpha = (1 - p) * .9; g.fillStyle = "#fff"; disc(g, 650 + sd * (70 + p * 74 * (.5 + L[1])), bl + 14 - p * 40 * L[2] + p * 30 * L[3], 2 + L[3] * 5 * (1 - p * .5)); } g.globalAlpha = 1;
      truck(st.blade, st.night, b);
    }
    blit(g, HOUSE); blit(g, ROOFSNOW); for (const s of SHR) { g.fillStyle = "#F7FAFC"; disc(g, s.x - 2, s.y - 3, s.r * .82); }
    TREES.forEach((_, i) => tree(i, b, false));
    if (st.night > 0) {
      const n = st.night; g.save(); g.globalCompositeOperation = "multiply"; g.globalAlpha = n * .94; g.fillStyle = "#5870B2"; g.fillRect(-M, -M, F, F); g.restore();
      g.save(); g.globalCompositeOperation = "screen"; g.globalAlpha = n; const glow = (x, y, rx, ry, c) => { g.save(); g.translate(x, y); g.scale(1, ry / rx); const q = g.createRadialGradient(0, 0, 0, 0, 0, rx); q.addColorStop(0, c); q.addColorStop(1, "rgba(0,0,0,0)"); g.fillStyle = q; g.fillRect(-rx, -rx, rx * 2, rx * 2); g.restore(); };
      g.save(); g.beginPath(); g.rect(-M, 384, F, 900); g.clip(); glow(270, 420, 90, 90, "rgba(255,196,110,.9)"); glow(430, 392, 150, 100, "rgba(255,184,92,.85)"); glow(650, 402, 170, 120, "rgba(255,206,140,.8)"); g.restore();
      if (st.blade != null) { const ty = st.blade, on = Math.pow(.5 + .5 * Math.sin(b * TAU), 2); for (const s of [-1, 1]) { const x = 650 + s * 28, y = ty + 104, q = g.createRadialGradient(x, y, 6, x, y, 380); q.addColorStop(0, "rgba(255,244,205,.95)"); q.addColorStop(.35, "rgba(255,236,180,.42)"); q.addColorStop(1, "rgba(0,0,0,0)"); g.fillStyle = q; g.filter = "blur(9px)"; g.beginPath(); g.moveTo(x - 6, y); g.arc(x, y, 380, Math.PI / 2 - .4 - s * .1, Math.PI / 2 + .4 - s * .1); g.lineTo(x + 6, y); g.closePath(); g.fill(); g.filter = "none"; } glow(650, ty + 18, 200, 200, `rgba(255,160,40,${.25 + .7 * on})`); }
      g.restore();
    }
    if (st.fall > 0) { for (const p of FLK) { if (p.k > st.fall) continue; const y = ((p.y + st.time * .2 * (.5 + p.z)) % 1) * F - M, x = ((p.x + st.time * .03 * p.z + .012 * Math.sin(st.time * 1.6 + p.k * 9)) % 1) * F - M; g.globalAlpha = .55 + .4 * p.z; g.fillStyle = "#fff"; disc(g, x, y, 1.4 + p.z * 4); } g.globalAlpha = 1; }
    g.restore();
  }
  return { draw };
};
