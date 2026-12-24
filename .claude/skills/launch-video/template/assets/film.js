/* Build the whole film on one paused GSAP timeline. Times come from the beat grid: KIT.T(n) = beat n.
   Deterministic only: KIT.rng(seed), no Math.random / Date / network. */
window.buildMain = function () {
  const tl = gsap.timeline({ paused: true });
  const $ = (id) => document.getElementById(id);
  const T = KIT.T;
  window.__timelines = window.__timelines || {};
  KIT.blurReveal(tl, $("s1-word"), T(1), 0.6);
  KIT.grain(tl, $("grain"), __DUR__, 7);
  return tl;
};
