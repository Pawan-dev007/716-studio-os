import type { CSSProperties } from 'react';
import { DATA, pad2 } from './content';

/* inline style with CSS custom properties (--r, --tile, …) */
export const vars = (v: Record<string, string | number | undefined>) => v as CSSProperties;
/* the delivery clock, mm:ss */
export const clockText = (sec: number) => `${pad2(Math.floor(sec / 60))}:${pad2(sec % 60)}`;
/* one run of the ribbon's slogans; the band repeats it four times */
export const RIBBON_WORDS = DATA.ribbon.map((w) => w + '  •  ').join('');
