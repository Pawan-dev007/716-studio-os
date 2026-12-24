/* f01 · tastemind — "a model with taste" (t-cosmic). 42 beats @126 BPM = 20 s. */
window.buildMain = function () {
  const K = window.KIT, B = K.B, T = K.T;
  const tl = gsap.timeline({ paused: true });
  const $ = (s) => document.querySelector(s);
  const $$ = (s) => Array.from(document.querySelectorAll(s));
  const E = { io: gsap.parseEase("power3.inOut"), out: gsap.parseEase("expo.out"), in: gsap.parseEase("power2.in"), lin: (x) => x, sine: gsap.parseEase("sine.inOut"), o2: gsap.parseEase("power2.out") };
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  // pure keyframe interpolation (seek-safe): keys = [[t, v, ease?], ...]
  const kf = (t, keys) => {
    if (t <= keys[0][0]) return keys[0][1];
    for (let i = 1; i < keys.length; i++) {
      const k = keys[i];
      if (t <= k[0]) { const k0 = keys[i - 1]; const p = (t - k0[0]) / Math.max(1e-6, k[0] - k0[0]); return k0[1] + (k[1] - k0[1]) * E[k[2] || "io"](p); }
    }
    return keys[keys.length - 1][1];
  };
  const drive = (t0, t1, fn) => { const p = { t: t0 }; fn(t0); tl.fromTo(p, { t: t0 }, { t: t1, duration: t1 - t0, ease: "none", onUpdate() { fn(p.t); } }, t0); };
  const checkPop = (ck, t) => {
    tl.fromTo(ck.querySelector("b"), { opacity: 0, scale: 0.3 }, { opacity: 1, scale: 1, duration: 0.3, ease: "back.out(2.2)" }, t);
    const p = ck.querySelector("path");
    if (p.getAttribute("stroke-dasharray")) tl.fromTo(p, { attr: { "stroke-dashoffset": 18 } }, { attr: { "stroke-dashoffset": 0 }, duration: 0.22, ease: "power2.out" }, t + 0.06);
  };

  /* ---------- droplet mark (original iridescent teardrop) ---------- */
  let dn = 0;
  const dropSVG = () => {
    const id = "dm" + dn++;
    return `<svg viewBox="0 0 100 124" aria-hidden="true"><defs><linearGradient id="${id}g" x1="0.12" y1="0" x2="0.88" y2="1"><stop offset="0" stop-color="#4C7DFF"/><stop offset=".42" stop-color="#9B6BFF"/><stop offset=".74" stop-color="#FF6FA8"/><stop offset="1" stop-color="#FFB46A"/></linearGradient><radialGradient id="${id}h" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#fff" stop-opacity=".95"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient></defs><path d="M50 4C50 4 12 52 12 80A38 38 0 0 0 88 80C88 52 50 4 50 4Z" fill="url(#${id}g)"/><ellipse cx="35" cy="76" rx="10" ry="17" transform="rotate(18 35 76)" fill="url(#${id}h)"/></svg>`;
  };
  $$(".drop").forEach((d) => (d.innerHTML = dropSVG()));

  /* dash-sphere (denser, Gemini-like) — pure function of time */
  const sphereFx = (canvas, o) => {
    const ctx = canvas.getContext("2d"), r = K.rng(o.seed), tilt = 0.32, ct = Math.cos(tilt), st = Math.sin(tilt);
    const COLS = ["#4C7DFF", "#7FA6FF", "#9B6BFF", "#C58BFF", "#FF6FA8", "#FFB46A", "#8FDDFF"];
    const P = Array.from({ length: o.n }, () => ({ lat: Math.asin(2 * r() - 1), lon: r() * 6.2832, c: COLS[Math.floor(r() * COLS.length)], s: 0.6 + r() * 0.8, rr: 0.92 + r() * 0.14 }));
    return { draw(t, R) {
      ctx.clearRect(0, 0, 1920, 1080);
      ctx.lineCap = "round";
      const rot = t * 0.38 * (o.speed || 1);
      for (const p of P) {
        const lon = p.lon + rot, cl = Math.cos(p.lat), sl = Math.sin(lon), cs = Math.cos(lon);
        const x = cl * sl, z = cl * cs, y = Math.sin(p.lat);
        const ty = y * ct - z * st, tz = y * st + z * ct, RR = R * p.rr;
        const front = Math.max(0, (tz + 1) / 2);
        const sx = 960 + x * RR, sy = (o.cy || 540) - ty * RR;
        let dx = cl * cs, dy = -cl * sl * st; const dl = Math.hypot(dx, dy) || 1; dx /= dl; dy /= dl;
        const len = (1.5 + 6 * front * front) * p.s;
        ctx.globalAlpha = (0.08 + 0.92 * front * front) * (o.alpha || 1);
        ctx.strokeStyle = p.c; ctx.lineWidth = 1 + 1.8 * front * p.s;
        ctx.beginPath(); ctx.moveTo(sx - dx * len, sy - dy * len); ctx.lineTo(sx + dx * len, sy + dy * len); ctx.stroke();
      }
      ctx.globalAlpha = 1;
    } };
  };

  /* =========================================================
     SPACE (0–20): stars, nebula drift, perspective dot-grid
     ========================================================= */
  const stars = K.particles($("#stars"), { mode: "stars", n: 700, seed: 11, color: "205,218,255", speed: 0.8 });
  K.bindCanvas(tl, stars, 0, 20);
  tl.fromTo("#neb1", { x: 0, y: 0 }, { x: 180, y: 90, duration: 20, ease: "none" }, 0);
  tl.fromTo("#neb2", { x: 0, y: 0 }, { x: -200, y: -70, duration: 20, ease: "none" }, 0);

  const fctx = $("#floor").getContext("2d");
  const drawFloor = (t) => {
    const a = kf(t, [[0.05, 0], [0.6, 0.9, "o2"], [T(6), 0.85], [T(6) + 0.3, 0.6], [T(12) - 0.1, 0.6], [T(12) + 0.3, 0.45], [T(17.5) - 0.1, 0.45], [T(17.5) + 0.2, 0], [T(24), 0], [T(24) + 0.5, 0.75, "o2"], [T(28), 0.75], [T(28) + 0.5, 0], [T(34) + 0.4, 0], [T(34) + 1.4, 0.35, "o2"]]);
    fctx.clearRect(0, 0, 1920, 1080);
    if (a <= 0.004) return;
    const reveal = kf(t, [[0.05, -300], [T(2), 1000, "io"], [T(3.4), 2500, "o2"]]);
    const pitch = kf(t, [[T(8) - 0.1, 0.2], [T(8) + 0.5, 0.34], [T(10) - 0.1, 0.34], [T(10) + 0.5, 0.26], [T(12), 0.22], [T(24), 0.22], [T(28), 0.3, "lin"]]);
    const roll = kf(t, [[T(8) - 0.1, 0], [T(8) + 0.5, -0.08], [T(10) - 0.1, -0.08], [T(10) + 0.5, 0.05], [T(12), 0]]);
    const z = t * 0.34;
    const f = 950, cx = 960, cy = 540, cp = Math.cos(pitch), sp = Math.sin(pitch), cr = Math.cos(roll), sr = Math.sin(roll), S = 0.16, zo = z % S;
    for (let j = 0; j < 75; j++) {
      const Z = 0.9 + j * S - zo;
      const fade = clamp((Z - 0.9) / 0.6, 0, 1) * clamp(1 - (Z - 4) / 7, 0, 1);
      if (fade <= 0) continue;
      const Yc = -cp + Z * sp, Zc = sp + Z * cp;
      if (Zc < 0.3) continue;
      const y = (-f * Yc) / Zc, n = Math.ceil((1100 * Zc) / f / S);
      const r = Zc < 2.2 ? 3 : Zc < 4.5 ? 2 : 1, aRow = Math.min(1, a * fade * (Zc < 4.5 ? 1 : 1.3));
      for (let i = -n; i <= n; i++) {
        const x = (f * i * S) / Zc;
        const sx = cx + x * cr - y * sr, sy = cy + x * sr + y * cr;
        if (sx < -10 || sx > 1930 || sy < -10 || sy > 1090) continue;
        const al = aRow * clamp((reveal - sx) / 280, 0, 1);
        if (al < 0.012) continue;
        fctx.fillStyle = `rgba(178,196,255,${al.toFixed(3)})`;
        fctx.fillRect(Math.round(sx - r / 2), Math.round(sy - r / 2), r, r);
      }
    }
  };
  drive(0, 20, drawFloor);

  /* =========================================================
     S1 · comet → droplet → see / hear / reason / code / create
     ========================================================= */
  tl.fromTo("#comet", { x: -1200 }, { x: 0, duration: 0.88, ease: "power2.inOut" }, 0.06);
  tl.fromTo("#cTail", { scaleX: 0.06, opacity: 0 }, { scaleX: 1, opacity: 1, duration: 0.7, ease: "power2.out" }, 0.06);
  tl.to("#cTail", { scaleX: 0, duration: 0.28, ease: "power3.in" }, 0.94);
  tl.fromTo("#cHead", { scale: 0.5, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.3, ease: "power2.out" }, 0.06);
  tl.to("#cHead", { scale: 3.2, opacity: 0, duration: 0.35, ease: "power2.out" }, 0.94);
  tl.fromTo("#kick", { opacity: 0, y: 10, filter: "blur(6px)" }, { opacity: 1, y: 0, filter: "blur(0px)", duration: 0.5, ease: "expo.out" }, 0.3);

  // droplet blooms where the comet lands, then docks beside the kicker
  tl.fromTo("#drop1", { scale: 0.05, opacity: 0, filter: "blur(18px)" }, { scale: 1, opacity: 1, filter: "blur(0px)", duration: 0.55, ease: "expo.out" }, 0.93);
  tl.fromTo("#bloom1", { scale: 0.2, opacity: 0 }, { scale: 1.3, opacity: 0.95, duration: 0.16, ease: "power2.out" }, 0.93);
  tl.to("#bloom1", { scale: 2.3, opacity: 0, duration: 0.6, ease: "power2.out" }, 1.09);
  tl.to("#drop1", { x: 112 - 960, y: 82 - 540, scale: 0.2, duration: 0.5, ease: "power3.inOut" }, T(3) - 0.06);
  tl.to("#kick", { x: 42, duration: 0.45, ease: "power3.inOut" }, T(3) - 0.02);

  // "see" + tile cloud from depth (computed 3D ring, DOF)
  K.blurReveal(tl, $("#wSee"), T(3), 0.42, { y: 30, scale: 1.12 });
  tl.to("#wSee", { opacity: 0, filter: "blur(16px)", y: -30, duration: 0.22, ease: "power2.in" }, T(4) - 0.2);
  const TILES = [["a1_wave", 250, 150], ["pd_mayer-medusae__18", 160, 212], ["a2_city_night", 250, 150], ["pd_aurora-borealis__09", 240, 164],
    ["pd_kay-nielsen__13", 158, 220], ["c6_iridescent", 240, 150], ["pd_ernst-haeckel__16", 158, 222], ["pd_celestial__02", 228, 172],
    ["a0_eye", 250, 150], ["pd_principles-of-light__09", 190, 190], ["pd_john-martin__16", 170, 214], ["pd_aurora-borealis__14", 240, 166]];
  const YO = [-250, 232, -205, 268, -268, 214, -232, 252, -214, 246, -258, 222];
  const cloud = $("#cloud");
  const tiles = TILES.map(([n, w, h], i) => {
    const d = document.createElement("div");
    d.className = "tile";
    Object.assign(d.style, { width: w + "px", height: h + "px", marginLeft: -w / 2 + "px", marginTop: -h / 2 + "px" });
    d.innerHTML = `<img src="assets/img/${n}.jpg" alt="" />`;
    cloud.appendChild(d);
    return { el: d, th: (i / 12) * Math.PI * 2 + (i % 2 ? 0.12 : -0.1), yo: YO[i] };
  });
  drive(0, T(12), (t) => {
    const spin = kf(t, [[T(3), -0.4], [T(6.4), 1.2, "lin"]]);
    const dim = kf(t, [[T(4) - 0.1, 1], [T(4) + 0.25, 0.62], [T(6) - 0.2, 0.62]]);
    const ex = kf(t, [[T(6) - 0.14, 0], [T(6) + 0.26, 1, "in"]]);
    tiles.forEach((o, i) => {
      const k = kf(t - i * 0.028, [[T(3) - 0.04, 0], [T(3) + 0.85, 1, "out"]]);
      if (k <= 0 || ex >= 1) { o.el.style.opacity = "0"; return; }
      const th = o.th + spin, d = Math.sin(th), near = (d + 1) / 2;
      const px = 0.78 + 0.34 * near, push = 1 + ex * 0.9;
      const x = 960 + Math.cos(th) * 800 * k * push, y = 540 + o.yo * px * k * push;
      const s = (0.42 + 0.68 * near) * (0.12 + 0.88 * k) * (1 + ex * 1.7);
      const blur = Math.max(0, Math.abs(d - 0.05) - 0.38) * 8 * k + (1 - k) * 14 + ex * 10;
      const br = (0.42 + 0.58 * near) * dim;
      o.el.style.transform = `translate(${x.toFixed(1)}px,${y.toFixed(1)}px) perspective(1200px) rotateY(${(-Math.cos(th) * 22).toFixed(1)}deg) scale(${s.toFixed(3)})`;
      o.el.style.filter = `blur(${blur.toFixed(2)}px) brightness(${br.toFixed(3)})`;
      o.el.style.opacity = (clamp(k * 1.6, 0, 1) * (1 - ex)).toFixed(3);
      o.el.style.zIndex = String(10 + Math.round(near * 20));
    });
  });

  // "hear" + voice-shaped waveform
  const hw = $("#hwave"), NB = 20;
  const hbars = Array.from({ length: NB }, (_, i) => {
    const b = document.createElement("i");
    b.style.background = gsap.utils.interpolate(["#4C7DFF", "#9B6BFF", "#FF6FA8", "#FFB46A"], i / (NB - 1));
    hw.appendChild(b);
    return b;
  });
  K.blurReveal(tl, $("#wHear"), T(4), 0.4, { y: 30, scale: 1.12 });
  tl.fromTo(hw, { opacity: 0, x: -24 }, { opacity: 1, x: 0, duration: 0.4, ease: "expo.out" }, T(4) + 0.08);
  tl.to("#wHearRow", { opacity: 0, filter: "blur(16px)", y: -30, duration: 0.22, ease: "power2.in" }, T(6) - 0.2);
  const hr = K.rng(5), hph = hbars.map(() => hr() * 6.28), hfq = hbars.map(() => 5 + hr() * 7);
  drive(T(4), T(6), (t) => {
    const lt = t - T(4);
    hbars.forEach((b, i) => {
      const bell = 0.35 + 0.65 * Math.sin((Math.PI * (i + 0.5)) / NB);
      const v = 0.1 + 0.9 * Math.abs(Math.sin(lt * hfq[i] + hph[i]) * Math.sin(lt * 2.6 + i * 0.45)) * bell;
      b.style.transform = `scaleY(${v.toFixed(3)})`;
    });
  });

  // capability tabs
  const capSp = $$("#caps span");
  tl.fromTo("#caps", { opacity: 0, y: 24 }, { opacity: 1, y: 0, duration: 0.5, ease: "expo.out" }, T(3) + 0.1);
  tl.to(capSp[0], { color: "#ECEFF6", duration: 0.2 }, T(3) + 0.1);
  [T(4), T(6), T(8), T(10)].forEach((t, j) => {
    const i = j + 1;
    tl.to("#capsInd", { x: i * 150, duration: 0.36, ease: "power3.inOut" }, t - 0.08);
    tl.to(capSp[i], { color: "#ECEFF6", duration: 0.2 }, t);
    tl.to(capSp[i - 1], { color: "#8E97AD", duration: 0.2 }, t);
  });

  // left-column words
  const lwIn = (id, t) => {
    K.blurReveal(tl, $(`#w${id}`), t, 0.4, { y: 26, scale: 1.08 });
    tl.fromTo(`#lc${id} .lsub`, { opacity: 0, y: 16, filter: "blur(8px)" }, { opacity: 1, y: 0, filter: "blur(0px)", duration: 0.45, ease: "expo.out" }, t + 0.12);
  };
  const lwOut = (id, t) => tl.to(`#lc${id}`, { opacity: 0, y: -24, filter: "blur(14px)", duration: 0.2, ease: "power2.in" }, t);
  lwIn("Reason", T(6)); lwOut("Reason", T(8) - 0.18);
  lwIn("Code", T(8)); lwOut("Code", T(10) - 0.18);
  lwIn("Create", T(10));

  // morphing panel
  const pnl = $("#pnl");
  tl.fromTo(pnl, { opacity: 0, y: 50, rotationY: -28, filter: "blur(14px)" }, { opacity: 1, y: 0, rotationY: -10, filter: "blur(0px)", duration: 0.6, ease: "expo.out" }, T(6));
  tl.to(pnl, { rotationY: -7, duration: 0.27, ease: "none" }, T(6) + 0.6);
  tl.to(pnl, { top: 270, height: 520, rotationY: -4, duration: 0.42, ease: "power3.inOut" }, T(8) - 0.08);
  tl.to(pnl, { left: 790, top: 214, width: 980, height: 620, rotationY: -17, rotationX: 7, duration: 0.5, ease: "power3.inOut" }, T(10) - 0.08);
  tl.to(pnl, { rotationY: -12, rotationX: 5, duration: T(12) - T(10) - 0.4, ease: "none" }, T(10) + 0.42);

  // reason content
  const r0 = T(6);
  tl.fromTo("#pcReason .pc-head", { opacity: 0, y: 10 }, { opacity: 1, y: 0, duration: 0.35, ease: "expo.out" }, r0 + 0.08);
  tl.fromTo("#think", { opacity: 0 }, { opacity: 1, duration: 0.15 }, r0 + 0.1);
  K.shimmer(tl, $("#think"), r0 + 0.1, 0.62, 1);
  tl.to("#think", { opacity: 0, duration: 0.12 }, r0 + 0.72);
  tl.fromTo("#thought", { opacity: 0, y: 8 }, { opacity: 1, y: 0, duration: 0.3, ease: "expo.out" }, r0 + 0.74);
  K.count(tl, $("#rTimer"), 0, 1.4, r0 + 0.1, 0.64, (v) => v.toFixed(1) + "s", "none");
  const rls = $$("#pcReason .rl");
  rls.forEach((rl, i) => {
    const t = r0 + 0.18 + i * 0.15;
    tl.fromTo(rl.querySelectorAll(".w"), { opacity: 0, y: 6, filter: "blur(6px)" }, { opacity: 1, y: 0, filter: "blur(0px)", duration: 0.22, ease: "power2.out", stagger: 0.035 }, t);
    tl.fromTo(rl.querySelector(".ck"), { opacity: 0, scale: 0.6 }, { opacity: 1, scale: 1, duration: 0.2, ease: "power2.out" }, t);
    checkPop(rl.querySelector(".ck"), t + 0.22);
  });
  K.count(tl, $("#n214"), 0, 214, r0 + 0.18, 0.4, (v) => Math.round(v).toString(), "power2.out");
  tl.fromTo("#rdec", { opacity: 0, y: 14, scale: 0.94 }, { opacity: 1, y: 0, scale: 1, duration: 0.35, ease: "back.out(1.8)" }, r0 + 0.72);
  tl.to("#pcReason", { opacity: 0, filter: "blur(8px)", duration: 0.14, ease: "power2.in" }, T(8) - 0.12);

  // code content
  tl.fromTo("#pcCode", { opacity: 0 }, { opacity: 1, duration: 0.14 }, T(8) + 0.02);
  K.codeLines(tl, $$("#pcCode .ln"), T(8) + 0.08, 0.16, 0.08);
  K.blink(tl, $("#ccaret"), T(8) + 0.8, 1, 0.14);
  tl.fromTo("#cstat", { opacity: 0, scale: 0.6 }, { opacity: 1, scale: 1, duration: 0.3, ease: "back.out(2)" }, T(10) - 0.2);
  tl.to("#pcCode", { opacity: 0, filter: "blur(8px)", duration: 0.14, ease: "power2.in" }, T(10) - 0.1);

  // create content (skeleton → generated site)
  const c0 = T(10);
  tl.fromTo("#pcCreate", { opacity: 0 }, { opacity: 1, duration: 0.14 }, c0 + 0.02);
  tl.fromTo("#pcCreate .sk", { opacity: 0, backgroundPosition: "200% 0" }, { opacity: 1, backgroundPosition: "-60% 0", duration: 0.34, ease: "none", stagger: 0.02 }, c0 + 0.04);
  tl.to("#pcCreate .sk", { opacity: 0, duration: 0.16, stagger: 0.02 }, c0 + 0.34);
  tl.fromTo("#cHero", { clipPath: "inset(0% 100% 0% 0%)" }, { clipPath: "inset(0% 0% 0% 0%)", duration: 0.45, ease: "expo.out" }, c0 + 0.3);
  tl.fromTo("#cHero img", { scale: 1.18 }, { scale: 1.02, duration: 1.1, ease: "power2.out" }, c0 + 0.3);
  tl.fromTo("#cNav", { opacity: 0, y: -10 }, { opacity: 1, y: 0, duration: 0.35, ease: "expo.out" }, c0 + 0.38);
  K.blurReveal(tl, $("#cTitle"), c0 + 0.42, 0.34, { y: 18, scale: 1.04 });
  tl.fromTo("#cSub", { opacity: 0, y: 12 }, { opacity: 1, y: 0, duration: 0.35, ease: "expo.out" }, c0 + 0.54);
  tl.fromTo("#cBtns span", { scale: 0.6, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.34, ease: "back.out(2)", stagger: 0.06 }, c0 + 0.6);
  tl.fromTo("#cThumbs > div", { y: 30, opacity: 0 }, { y: 0, opacity: 1, duration: 0.4, ease: "expo.out", stagger: 0.05 }, c0 + 0.48);
  tl.fromTo("#bgen", { opacity: 0, x: 20 }, { opacity: 1, x: 0, duration: 0.3, ease: "expo.out" }, c0 + 0.72);

  // blur-zoom push out of S1
  tl.to("#s1cam", { scale: 1.1, opacity: 0, filter: "blur(12px)", duration: 0.24, ease: "power2.in" }, T(12) - 0.24);

  /* =========================================================
     S2 · prompt → split view (chat streams · canvas renders)
     ========================================================= */
  const s2 = T(12);
  tl.fromTo("#pbar", { opacity: 0, y: 60, scale: 0.94, filter: "blur(14px)" }, { opacity: 1, y: 0, scale: 1, filter: "blur(0px)", duration: 0.5, ease: "expo.out" }, s2);
  tl.fromTo("#pmodel", { opacity: 0, x: -16 }, { opacity: 1, x: 0, duration: 0.4, ease: "expo.out" }, s2 + 0.1);
  tl.to("#ph", { opacity: 0, duration: 0.08 }, s2 + 0.16);
  K.type(tl, $("#ptyped"), "Design a menu for a jazz bar with real taste", s2 + 0.18, 0.8, "power1.inOut");
  const send = T(14.25);
  const cur = $("#cur2");
  tl.fromTo(cur, { opacity: 0 }, { opacity: 1, duration: 0.2 }, s2 + 0.5);
  K.cursorPath(tl, cur, [[1720, 930, s2 + 0.5], [1466, 584, send - 0.04]]);
  K.click(tl, cur, send);
  K.press(tl, $("#psend"), send, 0.86);
  tl.to("#psend .on", { opacity: 1, duration: 0.12 }, send);
  K.ripple(tl, $("#s2"), 1462, 579, send, "rgba(170,140,255,.9)", 110);
  tl.to("#pbar", { y: 330, scale: 0.55, opacity: 0, filter: "blur(10px)", duration: 0.32, ease: "power3.in" }, send + 0.1);
  tl.to(cur, { x: 1600, y: 760, opacity: 0, duration: 0.36, ease: "power2.in" }, send + 0.16);

  const sp = send + 0.14;
  tl.fromTo("#split", { opacity: 0, scale: 0.9, rotationY: 20, rotationX: 6, filter: "blur(16px)" }, { opacity: 1, scale: 1, rotationY: 10, rotationX: 3, filter: "blur(0px)", duration: 0.6, ease: "expo.out" }, sp);
  tl.to("#split", { rotationY: 6, rotationX: 2, duration: T(17.5) - sp - 0.9, ease: "none" }, sp + 0.6);
  tl.to("#split", { scale: 0.02, opacity: 0, filter: "blur(12px)", rotationY: 0, rotationX: 0, duration: 0.26, ease: "power3.in" }, T(17.5) - 0.26);
  tl.fromTo("#uBub", { opacity: 0, y: 20, scale: 0.96 }, { opacity: 1, y: 0, scale: 1, duration: 0.4, ease: "expo.out" }, sp + 0.06);
  tl.fromTo("#aHead", { opacity: 0, y: 10 }, { opacity: 1, y: 0, duration: 0.3, ease: "expo.out" }, sp + 0.18);
  K.stream(tl, $("#aText"), sp + 0.24, 0.62);
  const steps = $$(".a-step");
  steps.forEach((s, i) => {
    tl.fromTo(s, { opacity: 0, x: -14 }, { opacity: 1, x: 0, duration: 0.3, ease: "expo.out" }, sp + 0.66 + i * 0.09);
    checkPop(s.querySelector(".ck"), sp + 0.74 + i * 0.09);
  });
  tl.fromTo("#aInput", { opacity: 0 }, { opacity: 1, duration: 0.3 }, sp + 0.1);
  tl.fromTo("#cvTool", { opacity: 0, y: -10 }, { opacity: 1, y: 0, duration: 0.35, ease: "expo.out" }, sp + 0.1);
  tl.fromTo("#menu", { opacity: 0, y: 30, scale: 0.96 }, { opacity: 1, y: 0, scale: 1, duration: 0.5, ease: "expo.out" }, sp + 0.14);
  tl.fromTo("#mIn", { clipPath: "inset(0% 0% 100% 0%)" }, { clipPath: "inset(0% 0% 0% 0%)", duration: 0.72, ease: "power2.inOut" }, sp + 0.22);
  tl.fromTo("#mScan", { y: 0, opacity: 1 }, { y: 690, duration: 0.72, ease: "power2.inOut" }, sp + 0.22);
  tl.to("#mScan", { opacity: 0, duration: 0.12 }, sp + 0.92);
  tl.fromTo("#mIn .m-row", { x: -10, opacity: 0 }, { x: 0, opacity: 1, duration: 0.3, ease: "expo.out", stagger: 0.07 }, sp + 0.46);
  tl.fromTo("#cvToast", { opacity: 0, y: 20, scale: 0.95 }, { opacity: 1, y: 0, scale: 1, duration: 0.35, ease: "expo.out" }, sp + 0.92);

  /* =========================================================
     S3 · particle sphere + modality chips → TasteBench
     ========================================================= */
  const s3 = T(17.5), b0 = T(19.5), s3e = T(21.5);
  const sph = sphereFx($("#sph"), { n: 1500, seed: 21, speed: 1.1 });
  drive(s3, s3e, (t) => sph.draw(t - s3, kf(t, [[s3, 900], [s3 + 0.85, 410, "out"]])));
  tl.fromTo("#sphWrap", { opacity: 0, filter: "blur(10px)" }, { opacity: 1, filter: "blur(0px)", duration: 0.6, ease: "expo.out" }, s3 + 0.02);
  tl.fromTo("#drop3", { scale: 0.1, opacity: 0, filter: "blur(12px)" }, { scale: 1, opacity: 1, filter: "blur(0px)", duration: 0.5, ease: "expo.out" }, s3);
  tl.fromTo("#bloom3", { scale: 0.2, opacity: 0.95 }, { scale: 2, opacity: 0, duration: 0.6, ease: "power2.out" }, s3);
  const gch = $$(".gchip");
  drive(s3, s3e, (t) => {
    const k = kf(t, [[s3 + 0.1, 0], [s3 + 0.6, 1, "out"]]);
    const ex = kf(t, [[b0 - 0.12, 0], [b0 + 0.25, 1, "in"]]);
    const spin = (t - s3) * 0.9;
    gch.forEach((g, i) => {
      const th = spin + (i * Math.PI) / 2 + 0.6, d = Math.sin(th), near = (d + 1) / 2;
      const R = (560 + ex * 600) * (0.4 + 0.6 * k);
      const x = 960 + Math.cos(th) * R, y = 520 + Math.sin(th) * 250 * (0.4 + 0.6 * k);
      g.style.transform = `translate(${x.toFixed(1)}px,${y.toFixed(1)}px) scale(${((0.78 + 0.32 * near) * k).toFixed(3)})`;
      g.style.opacity = (k * (1 - ex)).toFixed(3);
      g.style.zIndex = near > 0.5 ? "35" : "5";
    });
  });
  tl.to("#sphWrap", { scale: 0.82, opacity: 0.26, duration: 0.45, ease: "power3.inOut" }, b0 - 0.1);
  // droplet docks into the bench header (531, 309)
  tl.to("#drop3", { x: 531 - 960, y: 309 - 540, scale: 0.26, duration: 0.45, ease: "power3.inOut" }, b0 - 0.08);
  tl.fromTo("#bench", { opacity: 0, y: 60, scale: 0.96, filter: "blur(14px)" }, { opacity: 1, y: 0, scale: 1, filter: "blur(0px)", duration: 0.5, ease: "expo.out" }, b0);
  K.count(tl, $("#bNum"), 0, 92.4, b0 + 0.12, 0.72, (v) => v.toFixed(1) + "%");
  tl.fromTo("#bBar1", { scaleX: 0 }, { scaleX: 0.924, duration: 0.7, ease: "power3.out" }, b0 + 0.18);
  tl.fromTo("#bBar2", { scaleX: 0 }, { scaleX: 0.718, duration: 0.7, ease: "power3.out" }, b0 + 0.24);
  K.count(tl, $("#bV1"), 0, 92.4, b0 + 0.18, 0.7, (v) => v.toFixed(1));
  K.count(tl, $("#bV2"), 0, 71.8, b0 + 0.24, 0.7, (v) => v.toFixed(1));
  tl.fromTo("#bDelta", { opacity: 0, scale: 0.5 }, { opacity: 1, scale: 1, duration: 0.35, ease: "back.out(2.2)" }, b0 + 0.66);
  tl.to("#bench", { scale: 1.03, duration: 0.45, ease: "none" }, b0 + 0.5);

  /* =========================================================
     S4 · half-beat montage of outputs
     ========================================================= */
  const m0 = s3e, hb = B / 2;
  $$(".mo").forEach((m, i) => {
    const t0 = m0 + i * hb;
    tl.set(m, { opacity: 1 }, t0);
    if (i < 4) tl.set(m, { opacity: 0 }, t0 + hb);
    tl.fromTo(m, { scale: 1.07 }, { scale: 1, duration: hb + 0.06, ease: "power2.out" }, t0);
    tl.fromTo(m.querySelector(".mo-tag"), { opacity: 0, y: 14 }, { opacity: 1, y: 0, duration: 0.16, ease: "expo.out" }, t0 + 0.02);
  });
  tl.fromTo("#mo4 .gr-before", { clipPath: "inset(0% 72% 0% 0%)" }, { clipPath: "inset(0% 50% 0% 0%)", duration: hb, ease: "power2.out" }, m0 + 4 * hb);
  tl.fromTo("#mo4 .gr-line, #mo4 .gr-knob", { x: -380 }, { x: 0, duration: hb, ease: "power2.out" }, m0 + 4 * hb);

  /* =========================================================
     S5 · statement
     ========================================================= */
  const st = T(24);
  tl.fromTo("#stmt .l1 .sw2", { opacity: 0, y: 34, filter: "blur(18px)" }, { opacity: 1, y: 0, filter: "blur(0px)", duration: 0.55, ease: "expo.out", stagger: 0.08 }, st + 0.04);
  tl.fromTo("#stmt .l2 .sw2", { opacity: 0, y: 34, filter: "blur(18px)" }, { opacity: 1, y: 0, filter: "blur(0px)", duration: 0.55, ease: "expo.out", stagger: 0.07 }, st + 0.48);
  tl.fromTo("#stmtCam", { scale: 0.97 }, { scale: 1.05, duration: T(28) - st, ease: "none" }, st);
  tl.to("#stmt", { opacity: 0, scale: 1.25, filter: "blur(16px)", duration: 0.26, ease: "power2.in" }, T(28) - 0.24);

  /* =========================================================
     S6 · warp tunnel, tiles streak past, whiteout dip
     ========================================================= */
  const w0 = T(28), w1 = T(34), WD = w1 - w0;
  const warp = K.particles($("#warp"), { mode: "warp", n: 560, seed: 33, hue: [212, 338], speed: 1 });
  drive(w0, w1, (t) => { const p = clamp((t - w0) / WD, 0, 1); warp.draw(1.5 * p + 5.2 * p * p * p); });
  tl.fromTo("#warp", { opacity: 0 }, { opacity: 1, duration: 0.5, ease: "power2.out" }, w0);
  const WT = ["c6_iridescent", "pd_aurora-borealis__13", "a1_wave", "pd_ernst-haeckel__20", "a2_city_night", "pd_celestial__12", "pd_mayer-medusae__16",
    "pd_john-martin__07", "a0_eye", "pd_aurora-borealis__04", "pd_kay-nielsen__13", "pd_principles-of-light__09", "pd_ernst-haeckel__16", "pd_celestial__02"];
  const streak = $("#streak");
  WT.forEach((n, i) => {
    const d = document.createElement("div");
    d.className = "wt";
    d.innerHTML = `<img src="assets/img/${n}.jpg" alt="" />`;
    streak.appendChild(d);
    const a = (i * 2.39996 + 0.5) % (Math.PI * 2);
    const t0 = w0 + 0.12 + i * 0.15, dur = 0.9 - i * 0.03;
    tl.fromTo(d, { x: Math.cos(a) * 70, y: Math.sin(a) * 40, scale: 0.05, filter: "blur(3px)" },
      { x: Math.cos(a) * 1300, y: Math.sin(a) * 780, scale: 2.5, filter: "blur(6px)", duration: dur, ease: "power2.in" }, t0);
    tl.fromTo(d, { opacity: 0 }, { opacity: 1, duration: 0.2, ease: "power1.out" }, t0);
  });
  tl.fromTo("#rpill", { opacity: 0, scale: 0.9, filter: "blur(10px)" }, { opacity: 1, scale: 1, filter: "blur(0px)", duration: 0.45, ease: "expo.out" }, w0 + 0.12);
  K.count(tl, $("#rpct"), 0, 100, w0 + 0.22, 2.05, (v) => Math.round(v) + "%", "power1.inOut");
  tl.fromTo("#rbar", { scaleX: 0 }, { scaleX: 1, duration: 2.05, ease: "power1.inOut" }, w0 + 0.22);
  tl.to("#rpill", { scale: 0.6, opacity: 0, filter: "blur(10px)", duration: 0.26, ease: "power3.in" }, w1 - 0.5);
  tl.fromTo("#white6", { opacity: 0 }, { opacity: 1, duration: 0.22, ease: "power2.in" }, w1 - 0.22);

  /* =========================================================
     S7 · lockup
     ========================================================= */
  const L0 = T(34);
  tl.fromTo("#white7", { opacity: 1 }, { opacity: 0, duration: 0.4, ease: "power2.out" }, L0);
  const sph7 = sphereFx($("#sph7"), { n: 1100, seed: 77, speed: 0.45, alpha: 1 });
  drive(L0, 20, (t) => sph7.draw(t - L0, kf(t, [[L0 + 0.2, 760], [L0 + 1.8, 480, "out"]])));
  tl.fromTo("#sph7Wrap", { opacity: 0 }, { opacity: 0.3, duration: 1.6, ease: "power2.out" }, L0 + 0.2);
  tl.fromTo("#lkDrop", { scale: 0.2, opacity: 0, filter: "blur(16px)" }, { scale: 1, opacity: 1, filter: "blur(0px)", duration: 0.6, ease: "expo.out" }, L0 + 0.16);
  tl.fromTo("#bloom7", { scale: 0.2, opacity: 0.9 }, { scale: 2, opacity: 0, duration: 0.7, ease: "power2.out" }, L0 + 0.16);
  tl.fromTo("#lkWord", { maxWidth: 0, marginLeft: 0 }, { maxWidth: 760, marginLeft: 30, duration: 0.65, ease: "expo.inOut" }, L0 + 0.62);
  tl.fromTo("#lkWordIn", { y: 40, opacity: 0, filter: "blur(10px)" }, { y: 0, opacity: 1, filter: "blur(0px)", duration: 0.55, ease: "expo.out" }, L0 + 0.72);
  K.type(tl, $("#urlA"), "tastemind.ai/", L0 + 1.3, 0.45);
  tl.fromTo("#urlB", { opacity: 0, filter: "blur(14px)", x: 10 }, { opacity: 1, filter: "blur(1.4px)", x: 0, duration: 0.7, ease: "expo.out" }, L0 + 1.72);
  tl.fromTo("#lkCap", { opacity: 0, y: 14 }, { opacity: 1, y: 0, duration: 0.5, ease: "expo.out" }, L0 + 2.2);
  tl.fromTo("#lkCam", { scale: 1 }, { scale: 1.05, duration: 20 - L0, ease: "none" }, L0);

  K.grain(tl, $("#grain"), 20, 9);
  return tl;
};
