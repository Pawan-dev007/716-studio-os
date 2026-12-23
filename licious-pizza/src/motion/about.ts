import { $$, clamp, live, ScrollTrigger } from './env';

/* BLOCK: about. The section holds still (sticky, 300vh) while the paragraph inks in letter by letter: a tomato front
   runs through the text and fades to ink behind it; the three facts pop in on the way. */
export function initAbout(root: HTMLElement) {
  if (!live) return;
  const chars = $$('.about-text i', root), facts = $$('.about-fact', root), n = chars.length, TAIL = 9;
  root.classList.add('is-live');
  let last = 0;
  const paint = (p: number) => {
    const front = Math.round(clamp((p - 0.06) / 0.8, 0, 1) * (n + TAIL));
    if (front === last) return;
    for (let i = Math.max(0, Math.min(last, front) - TAIL - 1); i < Math.min(n, Math.max(last, front) + 1); i++) {
      const behind = front - i;
      chars[i].style.color = behind <= 0 ? '' : behind > TAIL ? 'var(--ink)' : `color-mix(in srgb,var(--accent) ${Math.round(100 - behind / TAIL * 100)}%,var(--ink))`;
    }
    last = front;
    facts.forEach((f, i) => f.classList.toggle('is-in', p > [0.26, 0.5, 0.74][i]));
  };
  ScrollTrigger.create({ trigger: root, start: 'top top', end: 'bottom bottom', onUpdate: (s) => paint(s.progress), onRefresh: (s) => paint(s.progress) });
}
