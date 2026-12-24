/* f02 · tastecraft — "build it with taste". All positions are absolute 1920×1080 px. */
window.buildMain = function () {
  const K = window.KIT, T = K.T;
  const tl = gsap.timeline({ paused: true });
  const $ = (s, r) => (r || document).querySelector(s);
  const $$ = (s, r) => Array.from((r || document).querySelectorAll(s));
  const IMG = "assets/img/";
  const CK = '<svg viewBox="0 0 24 24"><path d="M6 12.5l4 4 8-9" /></svg>';

  // split text nodes into word spans, keep inline elements (e.g. the serif "taste") whole
  function splitKeep(el) {
    const out = [];
    Array.from(el.childNodes).forEach((n) => {
      if (n.nodeType === 3) {
        const frag = document.createDocumentFragment();
        n.textContent.split(/(\s+)/).forEach((w) => {
          if (!w) return;
          if (/^\s+$/.test(w)) { frag.appendChild(document.createTextNode(w)); return; }
          const s = document.createElement("span"); s.textContent = w; s.style.display = "inline-block"; frag.appendChild(s); out.push(s);
        });
        el.replaceChild(frag, n);
      } else if (n.nodeType === 1) { n.style.display = "inline-block"; out.push(n); }
    });
    return out;
  }
  const words = (tl0, el, t, stg, y) => tl0.fromTo(splitKeep(el), { opacity: 0, y: y ?? 14, filter: "blur(8px)" }, { opacity: 1, y: 0, filter: "blur(0px)", duration: 0.4, ease: "expo.out", stagger: stg ?? 0.04 }, t);
  const appear = (sel, t, o) => tl.fromTo(sel, Object.assign({ opacity: 0, y: 14, filter: "blur(8px)" }, (o && o.from) || {}), Object.assign({ opacity: 1, y: 0, filter: "blur(0px)", duration: 0.4, ease: "expo.out" }, (o && o.to) || {}), t);
  function rip(_tl, parent, x, y, t, color, size) {
    const r = document.createElement("div"), d = size || 90;
    Object.assign(r.style, { position: "absolute", left: x - d / 2 + "px", top: y - d / 2 + "px", width: d + "px", height: d + "px", borderRadius: "50%",
      border: `3px solid ${color || "#fff"}`, pointerEvents: "none", opacity: 0, zIndex: 60 });
    parent.appendChild(r);
    tl.set(r, { opacity: 0.9, scale: 0.3 }, t);
    tl.to(r, { scale: 1.8, opacity: 0, duration: 0.5, ease: "expo.out" }, t);
  }
  const pop = (sel, t, stg) => tl.fromTo(sel, { opacity: 0, scale: 0.7 }, { opacity: 1, scale: 1, duration: 0.36, ease: "back.out(2)", stagger: stg || 0 }, t);

  /* ================= builders ================= */
  const DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat"];
  const TIMES = ["10:00", "14:00", "19:00"];
  const CLS = [["Wheel", "4 left"], ["Glaze", "6 left"], ["Raku", "2 left"]];
  const BOOKED = [0, 2, 5, 7, 8, 11, 13, 16, 17];
  const LOCK = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="5" y="11" width="14" height="9" rx="2" /><path d="M8 11V8a4 4 0 0 1 8 0v3" /></svg>';
  function siteHTML(theme, final) {
    let cal = '<div class="s-days">' + DAYS.map((d, c) => `<span style="left:${90 + c * 168}px">${d}</span>`).join("") + "</div>";
    TIMES.forEach((tm, r) => {
      cal += `<div class="s-tm" style="top:${50 + r * 62}px">${tm}</div>`;
      DAYS.forEach((d, c) => {
        const i = r * 6 + c;
        cal += `<div class="s-slot${final && BOOKED.includes(i) ? " on" : ""}" style="left:${90 + c * 168}px;top:${34 + r * 62}px"><span>${CLS[r][0]}</span><small>${CLS[r][1]}</small><b class="bk">Booked</b></div>`;
      });
    });
    const tiles = [["a4_ceramics_shelf", "Stoneware"], ["pd_karl-blossfeldt__00", "Seed pods"], ["pd_karl-blossfeldt__09", "Bud vase"], ["pd_karl-blossfeldt__03", "Fern study"]]
      .map(([n, cap], i) => `<div class="s-tile" style="left:${i * 277}px"><img src="${IMG}${n}.jpg" alt="" /><span>${cap}</span></div>`).join("");
    const sk = final ? "" : [
      ["sk-img", 600, 112, 544, 416, 20], ["sk-h", 48, 172, 470, 52, 12], ["sk-h", 48, 240, 330, 52, 12],
      ["sk-sub", 48, 342, 440, 16, 8], ["sk-sub", 48, 374, 410, 16, 8], ["sk-sub", 48, 406, 270, 16, 8], ["sk-cta", 48, 460, 330, 56, 28],
      ["sk-gh", 48, 596, 220, 28, 8], ["sk-gal", 48, 642, 263, 220, 16], ["sk-gal", 325, 642, 263, 220, 16], ["sk-gal", 602, 642, 263, 220, 16], ["sk-gal", 879, 642, 263, 220, 16],
    ].map(([c, x, y, w, h, r]) => `<div class="sk ${c}" style="left:${x}px;top:${y}px;width:${w}px;height:${h}px;border-radius:${r}px"></div>`).join("");
    return `<div class="site ${theme}${final ? " final" : ""}">
      <div class="s-nav"><div class="s-logo"><i></i>Clay &amp; Kiln</div><div class="s-links"><span>Classes</span><span>Shop</span><span>Visit</span></div><div class="s-book">Book</div></div>
      <div class="s-kick">CERAMICS STUDIO · PORTO</div>
      <div class="s-h1"><span class="h-old">Made slowly, by hand.</span><span class="h-new">Slow clay. Warm hands.</span></div>
      <div class="s-sub">Wheel classes, glaze nights and small-batch pieces from a sunlit studio by the river.</div>
      <div class="s-ctas"><span class="s-btn">Book a class</span><span class="s-btn ghost">Visit the shop</span></div>
      <div class="s-img"><img src="${IMG}a3_potter.jpg" alt="" /></div>
      <div class="s-gh">From the kiln<small>Shop all →</small></div>
      <div class="s-gal">${tiles}</div>
      <div class="s-ch">Classes this week<span class="s-pay">${LOCK}Secure checkout</span><span class="s-btn s-cbook">Book a class</span></div>
      <div class="s-cal">${cal}</div>
      ${sk}
    </div>`;
  }
  $("#b-sand").innerHTML = siteHTML("sand", false);
  $("#b-kiln").innerHTML = siteHTML("kiln", true);
  $("#d-site").innerHTML = siteHTML("kiln", true);
  $("#d-site").insertAdjacentHTML("beforeend", '<div class="shine" id="d-shine"></div>');

  // phone (mobile view)
  const gal = [["a4_ceramics_shelf", 0, 0], ["pd_karl-blossfeldt__00", 174, 0], ["pd_karl-blossfeldt__09", 0, 166], ["pd_karl-blossfeldt__03", 174, 166]]
    .map(([n, x, y]) => `<div style="left:${x}px;top:${y}px"><img src="${IMG}${n}.jpg" alt="" /></div>`).join("");
  const mrows = [["Wheel basics", "Sat 10:00", "2 left"], ["Glaze night", "Thu 19:00", "4 left"], ["Raku weekend", "Sat 14:00", "1 left"], ["Wheel basics", "Sun 10:00", "6 left"]]
    .map(([a, b, c], i) => `<div class="m-row" style="top:${1132 + i * 66}px">${a}<small>${b}</small><em>${c}</em></div>`).join("");
  $("#b-msite").innerHTML = `<div class="m-nav"><span class="m-logo"><i></i>Clay &amp; Kiln</span><span class="m-burger"><i></i><i></i></span></div>
    <div class="m-img"><img src="${IMG}a3_potter.jpg" alt="" /></div><div class="m-kick">CERAMICS STUDIO · PORTO</div>
    <div class="m-h1">Slow clay. Warm hands.</div><div class="m-sub">Wheel classes, glaze nights and small-batch pieces.</div>
    <div class="m-btn">Book a class</div><div class="m-gh">From the kiln</div><div class="m-gal">${gal}</div><div class="m-ch">This week</div>${mrows}`;

  // agent steps
  const STEPS = [["Planning 4 pages", "home · classes · shop · visit"], ["Generating hero", "warm light"], ["Adding class calendar", "18 slots"], ["Connecting payments", "checkout"], ['Writing copy with <span class="serif">taste</span>', ""]];
  $("#b-steps").innerHTML = STEPS.map(([l, m], i) => `<div class="st" style="top:${212 + i * 54}px"><span class="ck"><svg class="spin" viewBox="0 0 28 28"><circle cx="14" cy="14" r="11" fill="none" stroke="rgba(255,255,255,.14)" stroke-width="2.5" /><circle cx="14" cy="14" r="11" fill="none" stroke="#FF8FBE" stroke-width="2.5" stroke-linecap="round" stroke-dasharray="18 52" /></svg><span class="done">${CK}</span></span><span>${l}</span>${m ? `<small>${m}</small>` : ""}</div>`).join("");

  // cloud table
  const ROWS = [["IA", "Ines A.", "Wheel basics", "Sat 10:00", "€48", "#FF8FBE"], ["TK", "Theo K.", "Glaze night", "Thu 19:00", "€42", "#9DB0FF"], ["MR", "Mara R.", "Raku weekend", "Sat 14:00", "€65", "#FFB27A"],
    ["JP", "Jun P.", "Wheel basics", "Sun 10:00", "€48", "#C7A2FF"], ["SD", "Sol D.", "Glaze night", "Thu 19:00", "€42", "#7FE0B6"], ["LB", "Lena B.", "Wheel basics", "Sat 10:00", "€48", "#FFD27A"], ["NO", "Nico O.", "Raku weekend", "Sat 14:00", "€65", "#8FD3FF"]];
  $("#b-tbody").innerHTML = ROWS.map(([ini, n, c, w, p, col], i) => `<div class="tr" style="top:${i * 64}px"><div class="hl"></div><span class="g"><i style="background:${col}">${ini}</i>${n}</span><span class="c">${c}</span><span class="w">${w}</span><span class="p">${p} · paid</span></div>`).join("");

  /* ================= A · horizon, prompt, send, beam (b0 → b5.5) ================= */
  tl.fromTo("#a-hzw", { y: 420, opacity: 0 }, { y: 0, opacity: 1, duration: 1.2, ease: "expo.out" }, 0);
  tl.fromTo("#a-mka", { x: -16, y: -16, opacity: 0 }, { x: 0, y: 0, opacity: 1, duration: 0.6, ease: "expo.out" }, 0.22);
  tl.fromTo("#a-mkb", { x: 16, y: 16, opacity: 0 }, { x: 0, y: 0, opacity: 1, duration: 0.6, ease: "expo.out" }, 0.28);
  K.blurReveal(tl, $("#a-word"), 0.34, 0.5, { y: 22 });
  tl.fromTo("#a-lock", { scale: 0.95 }, { scale: 1, duration: 0.4, ease: "power2.out" }, 0.2);
  tl.to("#a-lock", { y: -186, scale: 0.5, duration: 0.5, ease: "power3.inOut" }, T(1.6));
  tl.fromTo("#a-hz", { y: 0 }, { y: 150, duration: 0.6, ease: "power3.inOut" }, T(1.6));
  tl.fromTo("#a-prompt", { y: 90, opacity: 0, scale: 0.97, filter: "blur(14px)" }, { y: 0, opacity: 1, scale: 1, filter: "blur(0px)", duration: 0.55, ease: "expo.out" }, T(1.7));
  tl.fromTo("#a-prow > *", { y: 14, opacity: 0 }, { y: 0, opacity: 1, duration: 0.35, ease: "expo.out", stagger: 0.04 }, T(1.9));
  tl.to("#a-ph", { opacity: 0, duration: 0.08 }, T(2.0));
  K.type(tl, $("#a-t1"), "Build a booking site for my ceramics studio — warm, earthy, ", T(2.0), T(3.55) - T(2.0));
  K.type(tl, $("#a-t2"), "tasteful", T(3.55), T(3.85) - T(3.55));
  // cursor → send
  const aCur = $("#a-cur");
  tl.fromTo(aCur, { opacity: 0 }, { opacity: 1, duration: 0.15 }, T(3.2));
  K.cursorPath(tl, aCur, [[1720, 1010, T(3.2)], [1452, 546, T(4.15)]]);
  K.click(tl, aCur, T(4.25));
  K.press(tl, $("#a-send"), T(4.25), 0.86);
  rip(tl, $("#sa"), 1450, 542, T(4.25), "#FF8FBE", 110);
  tl.to("#a-send", { backgroundColor: "#FF8FBE", duration: 0.12 }, T(4.25));
  tl.to("#a-caret", { opacity: 0, duration: 0.05 }, T(4.25));
  tl.to(aCur, { opacity: 0, x: 1500, y: 640, duration: 0.3, ease: "power2.in" }, T(4.45));
  // beam from the prompt into the horizon
  tl.fromTo("#a-beam", { scaleY: 0, opacity: 1, transformOrigin: "50% 0%" }, { scaleY: 1, duration: 0.32, ease: "expo.out" }, T(4.35));
  tl.to("#a-beam", { y: 180, scaleY: 0.25, opacity: 0, duration: 0.3, ease: "power2.in" }, T(4.35) + 0.36);
  tl.fromTo("#a-flare", { opacity: 0, scale: 0.6 }, { opacity: 1, scale: 1.15, duration: 0.3, ease: "expo.out" }, T(4.35) + 0.28);
  tl.to("#a-flare", { opacity: 0, duration: 0.3, ease: "power2.in" }, T(5.0));
  // FLIP: prompt card shrinks into the chat bubble of the workspace
  tl.to("#a-prow", { opacity: 0, duration: 0.14 }, T(4.8));
  tl.to("#a-prompt", { x: -578, y: -205, scale: 0.382, duration: 0.33, ease: "power3.inOut" }, T(4.8));
  tl.to("#a-lock", { opacity: 0, y: -260, duration: 0.3, ease: "power2.in" }, T(4.7));
  tl.to("#a-hz", { y: 520, duration: 0.42, ease: "power2.in" }, T(4.8));

  /* ================= B · build workspace (b5.5 → b20.5) ================= */
  const sB = T(5.5);
  tl.fromTo("#b-lp", { clipPath: "inset(96px 24px 672px 108px round 20px)" }, { clipPath: "inset(0px 0px 0px 0px round 24px)", duration: 0.55, ease: "expo.out" }, sB);
  tl.fromTo("#b-win", { x: 140, opacity: 0, filter: "blur(14px)" }, { x: 0, opacity: 1, filter: "blur(0px)", duration: 0.5, ease: "expo.out" }, sB + 0.06);
  tl.fromTo("#b-tb", { y: -36, opacity: 0 }, { y: 0, opacity: 1, duration: 0.45, ease: "expo.out" }, sB + 0.1);
  tl.fromTo("#b-glow", { opacity: 0 }, { opacity: 1, duration: 0.8, ease: "power2.out" }, sB);
  // camera
  const cam = "#b-cam";
  tl.fromTo(cam, { x: 0, y: 0, scale: 1 }, { scale: 1.015, duration: T(11.4) - sB, ease: "none" }, sB);
  tl.to(cam, { x: -43, y: 70, scale: 1.08, duration: T(12.2) - T(11.4), ease: "power3.inOut" }, T(11.4));
  tl.to(cam, { x: -46, y: 74, scale: 1.09, duration: T(14.1) - T(12.2), ease: "none" }, T(12.2));
  tl.to(cam, { x: 0, y: 0, scale: 1, duration: T(14.6) - T(14.1), ease: "power3.inOut" }, T(14.1));
  tl.to(cam, { scale: 1.012, duration: T(20.15) - T(14.6), ease: "none" }, T(14.6));
  tl.to(cam, { x: -230, y: 126, scale: 1.12, duration: T(20.5) - T(20.15), ease: "power3.in" }, T(20.15));

  // agent: thinking + steps
  appear("#b-al", sB + 0.25);
  K.shimmer(tl, $("#b-think"), sB, T(11.3) - sB);
  tl.to("#b-think", { opacity: 0, duration: 0.15 }, T(11.3));
  tl.fromTo("#b-aldone", { opacity: 0 }, { opacity: 1, duration: 0.25 }, T(11.35));
  const ST = [[T(5.8), T(6.4)], [T(6.4), T(7.3)], [T(7.3), T(9.5)], [T(9.5), T(10.2)], [T(10.2), T(11.3)]];
  $$("#b-steps .st").forEach((row, i) => {
    const [a, c] = ST[i];
    tl.fromTo(row, { opacity: 0, y: 12, filter: "blur(6px)" }, { opacity: 1, y: 0, filter: "blur(0px)", duration: 0.35, ease: "expo.out" }, a);
    const spin = $(".spin", row), done = $(".done", row), path = $(".done path", row);
    tl.fromTo(spin, { rotation: 0, opacity: 1 }, { rotation: 540 * (c - a), duration: c - a, ease: "none" }, a);
    tl.to(spin, { opacity: 0, duration: 0.08 }, c);
    tl.fromTo(done, { opacity: 0, scale: 0.4 }, { opacity: 1, scale: 1, duration: 0.3, ease: "back.out(2.2)" }, c);
    tl.fromTo(path, { strokeDasharray: 20, strokeDashoffset: 20 }, { strokeDashoffset: 0, duration: 0.2, ease: "power2.out" }, c + 0.05);
  });
  // progress + status
  tl.fromTo("#b-prog", { scaleX: 0 }, { scaleX: 1, duration: T(11.3) - T(5.8), ease: "power1.inOut" }, T(5.8));
  tl.to("#b-prog", { opacity: 0, duration: 0.25 }, T(11.35));
  K.shimmer(tl, $("#b-stb"), T(5.8), T(11.3) - T(5.8));
  tl.to("#b-stb", { opacity: 0, duration: 0.12 }, T(11.3));
  tl.fromTo("#b-sto", { opacity: 0, x: 10 }, { opacity: 1, x: 0, duration: 0.3, ease: "expo.out" }, T(11.32));

  // site build (sand layer)
  const SA = "#b-sand ";
  tl.fromTo(SA + ".sk", { opacity: 0 }, { opacity: 1, duration: 0.3, stagger: 0.02 }, sB + 0.15);
  tl.fromTo(SA + ".sk", { backgroundPosition: "200% 0" }, { backgroundPosition: "-200% 0", duration: 0.9, ease: "none", repeat: 7 }, sB);
  // hero
  tl.to(SA + ".sk-img", { opacity: 0, duration: 0.25 }, T(6.5));
  tl.fromTo(SA + ".s-img", { clipPath: "inset(100% 0% 0% 0% round 20px)" }, { clipPath: "inset(0% 0% 0% 0% round 20px)", duration: 0.6, ease: "expo.out" }, T(6.5));
  tl.fromTo(SA + ".s-img img", { scale: 1.18 }, { scale: 1, duration: 1.2, ease: "expo.out" }, T(6.5));
  appear(SA + ".s-kick", T(6.6), { from: { y: 8 } });
  tl.to(SA + ".sk-h", { opacity: 0, duration: 0.2 }, T(6.7));
  words(tl, $(SA + ".h-old"), T(6.7), 0.05, 18);
  tl.to(SA + ".sk-cta", { opacity: 0, duration: 0.2 }, T(7.0));
  pop(SA + ".s-ctas .s-btn", T(7.0), 0.07);
  // gallery
  tl.to(SA + ".sk-gh", { opacity: 0, duration: 0.2 }, T(7.4));
  appear(SA + ".s-gh", T(7.4));
  tl.to(SA + ".sk-gal", { opacity: 0, duration: 0.25, stagger: 0.07 }, T(7.45));
  tl.fromTo(SA + ".s-tile", { opacity: 0, scale: 0.9, filter: "blur(10px)" }, { opacity: 1, scale: 1, filter: "blur(0px)", duration: 0.45, ease: "expo.out", stagger: 0.07 }, T(7.45));
  // scroll to calendar
  tl.fromTo(SA + ".site", { y: 0 }, { y: -354, duration: 0.6, ease: "power3.inOut" }, T(8.1));
  appear(SA + ".s-ch", T(8.45));
  tl.fromTo(SA + ".s-days span, " + SA + ".s-tm", { opacity: 0, y: 8 }, { opacity: 1, y: 0, duration: 0.3, ease: "expo.out", stagger: 0.02 }, T(8.5));
  const slots = $$(SA + ".s-slot");
  const order = slots.map((s, i) => ({ s, k: (i % 6) * 3 + Math.floor(i / 6) })).sort((a, b) => a.k - b.k).map((o) => o.s);
  tl.fromTo(order, { opacity: 0, scale: 0.75 }, { opacity: 1, scale: 1, duration: 0.32, ease: "back.out(1.8)", stagger: 0.022 }, T(8.6));
  BOOKED.forEach((idx, k) => {
    const bk = $(".bk", slots[idx]);
    tl.fromTo(bk, { opacity: 0, scale: 0.6 }, { opacity: 1, scale: 1, duration: 0.25, ease: "back.out(2)" }, T(9.0) + k * 0.055);
  });
  // payments
  pop(SA + ".s-pay", T(9.75));
  pop(SA + ".s-cbook", T(9.95));
  // copy with taste → scroll back, sub-copy streams
  tl.to(SA + ".site", { y: 0, duration: 0.55, ease: "power3.inOut" }, T(10.3));
  tl.to(SA + ".sk-sub", { opacity: 0, duration: 0.2, stagger: 0.04 }, T(10.75));
  K.stream(tl, $(SA + ".s-sub"), T(10.8), 0.5);
  // ready message
  words(tl, $("#b-ready"), T(11.4), 0.025, 10);

  // ---- headline edit (b11.4 → b14.1)
  const bCur = $("#b-cur");
  tl.fromTo(bCur, { opacity: 0 }, { opacity: 1, duration: 0.15 }, T(11.4));
  K.cursorPath(tl, bCur, [[1520, 1120, T(11.4)], [708, 330, T(12.15)]]);
  K.click(tl, bCur, T(12.2));
  tl.to(bCur, { x: 1238, y: 474, duration: T(12.6) - T(12.25), ease: "power2.inOut" }, T(12.25));
  tl.set("#b-sel", { opacity: 1 }, T(12.25));
  tl.fromTo("#b-sel", { width: 8, height: 8 }, { width: 536, height: 150, duration: T(12.6) - T(12.25), ease: "power2.inOut" }, T(12.25));
  tl.fromTo("#b-sel > i, #b-sel .sel-tag", { opacity: 0, scale: 0.4 }, { opacity: 1, scale: 1, duration: 0.25, ease: "back.out(2)", stagger: 0.02 }, T(12.6));
  tl.fromTo("#b-pop", { opacity: 0, y: 14, scale: 0.96 }, { opacity: 1, y: 0, scale: 1, duration: 0.35, ease: "expo.out" }, T(12.7));
  tl.to("#b-popph", { opacity: 0, duration: 0.06 }, T(12.85));
  K.type(tl, $("#b-popt"), "Make it warmer", T(12.85), T(13.3) - T(12.85));
  tl.to(bCur, { x: 1140, y: 528, duration: T(13.5) - T(12.75), ease: "power3.inOut" }, T(12.75));
  K.click(tl, bCur, T(13.6));
  K.press(tl, $("#b-popsend"), T(13.6), 0.85);
  rip(tl, $("#b-cam"), 1142, 530, T(13.6), "#FF8FBE", 90);
  tl.to("#b-pop", { opacity: 0, y: -8, duration: 0.25, ease: "power2.in" }, T(13.75));
  tl.to("#b-sel", { opacity: 0, duration: 0.25 }, T(13.95));
  const oldW = $$(SA + ".h-old span");
  tl.to(oldW, { opacity: 0, y: -14, filter: "blur(10px)", duration: 0.25, ease: "power2.in", stagger: 0.025 }, T(13.7));
  K.blurReveal(tl, $(SA + ".h-new"), T(13.9), 0.5, { y: 18 });
  // chat log
  tl.fromTo("#b-chat", { y: 0 }, { y: -90, duration: 0.4, ease: "power3.inOut" }, T(13.6));
  appear("#b-ub2", T(13.65), { from: { y: 20 } });
  appear("#b-x1", T(14.05));

  // ---- theme swatch (b14.6 → b16.1)
  K.cursorPath(tl, bCur, [[1140, 528, T(13.75)], [1364, 62, T(14.55)]]);
  K.click(tl, bCur, T(14.6));
  K.press(tl, $("#b-themebtn"), T(14.6), 0.92);
  rip(tl, $("#b-cam"), 1366, 60, T(14.6), "#FFFFFF", 80);
  tl.fromTo("#b-thp", { opacity: 0, y: -12, scale: 0.97 }, { opacity: 1, y: 0, scale: 1, duration: 0.35, ease: "expo.out" }, T(14.7));
  tl.fromTo("#b-thp .sw", { opacity: 0, y: 10 }, { opacity: 1, y: 0, duration: 0.3, ease: "expo.out", stagger: 0.04 }, T(14.75));
  tl.to(bCur, { x: 1344, y: 188, duration: T(15.15) - T(14.75), ease: "power3.inOut" }, T(14.75));
  K.click(tl, bCur, T(15.2));
  rip(tl, $("#b-cam"), 1346, 190, T(15.2), "#E58C5A", 90);
  tl.fromTo("#b-ring", { x: 0 }, { x: 84, duration: 0.32, ease: "back.out(1.6)" }, T(15.22));
  const W = { x: -10 }, kiln = $("#b-kiln"), edge = $("#b-edge");
  tl.fromTo(W, { x: -10 }, { x: 150, duration: T(15.95) - T(15.3), ease: "power2.inOut", onUpdate() {
    const x = W.x;
    kiln.style.clipPath = `polygon(-50% 0%, ${x}% 0%, ${x - 40}% 100%, -50% 100%)`;
    edge.style.clipPath = `polygon(${x - 1.6}% 0%, ${x + 0.4}% 0%, ${x - 39.6}% 100%, ${x - 41.6}% 100%)`;
  } }, T(15.3));
  tl.to("#b-thp", { opacity: 0, y: -10, duration: 0.25, ease: "power2.in" }, T(16.05));
  tl.to("#b-chat", { y: -150, duration: 0.4, ease: "power3.inOut" }, T(15.9));
  appear("#b-x2", T(15.95));
  tl.to("#b-tb .tb-proj i", { backgroundColor: "#E58C5A", duration: 0.2 }, T(15.6));

  // ---- device toggle → phone morph + scroll (b16.5 → b18.5)
  tl.to(bCur, { x: 1242, y: 58, duration: T(16.45) - T(15.35), ease: "power3.inOut" }, T(15.35));
  K.click(tl, bCur, T(16.5));
  rip(tl, $("#b-cam"), 1244, 60, T(16.5), "#FFFFFF", 70);
  tl.fromTo("#b-ind", { x: 0 }, { x: 60, duration: 0.3, ease: "back.out(1.5)" }, T(16.52));
  tl.fromTo("#b-win", { clipPath: "inset(0px 0px 0px 0px round 22px)" }, { clipPath: "inset(30px 396px 30px 396px round 64px)", duration: 0.5, ease: "power3.inOut" }, T(16.6));
  tl.to("#b-win .pv-vp", { scale: 0.92, duration: 0.5, ease: "power3.inOut" }, T(16.6));
  tl.fromTo("#b-phone", { opacity: 0, scale: 1.05 }, { opacity: 1, scale: 1, duration: 0.35, ease: "expo.out" }, T(16.95));
  tl.to("#b-win", { opacity: 0, duration: 0.15 }, T(17.15));
  tl.to(bCur, { x: 1262, y: 820, duration: T(17.45) - T(16.6), ease: "power3.inOut" }, T(16.6));
  const touch = $("#b-touch");
  tl.fromTo(touch, { opacity: 0, x: 1262, y: 820, scale: 0.6 }, { opacity: 1, scale: 1, duration: 0.15 }, T(17.45));
  tl.to([bCur, touch], { y: 380, duration: T(18.4) - T(17.55), ease: "power2.inOut" }, T(17.55));
  tl.fromTo("#b-msite", { y: 0 }, { y: -668, duration: T(18.4) - T(17.55), ease: "power2.inOut" }, T(17.55));
  tl.to(touch, { opacity: 0, scale: 1.4, duration: 0.2 }, T(18.4));

  // ---- cloud database (b18.5 → b20)
  tl.to(bCur, { x: 251, y: 158, duration: T(18.7) - T(18.42), ease: "power3.inOut" }, T(18.42));
  K.click(tl, bCur, T(18.75));
  rip(tl, $("#b-cam"), 253, 160, T(18.75), "#FFFFFF", 70);
  tl.fromTo("#b-lpind", { x: 0 }, { x: 110, duration: 0.3, ease: "back.out(1.5)" }, T(18.77));
  tl.to("#b-tabchat", { color: "#9A9AA3", duration: 0.2 }, T(18.77));
  tl.fromTo("#b-tabcloud", { color: "#9A9AA3" }, { color: "#F2F2F4", duration: 0.2 }, T(18.77));
  tl.to("#b-chatvp, #b-lp .lp-in", { opacity: 0, duration: 0.2 }, T(18.8));
  tl.fromTo("#b-lp", { width: 552 }, { width: 936, duration: 0.5, ease: "power3.inOut" }, T(18.85));
  tl.fromTo("#b-phone", { x: 0 }, { x: 190, duration: 0.5, ease: "power3.inOut" }, T(18.85));
  tl.fromTo("#b-cloud", { opacity: 0, y: 12 }, { opacity: 1, y: 0, duration: 0.35, ease: "expo.out" }, T(19.0));
  const trs = $$("#b-tbody .tr");
  tl.fromTo(trs, { opacity: 0, y: -14 }, { opacity: 1, y: 0, duration: 0.3, ease: "expo.out", stagger: 0.085 }, T(19.1));
  tl.fromTo($$("#b-tbody .hl"), { opacity: 0.9 }, { opacity: 0, duration: 0.5, ease: "power2.out", stagger: 0.085 }, T(19.15));
  K.count(tl, $("#b-rows"), 0, 126, T(19.1), 0.8, null, "power2.out");
  tl.fromTo("#b-livedot", { scale: 1 }, { scale: 1.5, duration: 0.22, ease: "sine.inOut", yoyo: true, repeat: 5 }, T(19.0));

  // ---- publish (b20 → b20.5)
  tl.to(bCur, { x: 1784, y: 58, duration: T(20.15) - T(18.95), ease: "power3.inOut" }, T(18.95));
  K.click(tl, bCur, T(20.2));
  K.press(tl, $("#b-pub"), T(20.2), 0.9);
  rip(tl, $("#b-cam"), 1786, 60, T(20.2), "#FF8FBE", 110);
  tl.to("#b-pubtxt", { opacity: 0, duration: 0.1 }, T(20.25));
  tl.fromTo("#b-pubbusy", { opacity: 0 }, { opacity: 1, duration: 0.12 }, T(20.27));
  tl.fromTo("#b-pubbusy svg", { rotation: 0 }, { rotation: 300, duration: T(20.5) - T(20.27), ease: "none" }, T(20.27));

  /* ================= D · live (b20.5 → b25) ================= */
  const sD = T(20.5);
  tl.fromTo("#d-hz", { y: 320, opacity: 0 }, { y: 0, opacity: 0.95, duration: 0.9, ease: "expo.out" }, sD);
  tl.fromTo("#d-cam", { scale: 1.22, opacity: 0, filter: "blur(18px)" }, { scale: 0.86, opacity: 1, filter: "blur(0px)", duration: 0.55, ease: "expo.out" }, sD);
  tl.to("#d-cam", { scale: 0.89, duration: T(24.55) - sD - 0.55, ease: "none" }, sD + 0.55);
  tl.fromTo("#d-prog", { scaleX: 0 }, { scaleX: 1, duration: T(21.1) - sD, ease: "power2.inOut" }, sD);
  tl.to("#d-prog", { opacity: 0, duration: 0.2 }, T(21.2));
  K.shimmer(tl, $("#d-pubing"), sD, T(21.1) - sD, 1);
  tl.to("#d-pubing", { opacity: 0, duration: 0.08 }, T(21.1));
  K.type(tl, $("#d-url"), "clayandkiln.tastecraft.app", T(21.15), T(21.95) - T(21.15));
  tl.fromTo("#d-live", { opacity: 0, scale: 0.6 }, { opacity: 1, scale: 1, duration: 0.35, ease: "back.out(2.2)" }, T(22.0));
  tl.fromTo("#d-shine", { x: 0 }, { x: 1700, duration: 0.7, ease: "power2.inOut" }, T(22.0));
  K.toast(tl, $("#d-toast"), T(22.3));
  const dCur = $("#d-cur");
  tl.fromTo(dCur, { opacity: 0 }, { opacity: 1, duration: 0.15 }, T(22.5));
  K.cursorPath(tl, dCur, [[1560, 1110, T(22.5)], [1258, 966, T(23.15)]]);
  K.click(tl, dCur, T(23.2));
  K.press(tl, $("#d-copy"), T(23.2), 0.9);
  rip(tl, $("#sd"), 1259, 968, T(23.2), "#FFFFFF", 90);
  tl.to("#d-copy1", { opacity: 0, y: -10, duration: 0.15 }, T(23.25));
  tl.fromTo("#d-copy2", { opacity: 0, y: 10 }, { opacity: 1, y: 0, duration: 0.25, ease: "expo.out" }, T(23.3));
  ["#d-v1", "#d-v2", "#d-v3"].forEach((v, i) => tl.fromTo(v, { opacity: 0, scale: 0.6, y: 14 }, { opacity: 1, scale: 1, y: 0, duration: 0.4, ease: "back.out(2)" }, T(23.4) + i * 0.24));
  // whip out
  tl.to("#d-cam", { x: -520, filter: "blur(16px)", opacity: 0, duration: T(25) - T(24.55), ease: "power3.in" }, T(24.55));
  tl.to("#d-toast, #d-cur", { opacity: 0, x: -300, duration: T(25) - T(24.55), ease: "power3.in" }, T(24.55));
  tl.to("#d-hz", { opacity: 0, duration: 0.3 }, T(24.6));

  /* ================= E · analytics (b25 → b30) ================= */
  const sE = T(25);
  tl.fromTo("#e-cam", { x: 460, opacity: 0, filter: "blur(16px)" }, { x: 0, opacity: 1, filter: "blur(0px)", duration: 0.45, ease: "expo.out" }, sE);
  tl.fromTo("#e-cam", { scale: 1 }, { scale: 1.03, duration: T(29.55) - sE, ease: "none" }, sE);
  tl.fromTo("#se .bx", { y: 50, opacity: 0 }, { y: 0, opacity: 1, duration: 0.5, ease: "expo.out", stagger: 0.05 }, sE + 0.08);
  const eCur = $("#e-cur");
  tl.fromTo(eCur, { opacity: 0 }, { opacity: 1, duration: 0.15 }, sE + 0.2);
  K.cursorPath(tl, eCur, [[1760, 1100, sE + 0.2], [1671, 120, T(25.75)]]);
  K.click(tl, eCur, T(25.8));
  rip(tl, $("#e-cam"), 1673, 122, T(25.8), "#FFFFFF", 70);
  tl.fromTo("#e-ind", { x: 0 }, { x: 81, duration: 0.3, ease: "back.out(1.5)" }, T(25.82));
  const fmt = (v) => Math.round(v).toLocaleString("en-US");
  K.count(tl, $("#e-vis"), 0, 2481, T(25.9), 1.3, fmt);
  K.count(tl, $("#e-book"), 0, 126, T(26.0), 1.2, fmt);
  K.count(tl, $("#e-rev"), 0, 6240, T(26.1), 1.25, (v) => "€" + fmt(v));
  // visitors area chart
  const VV = [0.1, 0.16, 0.13, 0.24, 0.3, 0.26, 0.38, 0.45, 0.41, 0.55, 0.63, 0.86, 0.72, 0.9];
  const AW = 720, AH = 200;
  const PP = VV.map((v, i) => [(i / (VV.length - 1)) * AW, AH - (14 + v * 170)]);
  let dPath = `M${PP[0][0]} ${PP[0][1]}`;
  for (let i = 1; i < PP.length; i++) { const [x0, y0] = PP[i - 1], [x1, y1] = PP[i], mx = (x0 + x1) / 2; dPath += ` C${mx} ${y0} ${mx} ${y1} ${x1} ${y1}`; }
  $("#e-line").setAttribute("d", dPath);
  $("#e-areap").setAttribute("d", dPath + ` L${AW} ${AH} L0 ${AH} Z`);
  const yAt = (x) => { const f = (x / AW) * (VV.length - 1), i = Math.min(VV.length - 2, Math.floor(f)), k = f - i, s = k * k * (3 - 2 * k); return PP[i][1] + (PP[i + 1][1] - PP[i][1]) * s; };
  const AC = { w: 0 }, clipR = $("#e-cliprect"), eDot = $("#e-dot");
  tl.fromTo(eDot, { opacity: 0 }, { opacity: 1, duration: 0.15 }, T(25.9));
  tl.fromTo(AC, { w: 0 }, { w: AW, duration: 1.4, ease: "power2.inOut", onUpdate() {
    clipR.setAttribute("width", AC.w);
    eDot.style.left = `${30 + AC.w}px`; eDot.style.top = `${172 + yAt(AC.w)}px`;
  } }, T(25.9));
  const SATX = 600, satY = 172 + yAt(SATX);
  tl.to(eDot, { left: 30 + SATX, top: satY, duration: 0.4, ease: "power3.inOut" }, T(28.2));
  Object.assign($("#e-tip").style, { left: `${30 + SATX - 92}px`, top: `${satY - 68}px` });
  tl.fromTo("#e-tip", { opacity: 0, y: 10, scale: 0.9 }, { opacity: 1, y: 0, scale: 1, duration: 0.3, ease: "back.out(2)" }, T(28.45));
  K.cursorPath(tl, eCur, [[1671, 120, T(27.2)], [120 + 30 + SATX + 6, 200 + satY + 8, T(28.35)]]);
  // bookings bars
  const BV = [0.3, 0.42, 0.36, 0.5, 0.46, 0.62, 0.55, 0.7, 0.66, 0.82, 0.76, 1];
  const bars = $("#e-bars");
  BV.forEach((v, i) => { const b = document.createElement("i"); b.style.left = `${i * 30.7}px`; b.style.height = `${v * 190}px`; b.style.opacity = (0.45 + 0.55 * (i / 11)).toFixed(2); bars.appendChild(b); });
  tl.fromTo($$("#e-bars i"), { scaleY: 0 }, { scaleY: 1, duration: 0.5, ease: "expo.out", stagger: 0.045 }, T(26.0));
  // revenue rows, popular classes, score ring
  tl.fromTo("#e-c3 .e-rl", { opacity: 0, x: 16 }, { opacity: 1, x: 0, duration: 0.35, ease: "expo.out", stagger: 0.07 }, T(26.4));
  $$("#e-c3 .e-rl").forEach((r, i) => (r.style.top = `${200 + i * 62}px`));
  [["#e-p1", 0.92], ["#e-p2", 0.78], ["#e-p3", 0.64]].forEach(([id, v], i) => tl.fromTo(id, { scaleX: 0 }, { scaleX: v, duration: 0.8, ease: "power3.out" }, T(26.4) + i * 0.1));
  tl.fromTo("#e-ring", { attr: { "stroke-dashoffset": 314.16 } }, { attr: { "stroke-dashoffset": 314.16 * 0.06 }, duration: 1.2, ease: "power2.out" }, T(26.8));
  K.count(tl, $("#e-score"), 0, 94, T(26.8), 1.2, null, "power2.out");
  tl.fromTo("#e-livedot", { scale: 1 }, { scale: 1.5, duration: 0.24, ease: "sine.inOut", yoyo: true, repeat: 7 }, sE + 0.3);
  // live feed
  const FEED = [["IA", "#FF8FBE", "Ines A. booked <em>Wheel basics</em>", "now"], ["TK", "#9DB0FF", "Theo K. booked <em>Glaze night</em>", "now"],
    ["★", "#FFD27A", "New review: <em>“calm, warm, real taste”</em>", "now"], ["MR", "#FFB27A", "Mara R. booked <em>Raku weekend</em>", "now"]];
  const feed = $("#e-feed");
  const FT = [T(26.5), T(27.3), T(28.1), T(28.9)];
  const fis = FEED.map(([a, c, txt, s]) => { const d = document.createElement("div"); d.className = "fi"; d.innerHTML = `<i style="background:${c}">${a}</i><span>${txt}</span><small>${s}</small>`; feed.appendChild(d); return d; });
  fis.forEach((d, k) => {
    tl.fromTo(d, { opacity: 0, y: -24, scale: 0.96 }, { opacity: 1, y: 0, scale: 1, duration: 0.4, ease: "expo.out" }, FT[k]);
    for (let j = k + 1; j < FT.length; j++) tl.to(d, { y: (j - k) * 76, duration: 0.4, ease: "expo.out" }, FT[j]);
  });
  // exit: blur-zoom push
  tl.to("#e-cam", { scale: 1.14, opacity: 0, filter: "blur(16px)", duration: T(30) - T(29.55), ease: "power2.in" }, T(29.55));

  /* ================= F · built with taste (b30 → b36) ================= */
  const sF = T(30);
  tl.fromTo("#f-hz", { y: 300, opacity: 0 }, { y: 0, opacity: 0.7, duration: 1.0, ease: "expo.out" }, sF);
  words(tl, $("#f-head"), sF + 0.05, 0.06, 20);
  appear("#f-sub", sF + 0.3);
  const SITES = [
    ["nami-tea.tastecraft.app", "pd_hamonshu__19", "75% 55%", "Nami Tea House", "Tea flights · Kyoto", "Reserve", "#C9D6DF", "#16222B"],
    ["ori-textiles.tastecraft.app", "pd_shin-bijutsukai__03", "50% 40%", "Ori Textiles", "Hand-dyed, small runs", "Shop", "#FF9466", "#2A1710"],
    ["hana-stem.tastecraft.app", "pd_unkindo-kimono__11", "50% 28%", "Hana & Stem", "Seasonal stems · Osaka", "Order", "#F6BFCB", "#2B1820"],
    ["kumo-bindery.tastecraft.app", "pd_shin-bijutsukai__23", "50% 62%", "Kumo Bindery", "Books, bound by hand", "Visit", "#BFD9CD", "#14211C"],
  ];
  const FAN = [[-678, 40, -6], [-226, -4, -2], [226, -4, 2], [678, 40, 6]];
  const Z = [1, 3, 2, 0];
  const deck = $("#f-deck");
  const fcs = SITES.map(([url, img, pos, name, desc, btn, bc, bt], i) => {
    const c = document.createElement("div");
    c.className = "fc"; c.style.zIndex = Z[i]; c.setAttribute("data-layout-allow-overlap", "");
    c.innerHTML = `<div class="fbar"><i></i><i></i><i></i><span>${url}</span></div><div class="fart"><img src="${IMG}${img}.jpg" alt="" style="object-position:${pos}" /></div><div class="fname">${name}</div><div class="fdesc">${desc}</div><div class="fbtn" style="background:${bc};color:${bt}">${btn}</div>`;
    deck.appendChild(c);
    return c;
  });
  fcs.forEach((c, i) => {
    const [dx, dy, r] = FAN[i];
    tl.fromTo(c, { x: 0, y: 300, scale: 0.72, rotation: 0, opacity: 0 }, { x: 0, y: 30, scale: 0.86, opacity: 1, duration: 0.4, ease: "expo.out" }, sF + 0.1 + i * 0.04);
    tl.to(c, { x: dx, y: dy, rotation: r, scale: 1, duration: 0.6, ease: "expo.inOut" }, sF + 0.5 + i * 0.03);
    tl.fromTo($(".fart img", c), { scale: 1.2 }, { scale: 1, duration: 2.4, ease: "power2.out" }, sF + 0.1);
  });
  const fCur = $("#f-cur");
  const HOV = [T(31.6), T(32.4), T(33.2), T(34.0)];
  tl.fromTo(fCur, { opacity: 0 }, { opacity: 1, duration: 0.15 }, T(31.0));
  const cpts = [[200, 1100, T(31.0)]];
  HOV.forEach((t, i) => cpts.push([960 + FAN[i][0] + 70, 570 + FAN[i][1] + 40, t - 0.04]));
  K.cursorPath(tl, fCur, cpts);
  HOV.forEach((t, i) => {
    const c = fcs[i], [dx, dy, r] = FAN[i];
    tl.set(c, { zIndex: 10 }, t);
    tl.to(c, { y: dy - 36, scale: 1.06, rotation: r * 0.35, duration: 0.35, ease: "power3.out" }, t);
    tl.to($(".fbtn", c), { scale: 1.08, duration: 0.2, ease: "back.out(2)" }, t + 0.05);
    if (i < 3) {
      tl.set(c, { zIndex: Z[i] }, HOV[i + 1]);
      tl.to(c, { y: dy, scale: 1, rotation: r, duration: 0.35, ease: "power3.out" }, HOV[i + 1]);
      tl.to($(".fbtn", c), { scale: 1, duration: 0.2 }, HOV[i + 1]);
    }
  });
  tl.to(fCur, { opacity: 0, duration: 0.2 }, T(34.7));
  // collapse to the mark
  tl.to("#f-head, #f-sub", { opacity: 0, y: -30, filter: "blur(8px)", duration: 0.3, ease: "power2.in" }, T(35.0));
  fcs.forEach((c, i) => tl.to(c, { x: 0, y: -30, scale: 0.06, rotation: 0, opacity: 0, duration: 0.42, ease: "power3.in" }, T(35.05) + i * 0.025));
  tl.fromTo("#f-dot", { opacity: 0, scale: 0 }, { opacity: 1, scale: 1, duration: 0.3, ease: "back.out(2.4)" }, T(35.5));
  tl.to("#f-hz", { opacity: 0, duration: 0.3 }, T(35.4));

  /* ================= G · lockup (b36 → b42) ================= */
  const sG = T(36);
  tl.fromTo("#g-hz", { y: 420, opacity: 0 }, { y: 0, opacity: 0.95, duration: 1.6, ease: "expo.out" }, sG);
  tl.fromTo("#g-hz", { scaleX: 1 }, { scaleX: 1.05, duration: 20 - sG, ease: "none" }, sG);
  tl.fromTo("#g-mk", { scale: 0.5 }, { scale: 1, duration: 0.55, ease: "back.out(1.7)" }, sG);
  tl.fromTo("#g-mka", { x: 9, y: 9 }, { x: 0, y: 0, duration: 0.55, ease: "expo.out" }, sG + 0.06);
  tl.fromTo("#g-mkb", { x: -9, y: -9 }, { x: 0, y: 0, duration: 0.55, ease: "expo.out" }, sG + 0.06);
  tl.fromTo("#g-word", { maxWidth: 0 }, { maxWidth: 820, duration: 0.65, ease: "expo.inOut" }, sG + 0.1);
  tl.fromTo("#g-word", { y: 40 }, { y: 0, duration: 0.5, ease: "expo.out" }, sG + 0.16);
  words(tl, $("#g-line"), T(37.2), 0.07, 18);
  tl.fromTo("#g-url", { opacity: 0, y: 10 }, { opacity: 1, y: 0, duration: 0.4, ease: "expo.out" }, T(38.4));
  tl.fromTo("#g-lock", { scale: 1 }, { scale: 1.045, duration: 20 - T(36.6), ease: "none" }, T(36.6));

  K.grain(tl, $("#grain"), 20, 7);
  return tl;
};
