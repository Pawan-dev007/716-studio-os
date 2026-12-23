import { useRef, useState } from 'react';
import { DATA } from '../content';
import { layoutChanged } from '../motion/env';
import { Lines } from './Ui';
import { Badge } from './Brand';

/* BLOCK: faq, written as a chat. One question is open at a time; its answer slides in as a reply bubble and the
   arrow in the drawing pokes at the box. */
export default function Faq() {
  const d = DATA.faq;
  const [open, setOpen] = useState(0);
  const [poke, setPoke] = useState(false);
  const pokeT = useRef(0);
  const toggle = (i: number) => {
    setOpen((o) => (o === i ? -1 : i));
    setPoke(true); window.clearTimeout(pokeT.current); pokeT.current = window.setTimeout(() => setPoke(false), 520);
    window.setTimeout(layoutChanged, 500);
  };
  return (
    <section data-block="faq" className="faq" id="faq">
      <div className="faq-side">
        <div><p className="label">{d.label}</p><h2 className="faq-title h-sec"><Lines lines={d.title} /></h2></div>
        <svg className={`faq-art${poke ? ' is-poke' : ''}`} viewBox="0 0 430 300" role="img" aria-label="An open pizza box with steam rising and an arrow pointing at it">
          <g stroke="#23120B" strokeWidth="5" strokeLinejoin="round" strokeLinecap="round">
            <path d="M70 196L96 64l160-34 22 122z" fill="#FFFBF0" />
            <path d="M152 92l42 18-46 22z" fill="#D0142B" />
            <path d="M70 196l138-44 152 44-150 50z" fill="#FFFBF0" />
            <path d="M70 196v26l140 50v-26z" fill="#F6E7C3" />
            <path d="M360 196v26l-150 50v-26z" fill="#F6E7C3" />
            <ellipse cx="212" cy="198" rx="104" ry="32" fill="#FFC93C" />
            <ellipse cx="212" cy="198" rx="86" ry="24" fill="#D0142B" />
            <g fill="#FFF4DA" strokeWidth="3.5"><ellipse cx="176" cy="192" rx="13" ry="5.5" /><ellipse cx="226" cy="187" rx="14" ry="6" /><ellipse cx="204" cy="208" rx="13" ry="5.5" /><ellipse cx="254" cy="204" rx="12" ry="5" /></g>
            <g fill="none"><path d="M168 150c-12-12 12-22 0-36" /><path d="M212 142c-12-12 12-22 0-36" /><path d="M256 150c-12-12 12-22 0-36" /></g>
            <path className="faq-arrow" d="M372 22l34 26-52 62 24 18-86 18 14-84 22 18z" fill="#D0142B" />
          </g>
        </svg>
      </div>
      <ul className="faq-list">{d.items.map((f, i) => (
        <li key={f.q} className={`faq-q${open === i ? ' is-open' : ''}`}>
          <h3><button className="faq-qbtn" type="button" aria-expanded={open === i} aria-controls={`faq-a-${i}`} id={`faq-q-${i}`} onClick={() => toggle(i)}>{f.q}</button></h3>
          <div className="faq-a" id={`faq-a-${i}`} role="region" aria-labelledby={`faq-q-${i}`}><div><div className="faq-reply"><p>{f.a}</p><span className="faq-me" aria-hidden="true"><Badge /></span></div></div></div>
        </li>
      ))}</ul>
    </section>
  );
}
