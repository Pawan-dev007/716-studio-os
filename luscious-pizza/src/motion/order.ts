import { $$, gsap, live, ScrollTrigger } from './env';

/* BLOCK: order. The two stickers on the headline land once (the form and the door are React, components/Order.tsx). */
export function initOrder(root: HTMLElement) {
  if (!live) return;
  const tags = $$('.order-head .tag', root);
  ScrollTrigger.create({ trigger: root, start: 'top 60%', once: true, onEnter: () => { gsap.from(tags, { scale: 0.4, opacity: 0, rotation: '-=18', duration: 0.5, ease: 'back.out(2)', stagger: 0.14 }); } });
}
