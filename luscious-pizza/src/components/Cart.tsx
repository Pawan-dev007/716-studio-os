import { money } from '../content';
import { useCart } from '../cart';

/* floating cart: shows up once something is in the box, links to the order ticket */
export default function Cart() {
  const { count, total, changed } = useCart();
  return (
    <a className={`cart${count > 0 ? ' is-on' : ''}`} href="#order" aria-live="polite" aria-label={changed ? `Your box: ${count} items, ${money(total)}. Go to order.` : undefined}>
      <span>Your box</span><span className="cart-total num">{count ? money(total) : ''}</span><b className="cart-count">{count}</b>
    </a>
  );
}
