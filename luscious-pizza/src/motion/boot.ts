import Lenis from 'lenis';
import { $, $$, docTop, gsap, live, mqHover, mqMobile, reduced, ScrollTrigger } from './env';
import { initHeader, initMagnets } from './header';
import { initHero } from './hero';
import { initAbout } from './about';
import { initMenu } from './menu';
import { initDelivery } from './delivery';
import { initReviews } from './reviews';
import { initVisit } from './visit';
import { initOrder } from './order';
import { initRibbon } from './ribbon';
import { initConveyor } from './conveyor';
import { initFooter } from './footer';

/* Attaches the motion to the rendered page, once, in the original order (blocks top to bottom, then the two
   transitions and the footer): the order the ScrollTriggers are created in is the order they refresh in. */
const BLOCKS: Record<string, (root: HTMLElement) => void> = { hero: initHero, about: initAbout, menu: initMenu, delivery: initDelivery, reviews: initReviews, visit: initVisit, order: initOrder };

export function boot() {
  initHeader($('.hd'));
  $$('.page [data-block]').forEach((el) => BLOCKS[el.dataset.block!]?.(el));
  initRibbon($('[data-transition="ribbon"]'));
  initConveyor($('[data-transition="conveyor"]'));
  initFooter($('.foot'));
  initMagnets();

  /* smooth scroll on desktop only; phones keep native scrolling */
  let lenis: Lenis | null = null;
  if (live && mqHover.matches && !mqMobile.matches) {
    lenis = new Lenis({ lerp: 0.1 });
    lenis.on('scroll', ScrollTrigger.update);
    gsap.ticker.add((t) => lenis!.raf(t * 1000));
    gsap.ticker.lagSmoothing(0);
  }
  /* in-page links glide to their block */
  document.addEventListener('click', (e) => {
    const a = (e.target as Element).closest('a[href^="#"]'); if (!a) return;
    const href = a.getAttribute('href')!; if (href.length < 2) return;
    let target = $(href); if (!target) return;
    if (!target.offsetParent) target = $('.board'); // that part of the menu is filtered out
    e.preventDefault();
    const top = docTop(target) - (parseFloat(getComputedStyle(target).scrollMarginTop) || 0);
    if (lenis) lenis.scrollTo(top); else scrollTo({ top, behavior: reduced() ? 'auto' : 'smooth' });
  });

  /* anything that changes page height: re-measure the triggers and the delivery line */
  let relayoutT = 0;
  const relayout = () => { clearTimeout(relayoutT); relayoutT = window.setTimeout(() => { ScrollTrigger.refresh(); dispatchEvent(new Event('route:measure')); }, 180); };
  addEventListener('layout:change', relayout);
  addEventListener('resize', relayout);
  addEventListener('load', relayout);
  if (document.readyState === 'complete') relayout();
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(relayout);
  if (window.ResizeObserver) { let seenH = 0; new ResizeObserver(() => { const h = $('.page').offsetHeight; if (h !== seenH) { seenH = h; relayout(); } }).observe($('.page')); }
}
