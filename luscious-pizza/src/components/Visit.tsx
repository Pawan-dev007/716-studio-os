import { DATA } from '../content';
import { Cta, Lines, SecHead } from './Ui';

/* BLOCK: visit. The real shop front, what's inside, and how to get there. */
export default function Visit() {
  const d = DATA.visit;
  return (
    <section data-block="visit" className="visit" id="visit">
      <SecHead label={d.label} title={d.title} />
      <div className="visit-grid">
        <figure className="visit-photo visit-photo--main"><img src={d.photo.src} alt={d.photo.alt} width="1040" height="675" loading="lazy" decoding="async" /></figure>
        {d.side.map((p) => <figure key={p.src} className="visit-photo"><img src={p.src} alt={p.alt} width="765" height="500" loading="lazy" decoding="async" /></figure>)}
      </div>
      <div className="visit-info">
        <p className="h-say"><Lines lines={d.address} /></p>
        <div className="visit-go">
          <Cta link={d.map} mod="cta--l" />
          <a className="link t-lead num" href={DATA.shop.tel}>{DATA.shop.phone}</a>
        </div>
      </div>
    </section>
  );
}
