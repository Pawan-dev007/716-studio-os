/* The one journey both screens play, second by second (video time). 120 BPM: a bar is 2 s, downbeats on odd seconds.
   Scroll keys: [from, to, target, ease]. A target is [selector, align, nudge]: align 0 puts the element's top at the top
   of the screen, 1 its bottom at the bottom; the nudge is a share of the screen height. */
exports.URL = 'https://metatreeservicesny.com/';
exports.READY = '.elementor-element-441f383';
const el = (id) => '.elementor-element-' + id;
/* the estimate form comes from another service, inside a frame */
exports.FRAME = { sel: '.mts-ghl-form iframe', ready: 'input[name=email]' };
/* runs in the page once it has loaded: gives the questions a handle, and shows the footer's heart as text, as a visitor's browser does */
exports.PREP = () => { document.querySelectorAll('.e-n-accordion-item-title').forEach((b, i) => { b.dataset.q = i; });
  document.querySelector('.mts-credit-txt > span').classList.add('heart'); document.querySelector('.heart').textContent = '';   // drawn by CSS, so the emoji script leaves it alone
  document.head.insertAdjacentHTML('beforeend', '<style>.heart::before{content:"\\2764"}</style>'); };
exports.FPS = 60;
exports.DUR = 44;
exports.START = 0.95;            // the page starts just before the wipe opens
exports.WIPE = [1.0, 1.75];
exports.COVER = 4.25;
exports.device = {
  desktop: { viewport: { width: 1200, height: 675 }, scale: 1960 / 1200, mobile: false, scroll: [
    [4.4, 6.4, [el('2b0524c'), 0, -0.02], 'inout'],          // who we are
    [8.6, 10.6, [el('64b4a78'), 0, -0.04], 'inout'],         // service cards
    [13.5, 15.1, [el('64b4a78'), 1, 0.04], 'inout'],
    [16.6, 18.8, [el('c6a7d12'), 0, -0.01], 'inout'],         // the flower
    [21.4, 23.6, [el('96fb963'), 0, -0.24], 'inout'],        // tips
    [26.6, 28.0, [el('c9bb6ae'), 0, -0.01], 'inout'],        // big flower button
    [29.4, 31.0, [el('fe4344f'), 0, 0.39], 'inout'],         // estimate form
    [36.6, 38.0, [el('127e9f6'), 0, -0.23], 'inout'],        // questions
    [41.0, 42.4, ['#main-footer', 1, 0], 'inout'],
  ] },
  mobile: { viewport: { width: 390, height: 844 }, scale: 744 / 390, mobile: true, scroll: [
    [4.4, 6.4, [el('2b0524c'), 0, -0.15], 'inout'],
    [8.6, 10.6, [el('64b4a78'), 0, -0.16], 'inout'],
    [11.4, 16.0, [el('64b4a78'), 1, -0.02], 'soft'],         // six cards, one under the other
    [16.6, 18.8, [el('c6a7d12'), 0, -0.37], 'inout'],
    [21.4, 23.6, [el('96fb963'), 0, -0.31], 'inout'],
    [23.9, 26.2, [el('96fb963'), 1, 0.02], 'soft'],
    [26.6, 28.0, [el('c9bb6ae'), 0, -0.2], 'inout'],
    [29.4, 31.0, [el('46a8b0f'), 0, -0.18], 'inout'],
    [36.6, 38.0, [el('127e9f6'), 0, -0.18], 'inout'],
    [41.0, 42.4, ['#main-footer', 1, 0], 'inout'],
  ] },
};
/* the form is only filled in, never sent: nothing here goes near its button */
const card = (n, x, y) => [el('64b4a78') + ' .e-loop-item:nth-of-type(' + n + ')', x, y], tip = (id) => [el(id), 0.5, 0.45];
exports.pointer = [
  { at: 2.7, to: [el('441f383'), 0.5, 0.85], only: 'desktop' },
  { at: 3.5, to: [el('942a0aa'), 0.6, 0.6], only: 'desktop' },
  { at: 7.4, to: [el('9ddb4f0'), 0.6, 0.5], only: 'desktop' },
  { at: 11.0, to: card(1, 0.5, 0.75), only: 'desktop' },
  { at: 11.75, to: card(2, 0.5, 0.7), only: 'desktop' },
  { at: 12.5, to: card(3, 0.5, 0.75), only: 'desktop' },
  { at: 13.25, to: card(4, 0.5, 0.7), only: 'desktop' },
  { at: 15.6, to: card(6, 0.5, 0.7), only: 'desktop' },
  { at: 20.0, to: [el('6aa7574'), 0.5, 0.5], only: 'desktop' },
  { at: 24.0, to: tip('52f6383'), only: 'desktop' },
  { at: 25.0, to: tip('238ea08'), only: 'desktop' },
  { at: 26.0, to: tip('5e3da77'), only: 'desktop' },
  { at: 28.5, to: [el('197b850'), 0.55, 0.5], only: 'desktop' },
  { at: 31.2, tap: 31.3, form: true, to: ['input[name=first_name]', 0.4, 0.5], type: 'Sam', cps: 9 },
  { at: 32.2, tap: 32.3, form: true, to: ['input[name=last_name]', 0.4, 0.5], type: 'Miller', cps: 14 },
  { at: 33.2, tap: 33.3, form: true, to: ['input[name=phone]', 0.4, 0.5], type: '7165550142', cps: 16 },
  { at: 34.4, tap: 34.5, form: true, to: ['input[name=email]', 0.4, 0.5], type: 'sam@example.com', cps: 18 },
  { at: 38.4, tap: 38.5, to: ['[data-q="1"]', 0.4, 0.5] },
  { at: 39.9, tap: 40.0, to: ['[data-q="3"]', 0.4, 0.5] },
];
