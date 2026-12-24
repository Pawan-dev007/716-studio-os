/* engine.js - turns one entry of EPISODES into a paused GSAP timeline. ?ep=5 picks an episode in a browser, ?cover=1 shows its cover. */
window.buildMain = function () {
  const q = new URLSearchParams(location.search), n = +(q.get("ep") || window.EP), ep = window.EPISODES[n - 1], K = window.KIT, T = K.T, B = K.B, S = window.SET, IR = { immediateRender: false };
  const tl = gsap.timeline({ paused: true }), $ = (id) => document.getElementById(id), DUR = ep.dur || 12, END = ep.end || 19;
  window.__timelines = window.__timelines || {}; gsap.set("#end", { y: 1920 });
  $("day").textContent = "Day " + ep.day; $("next").textContent = ep.next; if (ep.free) $("free").textContent = ep.free; $("ui").innerHTML = ep.ui || "";
  const g = $("stage").getContext("2d"), paint = (b) => { g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; const z = ep.zoom ? ep.zoom(b) : 1; if (z !== 1) { g.translate(540, 1000); g.scale(z, z); g.translate(-540, -1000); } ep.draw(g, b, b * B); };
  /* the end card's shovel, asleep on the floor */
  const eg = $("endc").getContext("2d"), nap = (b) => { const c = eg; c.setTransform(1, 0, 0, 1, 0, 0); c.clearRect(0, 0, 1080, 1920); S.shadow(c, 560, 1716, 470, .35); S.shovel(c, { x: 560, y: 1640, r: 90, s: .82, mid: 1, open: 0, sy: 1 + .012 * Math.sin(b * .8) }); S.zs(c, 178, 1590, b * B, "#B4560B", .9, .62); };
  if (q.get("cover")) { $("caps").innerHTML = ""; $("ui").innerHTML = ""; const d = document.createElement("div"); d.id = "cov"; if (ep.cn) d.className = "n"; d.innerHTML = `<b>Day ${ep.day}</b><span>${ep.title}</span>`; $("caps").appendChild(d); $("day").textContent = "Episode " + n; ep.cover(g); return tl; }
  const run = (a, z, fn) => { const p = { t: a }; tl.fromTo(p, { t: a }, { t: z, duration: z - a, ease: "none", ...IR, onUpdate() { fn(p.t / B); } }, a); };
  run(0, T(END) + .5, paint); paint(0); run(T(END) - .05, DUR, nap);
  /* captions: [from, to, line 1, line 2, night?, size?] */
  ep.caps.forEach(([a, z, l1, l2, nt, size]) => { const d = document.createElement("div"); d.className = "abs cap" + (nt ? " n" : ""); if (size) d.style.fontSize = size + "px"; d.innerHTML = `<u data-layout-allow-overlap>${l1}</u>` + (l2 ? `<em data-layout-allow-overlap>${l2}</em>` : ""); d.setAttribute("data-layout-allow-overlap", ""); $("caps").appendChild(d);
    if (a <= 0) tl.fromTo(d, { y: 18 }, { y: 0, duration: .5, ease: "expo.out" }, 0); else tl.fromTo(d, { opacity: 0, y: 46, filter: "blur(16px)" }, { opacity: 1, y: 0, filter: "blur(0px)", duration: .34, ease: "expo.out" }, T(a));
    if (z < END) tl.fromTo(d, { opacity: 1, y: 0, filter: "blur(0px)" }, { opacity: 0, y: -30, filter: "blur(12px)", duration: .14, ease: "power2.in", ...IR }, T(z) - .14); });
  if (ep.tl) ep.tl(tl, T, IR, $);
  /* end card */
  tl.fromTo("#end", { y: 1920 }, { y: 0, duration: .42, ease: "expo.out" }, T(END));
  tl.set("#caps, #tag, #ui", { opacity: 0 }, T(END) + .4);   // covered by now
  tl.fromTo("#l1", { y: 90 }, { y: 0, duration: .5, ease: "expo.out" }, T(END) + .06); tl.fromTo("#l2", { opacity: 0, y: -120, rotation: -4 }, { opacity: 1, y: 0, rotation: 0, duration: .34, ease: "back.out(1.6)" }, T(END + .6));
  tl.fromTo("#logo", { opacity: 0, scale: .7 }, { opacity: 1, scale: 1, duration: .4, ease: "back.out(1.7)" }, T(END + 1.1));
  ["#free", "#tel", "#url", "#next"].forEach((s, i) => tl.fromTo(s, { opacity: 0, y: 36 }, { opacity: 1, y: 0, duration: .36, ease: "expo.out" }, T(END + 1.5 + i * .3)));
  tl.fromTo("#tel", { backgroundColor: "#0D2410" }, { backgroundColor: "#2F8A2B", duration: B, yoyo: true, repeat: 1, ease: "sine.inOut", ...IR }, T(END + 4));
  K.grain(tl, $("grain"), DUR, 7);
  return tl;
};
