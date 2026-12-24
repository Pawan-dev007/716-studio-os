/* one-crew-all-year. One paused GSAP timeline on the 126 BPM grid: T(n) = beat n. Deterministic only. */
window.buildMain = function () {
  const tl = gsap.timeline({ paused: true });
  const $ = (id) => document.getElementById(id), K = window.KIT, T = K.T, B = K.B;
  window.__timelines = window.__timelines || {};
  const IR = { immediateRender: false };
  const hide = (el, t) => tl.set(el, { opacity: 0 }, t);

  /* ---- ambience: petals, leaves and flakes drifting behind everything ---- */
  const drift = (() => {
    const c = $("drift"), g = c.getContext("2d"), r = K.rng(17);
    const P = Array.from({ length: 24 }, (_, i) => ({ x: r(), y: r(), z: .4 + r() * .6, a: r() * 6.28, k: i % 4 }));
    const col = ["rgba(150,180,205,.55)", "rgba(212,114,26,.42)", "rgba(74,150,60,.38)", "rgba(240,190,40,.5)"];
    return { draw(t) { g.clearRect(0, 0, 1080, 1920); for (const p of P) { const y = ((p.y + t * .035 * (.6 + p.z)) % 1) * 2020 - 50, x = p.x * 1080 + Math.sin(t * .8 + p.a) * 34; g.save(); g.translate(x, y); g.rotate(p.a + t * .6 * (p.k - 1.5)); g.fillStyle = col[p.k]; const s = 8 + p.z * 13; g.beginPath(); if (p.k === 0) g.arc(0, 0, s * .5, 0, 6.284); else { g.moveTo(-s, 0); g.quadraticCurveTo(0, -s * .9, s, 0); g.quadraticCurveTo(0, s * .9, -s, 0); } g.fill(); g.restore(); } } };
  })();
  K.bindCanvas(tl, drift, 0, 20);

  /* ---- 1 open (0-5) ---- */
  tl.fromTo("#hook1", { y: 22 }, { y: 0, duration: .4, ease: "expo.out" }, 0);
  tl.fromTo("#hook2", { y: 44 }, { y: 0, duration: .5, ease: "expo.out" }, 0);   // both lines on frame 0: it is the cover
  const rot = [-1.6, 1.3, -1.1, 1.8];
  ["r1", "r2", "r3", "r4"].forEach((id, i) => {
    const at = i ? T(1 + i * .85) : 0;
    tl.fromTo("#" + id, { y: i ? 260 : 120, opacity: i ? 0 : 1, rotation: rot[i] * 3.4, scale: .94 }, { y: 0, opacity: 1, rotation: rot[i], scale: 1, duration: .5, ease: "back.out(1.5)" }, at);
    if (i) for (let j = 0; j < i; j++) tl.to("#r" + (j + 1), { y: "-=7", duration: .1, ease: "power2.out", yoyo: true, repeat: 1 }, at + .12);
  });
  tl.fromTo("#r4", { x: 0 }, { x: 9, duration: .05, repeat: 7, yoyo: true, ease: "none", ...IR }, T(4.2));
  // collapse into the search bar
  ["r1", "r2", "r3", "r4"].forEach((id, i) => tl.to("#" + id, { y: 960 - (749 + i * 202), scaleX: .1, scaleY: .5, rotation: 0, opacity: 0, filter: "blur(6px)", duration: .32, ease: "power3.in" }, T(5) + (3 - i) * .025));
  tl.to("#hook1,#hook2", { y: -90, opacity: 0, filter: "blur(14px)", duration: .3, ease: "power2.in", stagger: .04 }, T(5));

  /* ---- 2 ask (5.5-10) ---- */
  tl.fromTo("#bar", { opacity: 1, scaleX: .1667, scaleY: .7 }, { opacity: 1, scaleX: 1, scaleY: 1, duration: .45, ease: "expo.out", ...IR }, T(5.75));
  tl.fromTo("#barin,#q", { opacity: 0 }, { opacity: 1, duration: .2, ...IR }, T(6.1));
  tl.fromTo("#go", { opacity: 0, scale: .3 }, { opacity: 1, scale: 1, duration: .4, ease: "back.out(1.9)", ...IR }, T(6.2));
  K.type(tl, $("qt"), "one crew for my yard, all year", T(6.4), T(2.35));
  ["#c1", "#c2", "#c3"].forEach((c, i) => tl.fromTo(c, { y: 50, opacity: 0, scale: .85 }, { y: 0, opacity: 1, scale: 1, duration: .38, ease: "back.out(1.8)" }, T([7.3, 7.9, 8.5][i])));
  tl.fromTo("#ask", { scale: 1 }, { scale: 1.045, duration: T(3.9), ease: "none", transformOrigin: "50% 50%", ...IR }, T(6));
  // fingertip
  tl.fromTo("#tap", { x: 1000, y: 1330, opacity: 0, scale: 1 }, { x: 962, y: 962, opacity: 1, duration: .42, ease: "power3.out" }, T(8.7));
  tl.to("#tap", { scale: .78, duration: .07 }, T(9.6)); tl.to("#tap", { scale: 1.3, opacity: 0, duration: .22 }, T(9.6) + .08);
  tl.to("#go", { scale: .86, duration: .07 }, T(9.6)); tl.to("#go", { scale: 1, duration: .14 }, T(9.6) + .07);
  K.ripple(tl, $("ask"), 944, 960, T(9.6), "#D4721A", 150);
  tl.to(["#c1", "#c2", "#c3"], { y: -30, opacity: 0, duration: .16, stagger: .02, ease: "power2.in" }, T(9.65));
  tl.to("#barin,#go", { opacity: 0, duration: .14 }, T(9.75));

  /* ---- 3 the year (10-31.5) ---- */
  const yard = window.makeYard($("yard"));
  { const p = { t: T(9.8) }; tl.fromTo(p, { t: T(9.8) }, { t: 20, duration: 20 - T(9.8), ease: "none", onUpdate() { yard.draw(p.t); } }, T(9.8)); yard.draw(T(10)); }
  tl.fromTo("#map", { opacity: 1, clipPath: "inset(508px 0px 292px 0px round 80px)" }, { opacity: 1, clipPath: "inset(0px 0px 0px 0px round 56px)", duration: .42, ease: "expo.out", ...IR }, T(9.9));
  hide("#bar", T(10.15));
  const bump = (t) => tl.fromTo("#map", { scale: 1 }, { scale: 1.014, duration: .08, yoyo: true, repeat: 1, ease: "power1.out", ...IR }, t);

  const SEAS = [10.1, 14.4, 18.4, 23, 28];
  SEAS.forEach((n, i) => {
    tl.fromTo("#w" + i, { yPercent: 105 }, { yPercent: 0, duration: .42, ease: "expo.out" }, T(n));
    tl.fromTo("#w" + i, { opacity: 0 }, { opacity: 1, duration: .02 }, T(n)); if (i < 4) hide("#w" + i, T(SEAS[i + 1]) + .28);
    if (i < 4) tl.fromTo("#w" + i, { yPercent: 0 }, { yPercent: -105, duration: .34, ease: "power3.inOut", ...IR }, T(SEAS[i + 1]) - .08);
  });
  // month dial
  const MON = ["Dec", "Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov"];
  ["stripA", "stripB"].forEach((id) => { for (let i = -4; i < 18; i++) { const s = document.createElement("span"); s.textContent = MON[(i + 12) % 12]; s.setAttribute("data-layout-allow-overlap", ""); s.style.left = 395 + i * 170 + "px"; $(id).appendChild(s); } });
  window.TICKS = [11.4, 12.9, 14.4, 15.5, 17, 18.4, 20, 21.5, 23, 24.2, 26, 28];
  tl.set("#stripA,#stripB", { x: 0 }, 0);
  window.TICKS.forEach((n, i) => tl.fromTo("#stripA,#stripB", { x: -170 * i }, { x: -170 * (i + 1), duration: .36, ease: "back.out(1.25)", ...IR }, T(n)));
  // only the month in the window (and the one rolling in) exists in the orange strip
  { const sp = $("stripB").children; gsap.set(sp, { opacity: 0 }); gsap.set(sp[4], { opacity: 1 });
    window.TICKS.forEach((n, i) => { tl.set(sp[5 + i], { opacity: 1 }, T(n)); tl.set(sp[4 + i], { opacity: 0 }, T(n) + .3); }); }
  // grey strip: a month exists only while it is in view and not covered by the window
  { const sa = $("stripA").children; gsap.set(sa, { opacity: 0 }); [2, 3, 5, 6].forEach((j) => gsap.set(sa[j], { opacity: 1 }));
    window.TICKS.forEach((n, i) => { const c = 5 + i, t = T(n); tl.set(sa[c - 1], { opacity: 1 }, t + .06); if (sa[c + 2]) tl.set(sa[c + 2], { opacity: 1 }, t + .12); tl.set(sa[c], { opacity: 0 }, t + .2); if (sa[c - 3]) tl.set(sa[c - 3], { opacity: 0 }, t + .2); }); }
  tl.fromTo("#dial", { y: 120, opacity: 0 }, { y: 0, opacity: 1, duration: .5, ease: "expo.out" }, T(10.3));
  tl.fromTo(".tk", { y: 90, opacity: 0 }, { y: 0, opacity: 1, duration: .45, ease: "expo.out", stagger: .05 }, T(10.55));
  [13.6, 17.9, 22.9, 27.7].forEach((n, i) => {
    const k = "#k" + i, path = document.querySelector(k + " path");
    tl.fromTo(k + " i", { backgroundColor: "#D9D4C6" }, { backgroundColor: "#2F8A2B", duration: .12 }, T(n));
    tl.fromTo(k + " i", { scale: 1 }, { scale: 1.32, duration: .1, yoyo: true, repeat: 1, ease: "power2.out", ...IR }, T(n));
    tl.fromTo(path, { strokeDasharray: 24, strokeDashoffset: 24 }, { strokeDashoffset: 0, duration: .22, ease: "power2.out" }, T(n) + .04);
  });
  bump(T(14.4)); bump(T(18.4)); bump(T(23)); bump(T(28));

  /* ---- 4 plan card (31.5-35.5) ---- */
  const P0 = T(31.4);
  tl.to("#dial", { y: 260, opacity: 0, duration: .3, ease: "power3.in" }, P0); tl.to(".tk", { y: 200, opacity: 0, duration: .26, ease: "power3.in", stagger: .02 }, P0 - .05);
  tl.fromTo("#w4", { yPercent: 0 }, { yPercent: -105, duration: .26, ease: "power3.in", ...IR }, P0); hide("#w4", P0 + .27);
  tl.fromTo("#plan", { opacity: 1, y: 1500 }, { opacity: 1, y: 0, duration: .62, ease: "expo.out", ...IR }, P0 + .1);
  tl.fromTo("#map", { left: 60, top: 372, width: 960, height: 960, borderRadius: 56 }, { left: 88, top: 264, width: 904, height: 440, borderRadius: 42, duration: .6, ease: "expo.inOut", ...IR }, P0);
  tl.set("#map", { boxShadow: "none" }, P0 + .5);
  tl.fromTo("#pt", { y: 40, opacity: 0 }, { y: 0, opacity: 1, duration: .4, ease: "expo.out" }, T(31.9));
  ["#p0", "#p1", "#p2", "#p3"].forEach((p, i) => { const t = T(32.2 + i * .28); tl.fromTo(p, { x: -26, opacity: 0 }, { x: 0, opacity: 1, duration: .32, ease: "expo.out" }, t); tl.fromTo(p + " i", { scale: 0 }, { scale: 1, duration: .34, ease: "back.out(2.2)" }, t + .02); });
  tl.fromTo("#off", { opacity: 0, y: 40 }, { opacity: 1, y: 0, duration: .35, ease: "expo.out" }, T(33.1));
  K.count(tl, $("offn"), 0, 100, T(33.1), .62, (v) => "$" + Math.round(v), "power3.out");
  tl.fromTo("#offn", { scale: 1 }, { scale: 1.07, duration: .1, yoyo: true, repeat: 1, transformOrigin: "0% 60%", ...IR }, T(33.1) + .5);
  tl.fromTo("#est", { opacity: 0, y: 40 }, { opacity: 1, y: 0, duration: .35, ease: "expo.out" }, T(33.4));
  tl.fromTo("#tap", { x: 900, y: 1760, opacity: 0, scale: 1 }, { x: 690, y: 1462, opacity: 1, scale: 1, duration: .4, ease: "power3.out", ...IR }, T(34.4));
  tl.fromTo("#tap", { scale: 1 }, { scale: .78, duration: .07, ...IR }, T(35.4)); tl.to("#tap", { scale: 1.3, opacity: 0, duration: .2 }, T(35.4) + .07);
  tl.fromTo("#est", { scale: 1, backgroundColor: "#0D2410" }, { scale: .965, backgroundColor: "#2F8A2B", duration: .08, ...IR }, T(35.4)); tl.to("#est", { scale: 1, duration: .14 }, T(35.4) + .08);
  K.ripple(tl, $("s1"), 690, 1462, T(35.4), "#ffffff", 200);

  /* ---- 5 close (36-42) ---- */
  const C0 = T(36);
  tl.fromTo("#plan", { y: 0, opacity: 1, scale: 1, filter: "blur(0px)" }, { y: -260, opacity: 0, scale: .86, filter: "blur(16px)", duration: .28, ease: "power3.in", ...IR }, C0 - .24);
  tl.fromTo("#map", { y: 0, opacity: 1, scale: 1, filter: "blur(0px)" }, { y: -330, opacity: 0, scale: .86, filter: "blur(16px)", duration: .28, ease: "power3.in", ...IR }, C0 - .24);
  tl.fromTo("#l1", { opacity: 0, y: 70, scale: 1.08, filter: "blur(20px)" }, { opacity: 1, y: 0, scale: 1, filter: "blur(0px)", duration: .45, ease: "expo.out" }, C0);
  tl.fromTo("#l2a", { opacity: 0, y: 70, filter: "blur(20px)" }, { opacity: 1, y: 0, filter: "blur(0px)", duration: .45, ease: "expo.out" }, T(36.5));
  tl.fromTo("#l2b", { opacity: 0, y: 70, scale: 1.2, filter: "blur(20px)" }, { opacity: 1, y: 0, scale: 1, filter: "blur(0px)", duration: .55, ease: "expo.out" }, T(37));
  tl.fromTo("#logo", { opacity: 0, scale: .7, y: 30 }, { opacity: 1, scale: 1, y: 0, duration: .5, ease: "back.out(1.7)" }, T(37.5));
  tl.fromTo("#tel", { opacity: 0, y: 60 }, { opacity: 1, y: 0, duration: .45, ease: "expo.out" }, T(38));
  tl.fromTo("#url", { opacity: 0, y: 40 }, { opacity: 1, y: 0, duration: .45, ease: "expo.out" }, T(38.4));
  tl.fromTo("#close", { scale: .985 }, { scale: 1.035, duration: 20 - C0, ease: "none", transformOrigin: "50% 48%" }, C0);
  tl.fromTo("#tel", { backgroundColor: "#0D2410" }, { backgroundColor: "#2F8A2B", duration: B, yoyo: true, repeat: 1, ease: "sine.inOut", ...IR }, T(40));
  K.grain(tl, $("grain"), 20, 7);
  return tl;
};
