import { useEffect, useRef, useState, type FormEvent, type ReactNode } from 'react';
import { DATA, money } from '../content';
import { cart, useCart } from '../cart';
import { layoutChanged } from '../motion/env';
import { Arrow } from './Icons';

type Field = 'address' | 'phone';
const RULES: Record<Field, (v: string) => string> = {
  address: (v) => (v.trim().length >= 5 ? '' : 'Add a street and a number so we can find the door.'),
  phone: (v) => (v.replace(/\D/g, '').length >= 7 ? '' : 'Add a number the courier can call.'),
};
const FIELDS: { name: Field; label: string; type: string; mode?: 'tel'; auto: string; placeholder: string }[] = [
  { name: 'address', label: 'Delivery address', type: 'text', auto: 'street-address', placeholder: '214 Fulton St, apt 5' },
  { name: 'phone', label: 'Phone', type: 'tel', mode: 'tel', auto: 'tel', placeholder: '(555) 025-0025' },
];

const Row = ({ a, b, lead, sum }: { a: string; b: string; lead?: ReactNode; sum?: boolean }) => (
  <div className="order-row" style={sum ? { marginTop: '.5rem' } : undefined}>{lead}<span>{a}</span><i></i><b className={sum ? 'order-sum' : undefined}>{b}</b></div>
);

/* BLOCK: order. A ticket that lists the box, two checked fields and a door that opens while you are on the order
   button (click the door to keep it open). Sending shows a confirmation; nothing is sent anywhere. */
