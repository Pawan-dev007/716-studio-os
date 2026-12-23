import { $, $$, gsap, live } from './env';

/* TRANSITION: conveyor. The track slides from the right to the left while it crosses the screen; the plates turn and the
   photos drift inside their tiles. */
export function initConveyor(el: HTMLElement) {
  if (!live) { el.style.overflowX = 'auto'; return; }
  const track = $('.conv-track', el);
  gsap.fromTo(track, { x: () => innerWidth * 0.12 }, { x: () => -(track.scrollWidth - innerWidth * 0.88), ease: 'none', scrollTrigger: { trigger: el, start: 'top bottom', end: 'bottom top', scrub: 0.6, invalidateOnRefresh: true } });
  $$('.conv-tile img', el).forEach((img, i) => {
    const st = { trigger: el, start: 'top bottom', end: 'bottom top', scrub: 0.6 };
    if (img.closest('.conv-tile--photo')) gsap.fromTo(img, { xPercent: -6 }, { xPercent: 6, ease: 'none', scrollTrigger: st });
    else gsap.fromTo(img, { rotation: -30 }, { rotation: 30 * (i % 2 ? -1 : 1) + 20, ease: 'none', scrollTrigger: st });
  });
}
