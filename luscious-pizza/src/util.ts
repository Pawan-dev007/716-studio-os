import type { CSSProperties } from 'react';
import { DATA } from './content';

/* inline style with CSS custom properties (--r, --tile, …) */
export const vars = (v: Record<string, string | number | undefined>) => v as CSSProperties;
/* the counter that follows the four steps, e.g. 2 / 4 */
export const stepText = (i: number, n: number) => `${i + 1} / ${n}`;
/* one run of the ribbon's slogans; the band repeats it four times */
export const RIBBON_WORDS = DATA.ribbon.map((w) => w + '  •  ').join('');
