import { clockText, vars } from '../util';
import { DATA } from '../content';
import { Courier, StepIconArt } from './Icons';
import { SecHead } from './Ui';

/* BLOCK: delivery, the one place the courier lives. One fat line loops through the four steps and is drawn by the
   scroll; the courier rides its tip (src/motion/delivery.ts). */
export default function Delivery() {
  const d = DATA.delivery;
  return (
    <section data-block="delivery" className="delivery" id="delivery">
      <SecHead label={d.label} title={d.title} />
      <div className="delivery-stage">
        <svg className="delivery-line" aria-hidden="true"><path /></svg>
        <ol>{d.steps.map((s) => (
            <li key={s.a} className="delivery-step" style={vars({ '--x': s.x, '--pad': s.pad })}>
              <h3 className="delivery-name h-step"><span>{s.a}</span><span className="delivery-icon"><StepIconArt kind={s.icon} /></span><span>{s.b}</span></h3>
              <p className="delivery-bubble">{s.text}</p>
            </li>
        ))}</ol>
        <span className="delivery-end tag">{d.end}</span>
        <div className="delivery-rider" aria-hidden="true"><Courier /></div>
      </div>
      <p className="delivery-clock" role="timer" aria-label="Delivery countdown"><b>{clockText(d.minutes * 60)}</b><span>{d.steps[0].status}</span></p>
    </section>
  );
}
