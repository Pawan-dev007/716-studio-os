import { useEffect, useRef, useState, type FormEvent, type ReactNode } from 'react';
import { DATA, money } from '../content';
import { cart, useCart } from '../cart';
import { layoutChanged } from '../motion/env';
import { Arrow } from './Icons';

type Field = 'name' | 'place';
const RULES: Record<Field, (v: string) => string> = {
  name: (v) => (v.trim().length >= 2 ? '' : 'Add a name for the order.'),
  place: (v) => (v.trim().length >= 3 ? '' : 'Say pickup, eat in, or where to bring it.'),
};
const FIELDS: { name: Field; label: string; auto: string; placeholder: string }[] = [
  { name: 'place', label: 'Pickup, eat in or address', auto: 'off', placeholder: 'Pickup' },
  { name: 'name', label: 'Name', auto: 'name', placeholder: 'Your name' },
];
const blank = () => ({ name: '', place: '' });

const Row = ({ a, b, lead, sum }: { a: string; b: string; lead?: ReactNode; sum?: boolean }) => (
  <div className="order-row" style={sum ? { marginTop: '.5rem' } : undefined}>{lead}<span>{a}</span><i></i><b className={sum ? 'order-sum' : undefined}>{b}</b></div>
);

/* BLOCK: order. A ticket that lists the box, two checked fields and a door that opens while you are on the order
   button (click the door to keep it open). The button turns the box into a list to read out on the phone; nothing is
   sent anywhere. */
export default function Order() {
  const d = DATA.order;
  const state = useCart();
  const [values, setValues] = useState<Record<Field, string>>(blank);
  const [errors, setErrors] = useState<Record<Field, string>>(blank);
  const [checked, setChecked] = useState<Record<Field, boolean>>({ name: false, place: false });
  const [hover, setHover] = useState(false);
  const [pinned, setPinned] = useState(false);
  const [done, setDone] = useState(false);
  const doneRef = useRef<HTMLDivElement>(null);
  const firstRef = useRef<HTMLInputElement>(null);
  const inputs = useRef<Partial<Record<Field, HTMLInputElement | null>>>({});
  const back = useRef(false);

  /* the ticket changes height with the box */
  useEffect(() => { if (state.changed) layoutChanged(); }, [state]);
  useEffect(() => {
    if (done) {
      const el = doneRef.current!, y = el.getBoundingClientRect().top;
      el.focus({ preventScroll: true });
      /* the list is shorter than the form: on a phone it would end up above the screen */
      if (y < 80) scrollBy({ top: y - 96 });
    }
    else if (back.current) firstRef.current?.focus({ preventScroll: true });
    if (done || back.current) layoutChanged();
  }, [done]);

  const check = (name: Field, v = values[name]) => { const msg = RULES[name](v); setErrors((e) => ({ ...e, [name]: msg })); setChecked((c) => ({ ...c, [name]: true })); return !msg; };
  const submit = (e: FormEvent) => {
    e.preventDefault();
    const bad = FIELDS.filter((f) => !check(f.name));
    if (bad.length) { inputs.current[bad[0].name]?.focus(); return; }
    setDone(true); setPinned(true); setHover(false);
  };
  const edit = () => { back.current = true; setDone(false); setPinned(false); setHover(false); };
  const open = hover || pinned;

  return (
    <section data-block="order" className={`order${open ? ' is-open' : ''}`} id="order">
      <div className="order-panel" data-theme="yellow">
        <div className="order-head"><h2 className="h-hero" style={{ fontSize: 'clamp(3.75rem,10.5vw,9.375rem)' }}>{d.title}</h2>{d.pills.map((p) => <span key={p} className="tag">{p}</span>)}</div>
        <p className="order-lead t-lead">{d.lead}</p>
        <div className="order-main">
          <form className="order-ticket" noValidate hidden={!!done} onSubmit={submit}>
            <div className="order-ticket-head"><span className="label" style={{ fontSize: '.8125rem' }}>{d.ticket}</span><span className="t-micro num">{state.count ? `${state.count} ${state.count === 1 ? 'item' : 'items'}` : 'Empty'}</span></div>
            <div className="order-lines" aria-live="polite">
              {state.count
                ? state.items.map((i) => (
                  <Row key={i.name} a={i.name} b={money(i.qty * i.price)} lead={
                    <span className="order-qty">
                      <button className="order-step" type="button" aria-label={`One less ${i.name}`} onClick={() => cart.remove(i.name)}>−</button>
                      <span>{i.qty}</span>
                      <button className="order-step" type="button" aria-label={`One more ${i.name}`} onClick={() => cart.add(i)}>+</button>
                    </span>} />))
                : <p className="order-empty">Your box is empty. <a className="link" href="#menu">Pick something</a> first, or just call <a className="link" href={DATA.shop.tel}>{DATA.shop.phone}</a>.</p>}
              <div className="order-total"><Row a="Total" b={money(state.total)} sum /></div>
            </div>
            <div className="order-fields">{FIELDS.map((f) => (
              <div key={f.name} className="order-field">
                <label className="t-micro" htmlFor={`order-${f.name}`}>{f.label}</label>
                <input id={`order-${f.name}`} name={f.name} type="text" autoComplete={f.auto} placeholder={f.placeholder} aria-describedby={`order-${f.name}-err`}
                  aria-invalid={checked[f.name] ? !!errors[f.name] : undefined} value={values[f.name]}
                  ref={(el) => { inputs.current[f.name] = el; if (f.name === 'place') firstRef.current = el; }}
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
            <h3 className="h-say">{d.done.title}</h3>
            <p>{d.done.how}</p>
            <ul className="order-list">{state.items.map((i) => <li key={i.name}><b className="num">{i.qty} ×</b><span>{i.name}</span></li>)}</ul>
            <p><b>{values.name.trim()}</b>, {values.place.trim()}{state.count > 0 && <>. About <b className="num">{money(state.total)}</b> plus packing</>}.</p>
            <div className="order-done-go">
              <a className="cta cta--l" href={DATA.shop.tel}><span>{d.done.call}</span><span className="cta-dot"><Arrow /></span></a>
              <button className="link" type="button" onClick={edit}>{d.done.edit}</button>
            </div>
            <p className="t-lead num">{DATA.shop.phone}</p>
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
