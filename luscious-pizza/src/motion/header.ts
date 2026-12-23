import { mqHover, live, gsap } from './env';

/* the logo gets a paper pill and the hours fade once the page has scrolled */
export function initHeader(root: HTMLElement) {
  const onScroll = () => root.classList.toggle('is-scrolled', scrollY > 40);
  addEventListener('scroll', onScroll, { passive: true }); onScroll();
}

/* magnetic pull on every .cta (pointer devices only) */
export function initMagnets() {
  if (!live || !mqHover.matches) return;
  const pulled = new WeakSet<HTMLElement>();
  document.addEventListener('pointermove', (e) => {
    const b = (e.target as Element).closest?.<HTMLElement>('.cta'); if (!b) return;
    const r = b.getBoundingClientRect(), x = +gsap.getProperty(b, 'x'), y = +gsap.getProperty(b, 'y');
    const cx = r.left + r.width / 2 - x, cy = r.top + r.height / 2 - y;
    gsap.to(b, { x: (e.clientX - cx) * 0.22, y: (e.clientY - cy) * 0.3, duration: 0.35, ease: 'power3.out', overwrite: 'auto' });
    if (!pulled.has(b)) { pulled.add(b); b.addEventListener('pointerleave', () => { pulled.delete(b); gsap.to(b, { x: 0, y: 0, duration: 0.7, ease: 'elastic.out(1,0.45)', overwrite: 'auto' }); }, { once: true }); }
  });
}
