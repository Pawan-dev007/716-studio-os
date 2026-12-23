import { gsap } from 'gsap';
import { ScrollTrigger } from 'gsap/ScrollTrigger';

gsap.registerPlugin(ScrollTrigger);
export { gsap, ScrollTrigger };

export const $ = <T extends Element = HTMLElement>(s: string, r: ParentNode = document) => r.querySelector(s) as T;
export const $$ = <T extends Element = HTMLElement>(s: string, r: ParentNode = document) => [...r.querySelectorAll<T>(s)];
export const mqReduce = matchMedia('(prefers-reduced-motion: reduce)');
export const mqMobile = matchMedia('(max-width: 991px)');
export const mqPhone = matchMedia('(max-width: 767px)');
export const mqHover = matchMedia('(hover: hover) and (pointer: fine)');
export const reduced = () => mqReduce.matches;
/* with reduced motion nothing animates: the page is built static (the delivery line still follows the scroll) */
export const live = !reduced();
export const clamp = (v: number, a: number, b: number) => Math.min(b, Math.max(a, v));
export const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
export const docTop = (el: HTMLElement | null) => { let y = 0; while (el) { y += el.offsetTop; el = el.offsetParent as HTMLElement | null; } return y; };

/* anything that changes the page height says so; triggers and the delivery line are re-measured (see boot.ts) */
export const layoutChanged = () => dispatchEvent(new Event('layout:change'));
