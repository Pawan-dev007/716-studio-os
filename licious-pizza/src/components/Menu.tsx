import { useRef, useState } from 'react';
import { vars } from '../util';
import { DATA, money, type MenuItem } from '../content';
import { cart } from '../cart';
import { Plus } from './Icons';
import { ChipButton, Cta, Lines, SecHead } from './Ui';

/* the + button: adds the pie to the box and turns green for a moment */
function AddButton({ item }: { item: MenuItem }) {
  const [added, setAdded] = useState(false);
  const timer = useRef(0);
  return (
    <button className={`menu-add${added ? ' is-added' : ''}`} type="button" aria-label={`Add ${item.name} to your box`}
      onClick={() => { cart.add(item); setAdded(true); window.clearTimeout(timer.current); timer.current = window.setTimeout(() => setAdded(false), 900); }}>
      <Plus />
    </button>
  );
}

/* BLOCK: menu. The filter (src/motion/menu.ts) hides cards and slides the rest to their new seats. */
export default function Menu() {
  const d = DATA.menu;
  return (
    <section data-block="menu" className="menu" id="menu">
      <SecHead label={d.label} title={d.title} />
      <div className="menu-filters" role="group" aria-label="Filter pizzas">{d.filters.map((f, i) => <ChipButton key={f} text={f} pressed={i === 0} filter={f} />)}</div>
      <ul className="menu-grid">{d.items.map((it, i) => (
        <li key={it.name} className="menu-card" data-i={i}>
          <div className="menu-tile" style={vars({ '--tile': it.tile })}>
            <div className="menu-tags">{it.tags.filter((t) => t !== 'Classic').map((t) => <span key={t} className="menu-tag" data-tag={t}>{t}</span>)}</div>
            <img className="menu-pie" src={it.image} alt={`${it.name} pizza, seen from above`} width="640" height="640" decoding="async" />
          </div>
          <div className="menu-row">
            <span className="menu-price num">{money(it.price)}</span>
            <div className="menu-info"><h3 className="h-name">{it.name}</h3><p className="menu-desc t-micro">{it.desc}</p></div>
            <AddButton item={it} />
          </div>
        </li>
      ))}</ul>
      <div className="menu-end">
        <h2 className="menu-end-title h-sec"><Lines lines={d.end.title} />{d.end.pills.map((p) => <span key={p} className="tag">{p}</span>)}</h2>
        <Cta link={d.end.cta} mod="cta--l" />
      </div>
    </section>
  );
}
