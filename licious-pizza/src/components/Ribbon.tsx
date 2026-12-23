import { RIBBON_WORDS } from '../util';

/* TRANSITION: ribbon (hero → about). A tomato band rises across the page with the slogans running along it. */
export default function Ribbon() {
  return (
    <div data-transition="ribbon">
      <svg className="ribbon-svg" viewBox="0 0 1440 400" aria-hidden="true">
        <path className="ribbon-under" d="M-140 372C260 258 760 120 1580 176V460H-140Z" />
        <path id="ribbon-path" className="ribbon-band" d="M-140 372C260 258 760 120 1580 176" />
        <text className="ribbon-text" dy="22"><textPath href="#ribbon-path" startOffset="0">{RIBBON_WORDS.repeat(4)}</textPath></text>
      </svg>
    </div>
  );
}
