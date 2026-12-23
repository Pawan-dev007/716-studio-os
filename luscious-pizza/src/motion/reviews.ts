import { DATA, pad2 } from '../content';
import { $, $$, gsap, live, mqHover, ScrollTrigger } from './env';

/* BLOCK: reviews.
   1. A stack of cards lying on top of each other: the top one lies straight, the rest are turned. Click the upper half
      and the top card flies up and goes to the back; click the lower half and the last one comes back from below.
      Arrows and the arrow keys do the same. One click made mid-flight is remembered and played right after.
   2. On a mouse, the cursor turns into an arrow that shows which way the click will send the cards.
   3. The three numbers count up once. */
export function initReviews(root: HTMLElement) {
  const d = DATA.reviews, n = d.items.length;
  const panel = $('.reviews-panel', root), stack = $('.reviews-stack', root), cards = $$('.reviews-card', stack), count = $('.reviews-count', root);
  const turns = [-7.5, 6.8, -5.5, 8.2, -8.5, 6.2], rest = (i: number) => turns[i % turns.length];
  let cur = 0, busy = false, queued = 0;
  const depth = (i: number) => (i - cur + n) % n;
  const turn = (card: HTMLElement, deg: number) => { if (live) gsap.set(card, { rotation: deg, yPercent: 0 }); else card.style.setProperty('--rot', deg + 'deg'); };
  const restack = () => {
    cards.forEach((c, i) => { c.style.zIndex = String(n - depth(i)); c.setAttribute('aria-hidden', String(i !== cur)); if (!live) turn(c, i === cur ? 0 : rest(i)); });
    count.textContent = `${pad2(cur + 1)} / ${pad2(n)}`;
  };
  cards.forEach((c, i) => turn(c, i === cur ? 0 : rest(i))); restack();
  const settle = () => { restack(); busy = false; if (queued) { const q = queued; queued = 0; go(q); } };
  const next = () => {
    const from = cur, to = (cur + 1) % n, out = cards[from];
    if (!live) { cur = to; restack(); return; }
    busy = true;
    gsap.to(cards[to], { rotation: 0, duration: 0.35, ease: 'power2.out', overwrite: true });
    gsap.to(out, {
      yPercent: -140, rotation: rest(from) + (from % 2 ? -9 : 9), duration: 0.38, ease: 'power2.inOut', overwrite: true,
      onComplete: () => {
        cur = to; restack(); out.style.zIndex = '0';
        gsap.to(out, { yPercent: 0, rotation: rest(from), duration: 0.38, ease: 'power2.out', overwrite: true, onComplete: settle });
      }
    });
  };
  const prev = () => {
    const from = cur, to = (cur - 1 + n) % n, inc = cards[to];
    if (!live) { cur = to; restack(); return; }
    busy = true;
    gsap.to(cards[from], { rotation: rest(from), duration: 0.35, ease: 'power2.out', overwrite: true });
    gsap.to(inc, {
      yPercent: 120, rotation: rest(to) + (to % 2 ? -8 : 8), duration: 0.38, ease: 'power2.inOut', overwrite: true,
      onComplete: () => {
        cur = to; restack(); inc.style.zIndex = String(n + 10);
        gsap.to(inc, { yPercent: 0, rotation: 0, duration: 0.38, ease: 'power2.out', overwrite: true, onComplete: settle });
      }
    });
  };
  function go(dir: number) { if (n < 2) return; if (busy) { queued = dir; return; } (dir > 0 ? next : prev)(); }
  $$('.reviews-arrow', root).forEach((b) => b.addEventListener('click', (e) => { e.stopPropagation(); go(+b.dataset.dir!); }));
  stack.addEventListener('keydown', (e) => { if (e.key === 'ArrowUp' || e.key === 'ArrowRight') { e.preventDefault(); go(1); } if (e.key === 'ArrowDown' || e.key === 'ArrowLeft') { e.preventDefault(); go(-1); } });
  const upper = (e: MouseEvent) => { const r = panel.getBoundingClientRect(); return e.clientY - r.top < r.height / 2; };
  panel.addEventListener('click', (e) => { if ((e.target as Element).closest('.reviews-arrow')) return; go(!mqHover.matches || upper(e) ? 1 : -1); });

  if (live && mqHover.matches) {
    const cur2 = $('.reviews-cursor', root);
    const x = gsap.quickTo(cur2, 'x', { duration: 0.15, ease: 'power2.out' }), y = gsap.quickTo(cur2, 'y', { duration: 0.15, ease: 'power2.out' });
    let dir = 180, shown = false;
    gsap.set(cur2, { scale: 0, opacity: 0, rotation: dir });
    panel.classList.add('has-cursor');
    const show = (on: boolean) => { if (on === shown) return; shown = on; gsap.to(cur2, on ? { scale: 1, opacity: 1, duration: 0.3, ease: 'back.out(2)', overwrite: 'auto' } : { scale: 0, opacity: 0, duration: 0.2, ease: 'power2.in', overwrite: 'auto' }); };
    const aim = (e: PointerEvent) => { const want = upper(e) ? 180 : 0; if (want !== dir) { dir = want; gsap.to(cur2, { rotation: dir, duration: 0.25, ease: 'power2.out' }); } };
    panel.addEventListener('pointerenter', (e) => { const r = panel.getBoundingClientRect(); gsap.set(cur2, { x: e.clientX - r.left, y: e.clientY - r.top }); dir = upper(e) ? 180 : 0; gsap.set(cur2, { rotation: dir }); show(true); });
    panel.addEventListener('pointermove', (e) => { const r = panel.getBoundingClientRect(); x(e.clientX - r.left); y(e.clientY - r.top); aim(e); show(!(e.target as Element).closest('.reviews-arrow')); });
    panel.addEventListener('pointerleave', () => show(false));
  }
  if (!live) return;
  const nums = $$('.reviews-stat b', root);
  ScrollTrigger.create({ trigger: panel, start: 'top 70%', once: true, onEnter: () => nums.forEach((el, i) => { const s = d.stats[i], o = { v: 0 }; gsap.to(o, { v: s.value, duration: 1.4, delay: i * 0.12, ease: 'power3.out', onUpdate: () => { el.textContent = o.v.toFixed(s.decimals) + s.suffix; } }); }) });
}
