import { DATA } from '../content';
import { $, $$, gsap, layoutChanged, live, ScrollTrigger } from './env';

/* BLOCK: menu. Cards open up from a small rounded window as they arrive; the filter rebuilds the grid (FLIP) and the
   survivors slide to their new seats. */
export function initMenu(root: HTMLElement) {
  const items = DATA.menu.items;
  const cards = $$('.menu-card', root), filters = $$('.menu-filters .chip', root);
  if (live) cards.forEach((c, i) => gsap.fromTo($('.menu-tile', c), { clipPath: 'inset(26% 24% 26% 24% round 16px)', rotation: i % 2 ? 3 : -3 }, { clipPath: 'inset(0% 0% 0% 0% round 16px)', rotation: 0, ease: 'power1.out', scrollTrigger: { trigger: c, start: 'top 98%', end: 'top 58%', scrub: true } }));
  if (live) {
    const tags = $$('.menu-end .tag', root);
    ScrollTrigger.create({ trigger: $('.menu-end', root), start: 'top 78%', once: true, onEnter: () => { gsap.from(tags, { scale: 0.4, opacity: 0, rotation: '-=18', duration: 0.5, ease: 'back.out(2)', stagger: 0.12 }); } });
  }

  const applyFilter = (tag: string) => {
    const before = live ? cards.map((c) => (c.hidden ? null : c.getBoundingClientRect())) : [];
    cards.forEach((c) => { c.hidden = !(tag === 'All' || items[+c.dataset.i!].tags.includes(tag)); });
    layoutChanged();
    if (!live) return;
    cards.forEach((c, i) => {
      if (c.hidden) return;
      gsap.killTweensOf(c);
      const now = c.getBoundingClientRect(), was = before[i];
      if (was) gsap.fromTo(c, { x: was.left - now.left, y: was.top - now.top }, { x: 0, y: 0, duration: 0.6, ease: 'power3.out', clearProps: 'transform' });
      else gsap.fromTo(c, { opacity: 0, scale: 0.94 }, { opacity: 1, scale: 1, duration: 0.35, ease: 'power3.out', clearProps: 'transform,opacity' });
    });
  };
  filters.forEach((b) => b.addEventListener('click', () => {
    if (b.getAttribute('aria-pressed') === 'true') return;
    filters.forEach((o) => o.setAttribute('aria-pressed', String(o === b)));
    applyFilter(b.dataset.filter!);
  }));
}
