import { RIBBON_WORDS } from '../util';
import { $, gsap, lerp, live } from './env';

/* TRANSITION: ribbon. The slogans run along the band at 70 px/s, faster while the page scrolls. */
export function initRibbon(el: HTMLElement) {
  if (!live) return;
  const text = $<SVGTextElement>('text', el), tp = $<SVGTextPathElement>('textPath', el);
  let seg = 0, off = 0, last = performance.now(), boost = 0, on = true, lastY = scrollY;
  const measure = () => { seg = text.getSubStringLength(0, RIBBON_WORDS.length); };
  measure(); if (document.fonts && document.fonts.ready) document.fonts.ready.then(measure);
  document.fonts?.addEventListener('loadingdone', measure);
  new IntersectionObserver((es) => { on = es[0].isIntersecting; }).observe(el);
  gsap.ticker.add(() => {
    const now = performance.now(), dt = Math.min(0.05, (now - last) / 1000); last = now;
    const dy = scrollY - lastY; lastY = scrollY; boost = lerp(boost, dy * 4, 0.12);
    if (!on || !seg) return;
    off = (off + (70 + boost) * dt) % seg; if (off < 0) off += seg;
    tp.setAttribute('startOffset', (-off).toFixed(1));
  });
}
