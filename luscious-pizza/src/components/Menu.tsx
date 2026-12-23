import { useRef, useState } from 'react';
import { DATA, money, SIZES, type Kind, type MenuGroup } from '../content';
import { cart } from '../cart';
import { Down } from './Icons';
import { ChipButton, Cta, Lines, SecHead } from './Ui';

/* one price on the board: a tap adds that size to the box, and the button turns green for a moment */
function Price({ name, price, size }: { name: string; price: number; size?: string }) {
  const [added, setAdded] = useState(false);
  const timer = useRef(0);
  const full = size ? `${name}, ${size}` : name;
  return (
    <button className={`board-price num${added ? ' is-added' : ''}`} type="button" aria-label={`Add ${full}, ${money(price)}`}
      onClick={() => { cart.add({ name: full, price }); setAdded(true); window.clearTimeout(timer.current); timer.current = window.setTimeout(() => setAdded(false), 900); }}>
      {money(price)}
    </button>
  );
}

/* the veg / non-veg mark used on food in India: a dot in a square */
const Mark = ({ kind }: { kind?: Kind }) => <span className="board-mark" data-kind={kind} role={kind && 'img'} aria-label={kind} />;

/* the shop's menu board: dark, red labels, gold names */
const Board = ({ groups }: { groups: MenuGroup[] }) => (
  <div className="board" id="menu-board">{groups.map((g) => {
    const sized = g.rows.some((r) => r.sizes), meal = g.id.startsWith('menu-meals');
    return (
      <section key={g.id} className="board-group" id={g.id}>
        <div className="board-head"><h3 className="board-title">{g.title}</h3>{sized && <span className="board-sizes" aria-hidden="true">{SIZES.map(([s]) => <span key={s}>{s}</span>)}</span>}</div>
        {g.note && <p className="board-note t-micro">{g.note}</p>}
        <ul>{g.rows.map((r) => {
          const name = meal ? `${g.title}: ${r.name}` : r.name;
          return (
            <li key={r.name} className="board-row" data-kind={r.kind}>
              <Mark kind={r.kind} />
              <span className="board-name">{r.name}{r.note && <small>{r.note}</small>}</span>
              <span className="board-prices">{r.sizes
                ? r.sizes.map((p, i) => <Price key={SIZES[i][0]} name={name} price={p} size={SIZES[i][1]} />)
                : <Price name={name} price={r.price!} />}</span>
            </li>
          );
        })}</ul>
      </section>
    );
  })}</div>
);

/* BLOCK: menu. Six photo cards that jump to their part of the board, and the board itself. The filter
   (src/motion/menu.ts) hides cards and rows and slides the remaining cards to their new seats. */
export default function Menu() {
  const d = DATA.menu;
  return (
    <section data-block="menu" className="menu" id="menu">
      <SecHead label={d.label} title={d.title} />
      <div className="menu-filters" role="group" aria-label="Filter the menu">{d.filters.map((f, i) => <ChipButton key={f} text={f} pressed={i === 0} filter={f} />)}</div>
      <ul className="menu-grid">{d.cards.map((c, i) => (
        <li key={c.name} className="menu-card" data-i={i}>
          <a href={`#${c.to}`}>
            <div className="menu-tile">
              <div className="menu-tags">{c.tags.map((t) => <span key={t} className="menu-tag" data-tag={t}>{t}</span>)}</div>
              <img className="menu-pie" src={c.image} alt={c.alt} width="765" height="902" loading="lazy" decoding="async" />
            </div>
            <div className="menu-row">
              <span className="menu-price"><small>from</small><span className="num">{money(c.from)}</span></span>
              <div className="menu-info"><h3 className="h-name">{c.name}</h3><p className="menu-desc t-micro">{c.desc}</p></div>
              <span className="menu-go"><Down /></span>
            </div>
          </a>
        </li>
      ))}</ul>
      <p className="board-hint t-lead">{d.hint}</p>
      <Board groups={d.groups} />
      <div className="menu-end">
        <h2 className="menu-end-title h-sec"><Lines lines={d.end.title} />{d.end.pills.map((p) => <span key={p} className="tag">{p}</span>)}</h2>
        <Cta link={d.end.cta} mod="cta--l" />
      </div>
    </section>
  );
}
