/* put-the-shovel-down. One paused GSAP timeline on the 126 BPM grid: T(n) = beat n. Deterministic only. */
window.buildMain = function () {
  const tl = gsap.timeline({ paused: true });
  const $ = (id) => document.getElementById(id), K = window.KIT, T = K.T, B = K.B, IR = { immediateRender: false };
  window.__timelines = window.__timelines || {};
  const cl = (x) => Math.min(1, Math.max(0, x)), sm = (a, b, x) => { x = cl((x - a) / (b - a)); return x * x * (3 - 2 * x); }, lin = (a, b, x) => cl((x - a) / (b - a));
  const show = (el, t) => tl.set(el, { opacity: 1 }, t), hide = (el, t) => tl.set(el, { opacity: 0 }, t);

  /* ---- snow: one drawing, two canvases (under the button; over the property) ---- */
  const snow = window.makeSnow($("snow"), $("logoimg")), snow2 = window.makeSnow($("snow2"), $("logoimg"));
  $("asph").getContext("2d").drawImage(snow.ASPH, 0, 0); snow.mound($("mound").getContext("2d"));
  const run = (a, z, fn) => { const p = { t: T(a) }, e = z >= 42 ? 20 : T(z); tl.fromTo(p, { t: T(a) }, { t: e, duration: e - T(a), ease: "none", ...IR, onUpdate() { fn(p.t / B, p.t); } }, T(a)); };
  run(0, 16.1, (b, t) => snow.draw(b, t)); snow.draw(0, 0);
  run(26.6, 42, (b, t) => snow2.draw(b, t));

  /* ---- 1 night (0-6) ---- */
  tl.fromTo("#h1", { y: 20 }, { y: 0, duration: .45, ease: "expo.out" }, 0);
  tl.fromTo("#h2", { y: 44 }, { y: 0, duration: .55, ease: "expo.out" }, 0);
  tl.fromTo("#wx", { y: 90 }, { y: 0, duration: .6, ease: "expo.out" }, 0);
  const HR = ["10 PM", "", "12", "", "2", "", "4", "", "6 AM"], HV = [.16, .3, .46, .62, .86, 1, .9, .72, .5];
  HV.forEach((v, i) => { const x = i * 96.25, b = document.createElement("div"); b.className = "bar" + (i === 5 ? " hot" : ""); b.style.left = x + "px"; b.style.height = Math.round(v * 178) + "px"; $("bars").appendChild(b);
    if (HR[i]) { const l = document.createElement("div"); l.className = "bl"; l.setAttribute("data-layout-allow-occlusion", ""); l.textContent = HR[i]; l.style.left = x - 24 + "px"; $("bars").appendChild(l); }
    tl.fromTo(b, { scaleY: .06 }, { scaleY: 1, duration: .4, ease: "back.out(1.5)" }, T(.4 + i * .42)); });
  K.count(tl, $("wnum"), 0, 14, T(.4), T(3.9), null, "power1.inOut");
  // the chore lands in the snow
  tl.fromTo("#rem", { opacity: 1, y: -1500, rotation: -9 }, { opacity: 1, y: 0, rotation: -2.2, duration: .36, ease: "power2.in", ...IR }, T(4.92) - .36);
  tl.fromTo("#rem", { y: 0, scaleY: 1 }, { y: 16, scaleY: .94, duration: .07, yoyo: true, repeat: 1, ease: "power2.out", ...IR }, T(4.92));
  tl.fromTo("#night", { y: 0 }, { y: 10, duration: .05, yoyo: true, repeat: 3, ease: "none", ...IR }, T(4.92));

  /* ---- 2 flick it away (6-7.7) ---- */
  tl.fromTo("#tap", { x: 980, y: 1640, opacity: 0, scale: 1 }, { x: 800, y: 1362, opacity: 1, duration: .32, ease: "power3.out", ...IR }, T(5.5));
  tl.to("#tap", { scale: .82, duration: .07 }, T(6.2)); tl.to("#tap", { x: 180, y: 1290, duration: .22, ease: "power2.in" }, T(6.35)); tl.to("#tap", { opacity: 0, scale: 1.2, duration: .14 }, T(6.35) + .2);
  tl.to("#rem", { x: -90, rotation: -5, duration: .09, ease: "power1.in" }, T(6.35)); tl.to("#rem", { x: -1500, y: -330, rotation: -48, duration: .34, ease: "power1.in" }, T(6.35) + .09); hide("#rem", T(7.4));
  tl.to("#h1,#h2", { x: -260, opacity: 0, filter: "blur(16px)", duration: .22, ease: "power2.in", stagger: .03 }, T(6.35));
  tl.fromTo("#h3", { opacity: 0, x: 240, filter: "blur(18px)" }, { opacity: 1, x: 0, filter: "blur(0px)", duration: .4, ease: "expo.out" }, T(6.9));

  /* ---- 3 buried; tap (7.7-10) ---- */
  tl.fromTo("#btn", { opacity: 0, scale: .5, y: 60 }, { opacity: 1, scale: 1, y: 0, duration: .42, ease: "back.out(1.9)" }, T(7.8));
  tl.fromTo("#tap", { x: 960, y: 1420, opacity: 0, scale: 1 }, { x: 872, y: 1118, opacity: 1, scale: 1, duration: .32, ease: "power3.out", ...IR }, T(8.35));
  tl.fromTo("#btn", { scale: 1 }, { scale: .94, duration: .07, ...IR }, T(9.15)); tl.to("#btn", { scale: 1, duration: .1 }, T(9.15) + .07);
  tl.to("#tap", { scale: .8, duration: .06 }, T(9.15)); tl.to("#tap", { scale: 1.3, opacity: 0, duration: .16 }, T(9.15) + .07);
  tl.to("#btnt", { opacity: 0, scale: .9, duration: .1 }, T(9.15) + .1);
  // button -> blade -> off the top
  tl.fromTo("#btn", { left: 110, width: 860, height: 170, top: 985, borderRadius: "85px 85px 85px 85px" }, { left: 88, width: 904, height: 78, top: 1050, borderRadius: "60px 60px 14px 14px", duration: .13, ease: "power2.out", ...IR }, T(9.15) + .12);
  tl.fromTo("#btn", { y: 0 }, { y: -1400, duration: .15, ease: "power2.in", ...IR }, T(9.15) + .25); hide("#btn", T(10) + .02);

  /* ---- 4 the drop (10-15.4) ---- */
  hide("#night", T(9.6)); show("#big", T(9.6));
  const jolt = K.rng(4); for (let i = 0; i < 26; i++) { const a = 9 * (1 - i / 30); tl.set("#big,#snow", { x: (jolt() - .5) * a, y: (jolt() - .5) * a }, T(10) + i * .06); } tl.set("#big,#snow", { x: 0, y: 0 }, T(10) + 26 * .06);
  tl.fromTo("#d2", { opacity: 0, scale: 1.5, filter: "blur(22px)" }, { opacity: 1, scale: 1, filter: "blur(0px)", duration: .32, ease: "expo.out" }, T(13.7));
  tl.fromTo("#d1", { scale: 1 }, { scale: 1.03, duration: T(2.8), ease: "none", ...IR }, T(12.6));

  /* ---- 5 pull out to the property (15.4-27) ---- */
  const yard = window.makeYard($("yard"), $("logoimg")), Z0 = 5.12, Z1 = 1.45, zoom = gsap.parseEase("power3.inOut");
  const zAt = (b) => Z0 * Math.pow(Z1 / Z0, zoom(lin(15.5, 16.8, b)));
  const passA = [18.7, 21.1], passB = [22.6, 25.0], pass = (b) => { for (const [a, z] of [passA, passB]) if (b >= a && b < z) return 430 + 1230 * Math.pow(lin(a, z, b), 1.3); return null; };
  const st = (b, t) => ({ b, time: t, cx: 650, cy: 640 + 117 * zoom(lin(15.5, 16.8, b)), z: zAt(b) * (1 + .05 * lin(16.7, 27, b)), rot: -2.4 * sm(15.5, 17, b) + 4.4 * sm(16.8, 27, b),
    blade: pass(b), fill: b < 20.95 ? sm(17.5, 18.6, b) : b < 24.85 ? sm(21.4, 22.5, b) : 0, bank: 1, night: sm(21.2, 22.3, b) * (1 - sm(25, 26.4, b)), fall: b < 20 ? .12 + .88 * sm(17.2, 17.9, b) - .6 * sm(19.4, 20.8, b) : .4 + .6 * sm(21.2, 22, b) - .75 * sm(24, 25.2, b) });
  run(15.2, 28.1, (b, t) => yard.draw(st(b, t)));
  tl.fromTo("#yard", { opacity: 0 }, { opacity: 1, duration: .13, ease: "none", ...IR }, T(15.22));
  { const p = { b: 15.3 }; tl.fromTo(p, { b: 15.3 }, { b: 16, duration: T(.7), ease: "none", ...IR, onUpdate() { gsap.set("#big,#snow", { scale: zAt(p.b) / Z0, transformOrigin: "540px 960px" }); } }, T(15.3)); }
  hide("#big", T(16.05)); hide("#snow", T(16.05));

  tl.fromTo("#panel", { opacity: 1, y: 900 }, { opacity: 1, y: 0, duration: .55, ease: "expo.out", ...IR }, T(16.2));
  const tick = (i, n) => { tl.fromTo("#r" + i + " i", { backgroundColor: "#C6D2DB" }, { backgroundColor: "#2F8A2B", duration: .1 }, T(n)); tl.fromTo("#r" + i + " i", { scale: 1 }, { scale: 1.34, duration: .1, yoyo: true, repeat: 1, ease: "power2.out", ...IR }, T(n));
    tl.fromTo("#r" + i + " path", { strokeDasharray: 24, strokeDashoffset: 24 }, { strokeDashoffset: 0, duration: .2, ease: "power2.out" }, T(n) + .04); };
  [[0, 16.55], [1, 17.3], [2, 21.2]].forEach(([i, n]) => tl.fromTo("#r" + i, { opacity: 0, y: 34 }, { opacity: 1, y: 0, duration: .38, ease: "expo.out" }, T(n)));
  K.count(tl, $("n1"), 0, 8, T(17.5), T(1.3), (v) => Math.round(v) + " in", "none"); K.count(tl, $("n2"), 0, 11, T(21.4), T(1.3), (v) => Math.round(v) + " in", "none");
  tick(0, 17); tick(1, 20.6); tick(2, 24.5);

  /* ---- 6 close (27-42) ---- */
  show("#snow2", T(26.6));
  tl.to("#panel", { y: 900, duration: .4, ease: "power3.in" }, T(26.7)); hide("#yard", T(28.1)); hide("#panel", T(27.9));
  tl.fromTo("#l1", { opacity: 0, y: 60, filter: "blur(18px)" }, { opacity: 1, y: 0, filter: "blur(0px)", duration: .45, ease: "expo.out" }, T(28));
  tl.fromTo("#shovel", { opacity: 1, y: -1750, x: 0, rotation: 5 }, { opacity: 1, y: 0, x: 0, rotation: 0, duration: .34, ease: "power2.in", ...IR }, T(29) - .34);
  tl.fromTo("#mound", { opacity: 1, scaleX: .5, scaleY: .1 }, { opacity: 1, scaleX: 1, scaleY: 1, duration: .2, ease: "back.out(2)", transformOrigin: "50% 80%", ...IR }, T(29) - .02);
  tl.fromTo("#shovel", { rotation: 0 }, { rotation: 3.2, duration: .06, yoyo: true, repeat: 5, ease: "sine.inOut", ...IR }, T(29));
  tl.fromTo("#shovel", { rotation: 0, x: 0, y: 0 }, { rotation: -4, duration: .16, ease: "sine.out", ...IR }, T(30.1));
  tl.to("#shovel", { rotation: 90, x: -330, y: 4, duration: .42, ease: "power2.in" }, T(30.1) + .16);
  const land = T(30.1) + .58; tl.to("#shovel", { rotation: 82, y: -24, duration: .11, ease: "power1.out" }, land); tl.to("#shovel", { rotation: 90, y: 4, duration: .1, ease: "power1.in" }, land + .11);
  tl.fromTo("#l2", { opacity: 0, y: -260, rotation: -5, filter: "blur(14px)" }, { opacity: 1, y: 0, rotation: 0, filter: "blur(0px)", duration: .4, ease: "power3.in" }, land - .4);
  tl.fromTo("#close", { y: 0 }, { y: 12, duration: .05, yoyo: true, repeat: 3, ease: "none", ...IR }, land);
  tl.fromTo("#logo", { opacity: 0, scale: .6, y: 40 }, { opacity: 1, scale: 1, y: 0, duration: .5, ease: "back.out(1.7)" }, T(32.3));
  tl.fromTo("#free", { opacity: 0, y: 40 }, { opacity: 1, y: 0, duration: .42, ease: "expo.out" }, T(33));
  tl.fromTo("#tel", { opacity: 0, y: 60 }, { opacity: 1, y: 0, duration: .45, ease: "expo.out" }, T(33.5));
  tl.fromTo("#url", { opacity: 0, y: 40 }, { opacity: 1, y: 0, duration: .45, ease: "expo.out" }, T(34));
  tl.fromTo("#close", { scale: 1 }, { scale: 1.035, duration: 20 - T(32), ease: "none", transformOrigin: "50% 45%", ...IR }, T(32));
  for (const n of [36, 39]) tl.fromTo("#tel", { backgroundColor: "#0D2410" }, { backgroundColor: "#2F8A2B", duration: B, yoyo: true, repeat: 1, ease: "sine.inOut", ...IR }, T(n));
  K.grain(tl, $("grain"), 20, 7);
  return tl;
};
