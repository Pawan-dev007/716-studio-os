import { vars } from '../util';
import { ASSAMESE, DATA } from '../content';
import { Bit } from './Icons';

/* side graphics: two different pours of sauce. Right, a zigzag drizzle that tapers into drops; left, its looser
   cousin, set lower and leaning the other way (fewer, wider swings that open up as they go, not its mirror).
   One shared filter roughens the edges and knocks out a little grain, so they sit with the printed look of the
   illustrations. */
const pt = (x: number, y: number, k: number) => `${k ? 'L' : 'M'}${x.toFixed(1)} ${y.toFixed(1)}`;
let pour = '';
for (let k = 0; k <= 170; k++) { const t = k / 170, u = t * Math.PI * 4.5 + 0.4; pour += pt(150 + Math.sin(u) * (64 + 44 * t) * (1 + 0.16 * Math.sin(u * 1.3 + 1)), 40 + 384 * t - Math.cos(u * 2) * 8, k); }
let drizzle = '';
for (let k = 0; k <= 170; k++) { const t = k / 170, u = t * Math.PI * 5; drizzle += pt(150 + Math.sin(u) * (112 - 62 * t) + 18 * t, 30 + 380 * t - Math.cos(u * 2) * 7, k); }

export default function Hero() {
  const d = DATA.hero;
  return (
    <section data-block="hero" className="hero" id="hero">
      <svg width="0" height="0" style={{ position: 'absolute' }} aria-hidden="true"><defs>
        <filter id="hero-rough" x="-12%" y="-12%" width="124%" height="124%" colorInterpolationFilters="sRGB">
          <feTurbulence type="fractalNoise" baseFrequency="0.028" numOctaves={2} seed={7} result="wobble" />
          <feDisplacementMap in="SourceGraphic" in2="wobble" scale={11} xChannelSelector="R" yChannelSelector="G" result="shape" />
          <feTurbulence type="fractalNoise" baseFrequency="0.4" numOctaves={2} seed={3} result="grain" />
          <feColorMatrix in="grain" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  16 0 0 0 -11.4" result="specks" />
          <feComposite in="shape" in2="specks" operator="out" />
        </filter>
      </defs></svg>
      <svg className="hero-loop hero-loop--l" viewBox="0 0 300 470" aria-hidden="true"><g filter="url(#hero-rough)" transform="rotate(-24 150 235)">
        <path className="hero-pour" pathLength="1" strokeWidth="41" d={pour} />
        <circle className="hero-drop" cx="226" cy="6" r="13" />
      </g></svg>
      <svg className="hero-loop hero-loop--r" viewBox="0 0 300 470" aria-hidden="true"><g filter="url(#hero-rough)" transform="rotate(22 150 235)">
        <path className="hero-pour" pathLength="1" strokeWidth="38" d={drizzle} />
        <circle className="hero-drop" cx="212" cy="446" r="15" /><circle className="hero-drop" cx="186" cy="474" r="8" />
      </g></svg>
      {d.bits.map((b, i) => <span key={i} className="hero-bit" style={vars({ left: b.x, top: b.y, '--s': `${b.s / 16}rem`, '--a': `${b.a}deg`, '--t': `${b.t}s` })}><Bit kind={b.k} /></span>)}
      <h1 className="hero-title h-hero">
        {d.title.map((l) => <span key={l} className="hero-line">{l}</span>)}
        {d.pills.map((p) => <span key={p.text} className="hero-pill" style={{ left: p.x, top: p.y }}><span className="tag" lang={p.text === ASSAMESE ? 'as' : undefined} style={vars({ '--r': `${p.r}deg` })}>{p.text}</span></span>)}
      </h1>
      <div className="hero-globe">
        <div className="hero-spin"><div className="hero-disc"><img src={d.pizza} alt="" width="1024" height="1024" decoding="async" /></div></div>
        <img className="hero-rider" src={d.rider} alt="A rider on a red scooter going over a giant pizza" width="720" height="541" decoding="async" />
      </div>
    </section>
  );
}
