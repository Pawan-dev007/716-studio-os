import { useSyncExternalStore } from 'react';

/* tiny cart store: the menu adds, the order ticket adds and removes, the floating cart shows the total */
export type CartLine = { name: string; price: number; qty: number };
export type CartState = { count: number; total: number; items: CartLine[]; changed: boolean };

const lines = new Map<string, CartLine>();
const subs = new Set<() => void>();
let state: CartState = { count: 0, total: 0, items: [], changed: false };

const emit = () => {
  let count = 0, total = 0;
  lines.forEach((i) => { count += i.qty; total += i.qty * i.price; });
  state = { count, total, items: [...lines.values()].map((i) => ({ ...i })), changed: true };
  subs.forEach((f) => f());
};

export const cart = {
  add(it: { name: string; price: number }) { const cur = lines.get(it.name); lines.set(it.name, { name: it.name, price: it.price, qty: (cur ? cur.qty : 0) + 1 }); emit(); },
  remove(name: string) { const cur = lines.get(name); if (!cur) return; if (cur.qty > 1) cur.qty -= 1; else lines.delete(name); emit(); },
  clear() { lines.clear(); emit(); },
  subscribe(f: () => void) { subs.add(f); return () => { subs.delete(f); }; },
  get: () => state,
};

export const useCart = () => useSyncExternalStore(cart.subscribe, cart.get);
