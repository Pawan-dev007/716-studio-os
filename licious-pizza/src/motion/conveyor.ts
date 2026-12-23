import { $, $$, gsap, live } from './env';

/* TRANSITION: conveyor. The track slides from the right to the left while it crosses the screen; the pizzas turn. */
export function initConveyor(el: HTMLElement) {
  if (!live) { el.style.overflowX = 'auto'; return; }
  const track = $('.conv-track', el);
  gsap.fromTo(track, { x: () => innerWidth * 0.12 }, { x: () => -(track.scrollWidth - innerWidth * 0.88), ease: 'none', scrollTrigger: { trigger: el, start: 'top bottom', end: 'bottom top', scrub: 0.6, invalidateOnRefresh: true } });
  $$('.conv-tile img', el).forEach((img, i) => { if (!img.closest('.conv-tile--art')) gsap.fromTo(img, { rotation: -30 }, { rotation: 30 * (i % 2 ? -1 : 1) + 20, ease: 'none', scrollTrigger: { trigger: el, start: 'top bottom', end: 'bottom top', scrub: 0.6 } }); });
}
