import { vars } from '../util';
import { DATA } from '../content';

/* TRANSITION: conveyor (about → menu). A row of square tiles slides sideways with the scroll. */
export default function Conveyor() {
  return (
    <div data-transition="conveyor">
      <div className="conv-track">{DATA.conveyor.map((t, i) => (
        <div key={i} className={`conv-tile${t.photo ? ' conv-tile--photo' : ''}`} style={vars({ '--tile': t.tile, '--tile-ink': t.ink })}>
          {t.image
            ? <img src={t.image} alt={t.alt} width="640" height="640" loading="lazy" decoding="async" />
            : <><span className="conv-big">{t.big}</span><span className="conv-note t-micro"><span>{t.note?.[0]}</span><span>{t.note?.[1]}</span></span></>}
        </div>
      ))}</div>
    </div>
  );
}
