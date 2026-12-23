import type { CSSProperties, JSX } from 'react';
import type { BitKind, StepIcon } from '../content';

/* Every drawing on the page that is not a photo: ui icons, the four step icons (tiny flat illustrations with an ink
   outline), the hero's loose toppings and the courier seen from above. Colours are the palette's hex values. */

export const Arrow = () => (
  <svg viewBox="0 0 12 12" fill="none" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><path d="M2.5 9.5l7-7M4 2.5h5.5V8" /></svg>
);

export const Down = ({ style }: { style?: CSSProperties }) => (
  <svg viewBox="0 0 16 16" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true" style={style}><path d="M8 2.5v11M3.5 9l4.5 4.5L12.5 9" /></svg>
);

export const Plus = () => (
  <svg viewBox="0 0 14 14" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" aria-hidden="true"><path d="M7 1.5v11M1.5 7h11" /></svg>
);

export const Star = ({ off }: { off?: boolean }) => (
  <svg className={off ? 'is-off' : undefined} viewBox="0 0 20 20" fill="currentColor" aria-hidden="true"><path d="M10 1.5l2.6 5.4 5.9.8-4.3 4.1 1 5.9L10 14.9l-5.2 2.8 1-5.9L1.5 7.7l5.9-.8z" /></svg>
);

/* the chip's hover fill: one zigzag stroke drawn across the pill */
export const Scribble = () => (
  <svg viewBox="0 0 100 32" preserveAspectRatio="none" aria-hidden="true"><path pathLength="1" d="M-8 3L108 1L-8 11L108 11L-8 21L108 21L-8 31L108 30" /></svg>
);

export const Logo = () => (
  <svg viewBox="0 0 32 32" aria-hidden="true"><path d="M3 8C11 3.5 21 3.5 29 8L16 29z" fill="#FFF4DA" /><circle cx="13" cy="13" r="2.3" fill="#E8371E" /><circle cx="18.5" cy="17" r="1.9" fill="#E8371E" /></svg>
);

const Slice = () => (
  <svg viewBox="0 0 70 70" aria-hidden="true"><g stroke="#23120B" strokeWidth="3.4" strokeLinejoin="round" strokeLinecap="round"><path d="M9 20C24 9 46 9 61 20L35 63z" fill="#FFC93C" /><path d="M9 20C24 9 46 9 61 20l-4 6.5C44 17.5 26 17.5 13 26.5z" fill="#F6E7C3" /><circle cx="29" cy="33" r="5" fill="#E8371E" /><circle cx="41" cy="38" r="4" fill="#E8371E" /><circle cx="35" cy="49" r="3" fill="#E8371E" /></g></svg>
);
const Flame = () => (
  <svg viewBox="0 0 70 70" aria-hidden="true"><g stroke="#23120B" strokeWidth="3.4" strokeLinejoin="round" strokeLinecap="round"><path d="M35 6c2 12 19 18 19 36a19 19 0 0 1-38 0c0-9 6-13 7-21 6 3 9 7 9 13 3-8 4-17 3-28z" fill="#E8371E" /><path d="M35 34c1 6 9 9 9 16a9 9 0 0 1-18 0c0-4 3-6 4-9 2 1 4 3 4 5 1-3 1-8 1-12z" fill="#FFC93C" /></g></svg>
);
const Helmet = () => (
  <svg viewBox="0 0 70 70" aria-hidden="true"><g stroke="#23120B" strokeWidth="3.4" strokeLinejoin="round" strokeLinecap="round"><path d="M9 43a26 26 0 0 1 52 0v6H9z" fill="#E8371E" /><path d="M38 43a14 14 0 0 1 23 0v6H38z" fill="#FFF4DA" /><path d="M5 49h60v7H5z" fill="#23120B" /><path d="M20 30c4-6 10-9 16-9" fill="none" stroke="#FFC93C" /></g></svg>
);
const Bell = () => (
  <svg viewBox="0 0 70 70" aria-hidden="true"><g stroke="#23120B" strokeWidth="3.4" strokeLinejoin="round" strokeLinecap="round"><path d="M15 48V33a20 20 0 0 1 40 0v15l6 6H9z" fill="#FFC93C" /><path d="M28 58a7 7 0 0 0 14 0z" fill="#E8371E" /><path d="M35 6v7" fill="none" /><path d="M60 16l4-4M10 16l-4-4" fill="none" stroke="#E8371E" /></g></svg>
);
const STEPS: Record<StepIcon, () => JSX.Element> = { slice: Slice, flame: Flame, helmet: Helmet, bell: Bell };
export const StepIconArt = ({ kind }: { kind: StepIcon }) => { const C = STEPS[kind]; return <C />; };

