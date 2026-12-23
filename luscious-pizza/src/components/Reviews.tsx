import { vars } from '../util';
import { DATA, pad2 } from '../content';
import { Down, Star } from './Icons';
import { SecHead } from './Ui';

/* BLOCK: reviews. A stack of cards on a tomato panel; src/motion/reviews.ts flips through them. */
export default function Reviews() {
  const d = DATA.reviews, n = d.items.length;
  return (
    <section data-block="reviews" className="reviews" id="reviews">
      <SecHead label={d.label} title={d.title} />
      <div className="reviews-panel" data-theme="tomato">
        <ul className="reviews-stats">{d.stats.map((s) => <li key={s.label} className="reviews-stat"><b>{s.value.toFixed(s.decimals) + s.suffix}</b><span>{s.label}</span></li>)}</ul>
        <ul className="reviews-stack" tabIndex={0} role="group" aria-roledescription="carousel" aria-label="Customer reviews">{d.items.map((r, i) => (
          <li key={r.name} className="reviews-card" data-i={i}>
            <div>
              <div className="reviews-top">
                <span className="reviews-stars" role="img" aria-label={`${r.stars} out of 5 stars`}>{[1, 2, 3, 4, 5].map((k) => <Star key={k} off={k > r.stars} />)}</span>
                <span className="reviews-pie t-micro">{r.pie}</span>
              </div>
              <h3 className="h-say" style={{ marginTop: 'clamp(.875rem,1.8vw,1.5rem)' }}>{r.title}</h3>
            </div>
            <div className="reviews-btm">
              <div className="reviews-who"><span className="reviews-face" style={vars({ '--face': r.face })} aria-hidden="true">{r.name[0]}</span><b className="h-name">{r.name}</b><span className="t-cap">{r.where}</span></div>
              <p className="t-lead">{r.text}</p>
            </div>
          </li>
        ))}</ul>
        <div className="reviews-nav">
          <button className="reviews-arrow" type="button" data-dir="1" aria-label="Next review"><Down style={{ transform: 'rotate(180deg)' }} /></button>
          <span className="reviews-count t-micro num" aria-live="polite">01 / {pad2(n)}</span>
          <button className="reviews-arrow" type="button" data-dir="-1" aria-label="Previous review"><Down /></button>
        </div>
        <span className="reviews-cursor" aria-hidden="true"><Down /></span>
      </div>
    </section>
  );
}