export default function Order() {
  const d = DATA.order;
  const state = useCart();
  const [values, setValues] = useState<Record<Field, string>>({ address: '', phone: '' });
  const [errors, setErrors] = useState<Record<Field, string>>({ address: '', phone: '' });
  const [checked, setChecked] = useState<Record<Field, boolean>>({ address: false, phone: false });
  const [hover, setHover] = useState(false);
  const [pinned, setPinned] = useState(false);
  const [done, setDone] = useState<{ summary: string; address: string } | null>(null);
  const doneRef = useRef<HTMLDivElement>(null);
  const addressRef = useRef<HTMLInputElement>(null);
  const inputs = useRef<Partial<Record<Field, HTMLInputElement | null>>>({});
  const back = useRef(false);

  /* the ticket changes height with the box */
  useEffect(() => { if (state.changed) layoutChanged(); }, [state]);
  useEffect(() => {
    if (done) doneRef.current?.focus({ preventScroll: true });
    else if (back.current) addressRef.current?.focus({ preventScroll: true });
    if (done || back.current) layoutChanged();
  }, [done]);

  const check = (name: Field, v = values[name]) => { const msg = RULES[name](v); setErrors((e) => ({ ...e, [name]: msg })); setChecked((c) => ({ ...c, [name]: true })); return !msg; };
  const submit = (e: FormEvent) => {
    e.preventDefault();
    const bad = FIELDS.filter((f) => !check(f.name));
    if (bad.length) { inputs.current[bad[0].name]?.focus(); return; }
    const address = values.address.trim().replace(/[<>&]/g, '');
    const summary = state.count ? `${state.items.map((i) => `${i.qty} × ${i.name}`).join(', ')}, ${money(state.total)},` : 'A courier is';
    setDone({ summary, address }); setPinned(true); setHover(false);
  };
  const again = () => {
    setValues({ address: '', phone: '' }); setErrors({ address: '', phone: '' }); setChecked({ address: false, phone: false });
    cart.clear(); back.current = true; setDone(null); setPinned(false); setHover(false);
  };
  const open = hover || pinned;

  return (
    <section data-block="order" className={`order${open ? ' is-open' : ''}`} id="order">
      <div className="order-panel" data-theme="yellow">
        <div className="order-head"><h2 className="h-hero" style={{ fontSize: 'clamp(3.75rem,10.5vw,9.375rem)' }}>{d.title}</h2>{d.pills.map((p) => <span key={p} className="tag">{p}</span>)}</div>
        <p className="order-lead t-lead">{d.lead}</p>
        <div className="order-main">
          <form className="order-ticket" noValidate hidden={!!done} onSubmit={submit}>
            <div className="order-ticket-head"><span className="label" style={{ fontSize: '.8125rem' }}>{d.ticket}</span><span className="t-micro num">{d.number}</span></div>
            <div className="order-lines" aria-live="polite">
              {state.count
                ? state.items.map((i) => (
                  <Row key={i.name} a={i.name} b={money(i.qty * i.price)} lead={
                    <span className="order-qty">
                      <button className="order-step" type="button" aria-label={`One less ${i.name}`} onClick={() => cart.remove(i.name)}>−</button>
                      <span>{i.qty}</span>
                      <button className="order-step" type="button" aria-label={`One more ${i.name}`} onClick={() => cart.add(i)}>+</button>
                    </span>} />))
                : <p className="order-empty">Your box is empty. <a className="link" href="#menu">Pick a pie</a> first, or order and tell the courier at the door.</p>}
              <div className="order-total"><Row a="Delivery" b="Free" /><Row a="Total" b={money(state.total)} sum /></div>
            </div>
            <div className="order-fields">{FIELDS.map((f) => (
              <div key={f.name} className="order-field">
                <label className="t-micro" htmlFor={`order-${f.name}`}>{f.label}</label>
                <input id={`order-${f.name}`} name={f.name} type={f.type} inputMode={f.mode} autoComplete={f.auto} placeholder={f.placeholder} aria-describedby={`order-${f.name}-err`}
                  aria-invalid={checked[f.name] ? !!errors[f.name] : undefined} value={values[f.name]}
                  ref={(el) => { inputs.current[f.name] = el; if (f.name === 'address') addressRef.current = el; }}
                  onChange={(e) => { const v = e.target.value; setValues((s) => ({ ...s, [f.name]: v })); if (errors[f.name]) check(f.name, v); }}
                  onBlur={(e) => { if (e.target.value) check(f.name, e.target.value); }} />
                <span className="order-err" id={`order-${f.name}-err`} role="alert">{errors[f.name]}</span>
              </div>
            ))}</div>
            <button className="cta cta--l cta--wide order-submit" type="submit"
              onPointerEnter={(e) => { if (e.pointerType === 'mouse') setHover(true); }} onPointerLeave={() => setHover(false)}
              onFocus={() => setHover(true)} onBlur={() => setHover(false)}>
              <span>{d.submit}</span><span className="cta-dot"><Arrow /></span>
            </button>
            <p className="order-note t-micro">{d.note}</p>
          </form>
          <div className="order-done" hidden={!done} tabIndex={-1} ref={doneRef}>{done && <>
            <p className="t-micro">{d.ticket} {d.number} · confirmed</p>
            <h3 className="h-say" style={{ marginTop: '.75rem', fontSize: 'clamp(1.625rem,2.8vw,2.5rem)' }}>Order’s in. 25:00 on the clock.</h3>
            <p>{done.summary} heading to <b>{done.address}</b>.</p>
            <p className="t-micro" style={{ opacity: 0.7 }}>This is a concept site, so nothing was actually sent. Sorry about the cravings.</p>
            <button className="cta" type="button" onClick={again}><span>Start another order</span><span className="cta-dot"><Arrow /></span></button>
          </>}</div>
          <div className="order-scene">
            <button className="order-door" type="button" aria-label="Open the door" aria-pressed={open} onClick={() => { setPinned(!pinned); setHover(false); }}>
              <span className="order-inside"><span>{d.doorSays}</span></span>
              <img className="order-frame" src="img/door-frame.webp" alt="" width="655" height="984" loading="lazy" decoding="async" />
              <img className="order-leaf" src="img/door-leaf.webp" alt="" width="396" height="795" loading="lazy" decoding="async" />
            </button>
          </div>
        </div>
      </div>
    </section>
  );
}