const Basil = () => (
  <svg viewBox="0 0 60 60" aria-hidden="true"><path d="M8 52C4 26 20 8 52 6c2 28-14 46-44 46z" fill="#1E8E4E" /><path d="M12 48C22 34 34 22 48 12" fill="none" stroke="#FFF4DA" strokeWidth="2.5" strokeLinecap="round" opacity=".7" /></svg>
);
const Pep = () => (
  <svg viewBox="0 0 60 60" aria-hidden="true"><circle cx="30" cy="30" r="27" fill="#E8371E" /><circle cx="21" cy="22" r="4" fill="#FFF4DA" opacity=".8" /><circle cx="38" cy="27" r="3" fill="#FFF4DA" opacity=".8" /><circle cx="27" cy="40" r="3.5" fill="#FFF4DA" opacity=".8" /></svg>
);
const Olive = () => (
  <svg viewBox="0 0 60 60" aria-hidden="true"><circle cx="30" cy="30" r="20" fill="none" stroke="#23120B" strokeWidth="15" /></svg>
);
const Chili = () => (
  <svg viewBox="0 0 60 60" aria-hidden="true"><path d="M12 14c10 2 16 10 20 20 4 9 10 15 22 16-10 6-24 4-32-8-6-9-8-18-10-28z" fill="#E8371E" /><path d="M12 14c-2-4 0-8 4-10" fill="none" stroke="#1E8E4E" strokeWidth="5" strokeLinecap="round" /></svg>
);
const BITS: Record<BitKind, () => JSX.Element> = { basil: Basil, pep: Pep, olive: Olive, chili: Chili };
export const Bit = ({ kind }: { kind: BitKind }) => { const C = BITS[kind]; return <C />; };

/* the courier seen from above, nose pointing right: it can follow any loop of the line */
export const Courier = () => (
  <svg viewBox="0 0 140 80" aria-hidden="true">
    <rect x="5" y="33.5" width="22" height="13" rx="6.5" fill="#23120B" /><rect x="121" y="34" width="18" height="12" rx="6" fill="#23120B" />
    <rect x="40" y="27" width="64" height="26" rx="13" fill="#E8371E" stroke="#23120B" strokeWidth="2.5" /><rect x="104" y="31" width="28" height="18" rx="9" fill="#E8371E" stroke="#23120B" strokeWidth="2.5" />
    <rect x="95" y="20" width="14" height="40" rx="7" fill="#E8371E" stroke="#23120B" strokeWidth="2.5" /><circle cx="128" cy="40" r="3.8" fill="#FFC93C" />
    <rect x="9" y="17" width="42" height="46" rx="8" fill="#FFF4DA" stroke="#23120B" strokeWidth="2.5" /><rect x="10.5" y="18.5" width="11" height="43" rx="5.5" fill="#1E8E4E" />
    <circle cx="35" cy="40" r="8" fill="#E8371E" /><circle cx="35" cy="40" r="4.2" fill="#FFC93C" />
    <path d="M71 24.5l29-7M71 55.5l29 7" stroke="#23120B" strokeWidth="12.5" strokeLinecap="round" /><path d="M71 24.5l29-7M71 55.5l29 7" stroke="#FFF4DA" strokeWidth="8" strokeLinecap="round" />
    <ellipse cx="67" cy="40" rx="12" ry="20.5" fill="#FFF4DA" stroke="#23120B" strokeWidth="2.5" />
    <path d="M101.5 12.5v55" stroke="#23120B" strokeWidth="5.5" strokeLinecap="round" /><circle cx="72" cy="40" r="12.5" fill="#23120B" />
    <rect x="65" y="37.5" width="19" height="5" rx="2.5" fill="#FFC93C" />
  </svg>
);
