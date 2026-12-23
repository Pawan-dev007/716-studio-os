import { $, $$, gsap, live } from './env';

/* BLOCK: visit. The photos open up from a small rounded window, like the menu cards, and settle as they do. */
export function initVisit(root: HTMLElement) {
  if (!live) return;
  $$('.visit-photo', root).forEach((f) => {
    const st = { trigger: f, start: 'top 98%', end: 'top 50%', scrub: true };
    gsap.fromTo(f, { clipPath: 'inset(18% 16% 18% 16% round 16px)' }, { clipPath: 'inset(0% 0% 0% 0% round 16px)', ease: 'power1.out', scrollTrigger: st });
    gsap.fromTo($('img', f), { scale: 1.18 }, { scale: 1, ease: 'none', scrollTrigger: st });
  });
}
