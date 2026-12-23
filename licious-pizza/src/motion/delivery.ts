import { DATA } from '../content';
import { clockText } from '../util';
import { $, $$, clamp, docTop, gsap, lerp, mqPhone, reduced } from './env';

type Pt = [number, number];

/* BLOCK: delivery. A single fat line loops through the four steps and is drawn by the scroll; the courier rides its
   tip, turning with the line. The steps wake up as the courier reaches them and the clock runs from the first stop to
   the doorbell. Runs with reduced motion too (it then jumps instead of easing). */
export function initDelivery(root: HTMLElement) {
  const d = DATA.delivery;
  const stage = $('.delivery-stage', root), svg = $<SVGSVGElement>('.delivery-line', root), path = $<SVGPathElement>('path', svg), rider = $('.delivery-rider', root);
  const steps = $$('.delivery-step', root), icons = $$('.delivery-icon', root), endTag = $('.delivery-end', root);
  const time = $('.delivery-clock b', root), status = $('.delivery-clock span', root);

  /* the line as a polyline: points, the length up to each point, and the lowest y reached so far */
  let xs: number[] = [], ys: number[] = [], ls: number[] = [], top: number[] = [], marks: number[] = [];
  let total = 0, pos = -1, drawn = -1, heading = 90, lastT = 0, lit = -2, shown = '';
  const push = (x: number, y: number) => { const n = xs.length; if (n) total += Math.hypot(x - xs[n - 1], y - ys[n - 1]); xs.push(x); ys.push(y); ls.push(total); top.push(n ? Math.max(top[n - 1], y) : y); };
  const curve = (a: Pt, c1: Pt, c2: Pt, b: Pt) => { const n = Math.max(10, Math.ceil((Math.hypot(c1[0] - a[0], c1[1] - a[1]) + Math.hypot(c2[0] - c1[0], c2[1] - c1[1]) + Math.hypot(b[0] - c2[0], b[1] - c2[1])) / 5)); for (let k = 1; k <= n; k++) { const t = k / n, u = 1 - t; push(u * u * u * a[0] + 3 * u * u * t * c1[0] + 3 * u * t * t * c2[0] + t * t * t * b[0], u * u * u * a[1] + 3 * u * u * t * c1[1] + 3 * u * t * t * c2[1] + t * t * t * b[1]); } };
  const down = (a: Pt, b: Pt, k = 0.55) => curve(a, [a[0], a[1] + (b[1] - a[1]) * k], [b[0], b[1] - (b[1] - a[1]) * k], b);

  function measure() {
    const W = stage.offsetWidth, H = stage.offsetHeight, sr = stage.getBoundingClientRect(), phone = mqPhone.matches, u = parseFloat(getComputedStyle(document.documentElement).fontSize) / 16;
    const P = icons.map((i): Pt => { const r = i.getBoundingClientRect(); return [r.left - sr.left + r.width / 2, r.top - sr.top + r.height / 2]; });
    const er = endTag.getBoundingClientRect(), E: Pt = [er.left - sr.left + er.width / 2, er.top - sr.top - (phone ? 44 : 62) * u];
    xs = []; ys = []; ls = []; top = []; marks = []; total = 0;
    /* one smooth S between neighbouring stops; the stops themselves are staggered left and right at every width */
    const S: Pt = [phone ? W * 0.3 : W * 0.84, phone ? 40 * u : 0];
    push(S[0], S[1]); down(S, P[0], 0.6); marks.push(xs.length - 1);
    for (let i = 0; i < P.length - 1; i++) { down(P[i], P[i + 1], 0.6); marks.push(xs.length - 1); }
    down(P[P.length - 1], E, 0.6); marks.push(xs.length - 1);
    svg.setAttribute('width', String(W)); svg.setAttribute('height', String(H)); svg.setAttribute('viewBox', `0 0 ${W} ${H}`);
    let dd = `M${xs[0].toFixed(1)} ${ys[0].toFixed(1)}`; for (let i = 1; i < xs.length; i++) dd += `L${xs[i].toFixed(1)} ${ys[i].toFixed(1)}`;
    path.setAttribute('d', dd); path.setAttribute('pathLength', total.toFixed(1)); path.style.strokeDasharray = `${total.toFixed(1)} ${total.toFixed(1)}`;
    pos = -1; drawn = -1; update(performance.now());
  }
  const at = (v: number) => { let lo = 0, hi = ls.length - 1; if (v <= ls[0]) return 0; if (v >= ls[hi]) return hi; while (hi - lo > 1) { const m = (lo + hi) >> 1; if (ls[m] <= v) lo = m; else hi = m; } return lo + (v - ls[lo]) / Math.max(1e-6, ls[hi] - ls[lo]); };
  const sample = (arr: number[], i: number) => { const a = Math.floor(i), b = Math.min(arr.length - 1, a + 1); return lerp(arr[a], arr[b], i - a); };

  function update(now: number) {
    if (!xs.length) return;
    /* how far down the stage the reader is: the line is drawn to the first point that reaches that height */
    const want = scrollY + innerHeight * 0.62 - docTop(stage);
    let lo = 0, hi = top.length - 1;
    if (want <= top[0]) hi = 0; else if (want < top[hi]) { while (hi - lo > 1) { const m = (lo + hi) >> 1; if (top[m] < want) lo = m; else hi = m; } }
    const goal = ls[hi];
    const dt = Math.min(0.064, Math.max(0.001, (now - lastT) / 1000)); lastT = now;
    const first = pos < 0;
    if (first || reduced()) pos = goal; else pos += (goal - pos) * (1 - Math.exp(-dt * 5.5));
    if (Math.abs(goal - pos) < 0.4) pos = goal;
    if (pos === drawn) return; drawn = pos;
    const i = at(pos), x = sample(xs, i), y = sample(ys, i), a = Math.max(0, i - 3), b = Math.min(xs.length - 1, i + 3);
    path.style.strokeDashoffset = Math.max(0, total - pos).toFixed(1);
    const aim = Math.atan2(sample(ys, b) - sample(ys, a), sample(xs, b) - sample(xs, a)) * 180 / Math.PI, turn = ((aim - heading + 540) % 360) - 180;
    heading += first || reduced() ? turn : turn * (1 - Math.exp(-dt * 16));
    rider.style.transform = `translate3d(${x.toFixed(1)}px,${y.toFixed(1)}px,0) rotate(${heading.toFixed(1)}deg)`;
    let idx = -1; marks.forEach((m, k) => { if (k < steps.length && i >= m - 2) idx = k; });
    if (idx !== lit) { steps.forEach((s, k) => s.classList.toggle('is-on', k <= idx)); status.textContent = d.steps[Math.max(0, idx)].status; lit = idx; }
    const p = clamp((pos - ls[marks[0]]) / Math.max(1, total - ls[marks[0]]), 0, 1), t = clockText(Math.round(d.minutes * 60 * (1 - p)));
    if (t !== shown) { time.textContent = t; shown = t; }
  }
  root.classList.add('is-live');
  measure();
  gsap.ticker.add(() => update(performance.now()));
  addEventListener('route:measure', measure);
}
