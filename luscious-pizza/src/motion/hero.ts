import { $, $$, gsap, live, mqHover } from './env';

/* BLOCK: hero. Entrance, scroll drift, and the pointer play on desktop. */
export function initHero(root: HTMLElement) {
  if (!live) return;
  const pills = $$('.hero-pill', root), loops = $$('.hero-pour', root);
  /* entrance: the headline leads; pills land on it; the pizza rises with the courier already riding */
  gsap.from($$('.hero-line', root), { yPercent: 22, opacity: 0, duration: 0.9, ease: 'expo.out', stagger: 0.08 });
  gsap.from($('.hero-globe', root), { yPercent: 16, duration: 1.2, ease: 'expo.out', delay: 0.1 });
  [0.45, 0.56, 0.7].forEach((delay, i) => pills[i] && gsap.from(pills[i].firstElementChild, { scale: 0.5, opacity: 0, rotation: '-=14', duration: 0.5, ease: 'back.out(2)', delay }));
  gsap.fromTo(loops, { strokeDasharray: 1, strokeDashoffset: 1 }, { strokeDashoffset: 0, duration: 1.5, ease: 'power2.inOut', delay: 0.2, stagger: 0.15 });
  gsap.from($$('.hero-loop circle', root), { scale: 0, transformOrigin: '50% 50%', duration: 0.45, ease: 'back.out(2.4)', delay: (i: number) => 1.6 + i * 0.09 });
  gsap.to($('.hero-loop--l', root), { yPercent: -8, rotation: -8, ease: 'none', scrollTrigger: { trigger: root, start: 'top top', end: 'bottom top', scrub: true } });
  gsap.to($('.hero-loop--r', root), { yPercent: -16, ease: 'none', scrollTrigger: { trigger: root, start: 'top top', end: 'bottom top', scrub: true } });
  /* scrolling turns the planet faster and lets the headline drift */
  gsap.to($('.hero-spin', root), { rotation: -50, ease: 'none', scrollTrigger: { trigger: root, start: 'top top', end: 'bottom top', scrub: true } });
  gsap.to($('.hero-title', root), { yPercent: -18, ease: 'none', scrollTrigger: { trigger: root, start: 'top top', end: 'bottom top', scrub: true } });

  /* interaction: pills lean away from the cursor, the loose toppings drift with it */
  if (!mqHover.matches) return;
  const quick = (el: Element, prop: string, duration: number) => gsap.quickTo(el, prop, { duration, ease: 'power3' });
  const movers = pills.map((el) => ({ el, x: quick(el, 'x', 0.6), y: quick(el, 'y', 0.6), r: quick(el, 'rotation', 0.6) }));
  const bits = $$('.hero-bit', root).map((el, i) => ({ k: 10 + (i % 3) * 9, x: quick(el, 'x', 1), y: quick(el, 'y', 1) }));
  let raf = 0, px = 0, py = 0;
  const run = () => {
    raf = 0;
    movers.forEach((m) => {
      const b = m.el.getBoundingClientRect();
      const cx = b.left + b.width / 2 - +gsap.getProperty(m.el, 'x'), cy = b.top + b.height / 2 - +gsap.getProperty(m.el, 'y');
      const dx = cx - px, dy = cy - py, dist = Math.hypot(dx, dy) || 1, f = Math.max(0, 1 - dist / 260);
      m.x(dx / dist * f * 30); m.y(dy / dist * f * 30); m.r(dx / dist * f * 10);
    });
    const nx = px / innerWidth - 0.5, ny = py / innerHeight - 0.5;
    bits.forEach((b) => { b.x(-nx * b.k * 2); b.y(-ny * b.k * 2); });
  };
  root.addEventListener('pointermove', (e) => { px = e.clientX; py = e.clientY; if (!raf) raf = requestAnimationFrame(run); });
  root.addEventListener('pointerleave', () => { movers.forEach((m) => { m.x(0); m.y(0); m.r(0); }); bits.forEach((b) => { b.x(0); b.y(0); }); });
}
