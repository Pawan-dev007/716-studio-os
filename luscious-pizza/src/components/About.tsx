import { Fragment } from 'react';
import { vars } from '../util';
import { ASSAMESE, DATA } from '../content';

/* BLOCK: about. Every letter is its own <i>, so the scroll can ink the paragraph in letter by letter. */
export default function About() {
  const d = DATA.about;
  return (
    <section data-block="about" className="about" id="about">
      <div className="about-pin">
        <p className="label">{d.label}</p>
        <div className="about-wrap">
          <h2 className="sr-only">About Luscious Pizza</h2>
          <p className="about-text h-say" aria-label={d.text}>
            {d.text.split(' ').map((w, i) => (
              <Fragment key={i}>{i > 0 && ' '}<span aria-hidden="true">{[...w].map((c, j) => <i key={j}>{c}</i>)}</span></Fragment>
            ))}
          </p>
          {d.facts.map((f) => <span key={f.text} className="about-fact"><span className="tag tag--accent" lang={f.text === ASSAMESE ? 'as' : undefined} style={vars({ '--r': `${f.r}deg` })}>{f.text}</span></span>)}
        </div>
      </div>
    </section>
  );
}
