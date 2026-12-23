/* The one journey both screens play, second by second (video time). 120 BPM: a bar is 2 s, downbeats on odd seconds.
   Scroll keys: [from, to, target, ease]. A target is [selector, align, nudge]: align 0 puts the element's top at the top
   of the screen, 1 its bottom at the bottom; the nudge is a share of the screen height. */
exports.URL = 'https://storage.googleapis.com/webild/previews/e93a1439-c52f-4b3a-915b-3ed223e01a01/index.html';
exports.READY = '#hero h1';
/* runs in the page once it has loaded: gives the questions a handle */
exports.PREP = () => document.querySelectorAll('#faq button').forEach((b, i) => { b.dataset.q = i; });
exports.FPS = 60;
exports.DUR = 44;
exports.START = -0.2;            // the page has its own loading curtain: it lifts just after the logo fades
exports.WATCH = { from: 37, to: 41, sel: '#bouncing-objects li' };
exports.WIPE = [0.7, 1.0];
const scroll = (x) => [
  [3.4, 7.0, ['#about', 0, x.about], 'late'],
  [8.8, 11.0, ['#services header', 0, x.head], 'inout'],
  [11.4, 20.6, ['#gallery', 0, 0], 'soft'],
  [20.6, 24.8, ['#gallery', 1, x.galEnd], 'soft'],
  [24.8, 27.2, ['#faq', 0, x.faq], 'inout'],
  [30.8, 32.4, ['#contact form', 0, x.form], 'inout'],
  [37.0, 38.6, ['#bouncing-objects', 1, x.fall], 'inout'],
  [41.0, 42.4, ['#footer', 1, 0], 'inout'],
];
exports.device = {
  desktop: { viewport: { width: 1200, height: 675 }, scale: 1960 / 1200, mobile: false, scroll: scroll({ about: 0.02, head: -0.2, galEnd: -0.3, faq: 0.08, form: -0.32, fall: 0.02 }) },
  mobile: { viewport: { width: 390, height: 844 }, scale: 744 / 390, mobile: true, scroll: scroll({ about: 0.02, head: -0.14, galEnd: -0.3, faq: 0.07, form: -0.2, fall: 0.02 }) },
};
/* the form is only filled in, never sent */
exports.pointer = [
  { at: 2.7, to: ['#hero h1', 0.92, 1.1], only: 'desktop' },
  { at: 3.4, to: ['#hero a[href="#services"]', 0.6, 0.6], only: 'desktop' },
  { at: 10.6, to: ['#services header', 1.1, 0.9], only: 'desktop' },
  { at: 22.4, to: ['#gallery h2', 2.2, 3.4], only: 'desktop' },
  { at: 27.9, tap: 28.0, to: ['[data-q="2"]', 0.5, 0.5] },
  { at: 29.4, tap: 29.5, to: ['[data-q="4"]', 0.5, 0.5] },
  { at: 32.7, tap: 32.8, to: ['#contact [name=name]', 0.3, 0.5], type: 'Sam', cps: 9 },
  { at: 33.4, tap: 33.5, to: ['#contact [name=company]', 0.3, 0.5], type: 'Eastwood', cps: 16 },
  { at: 34.2, tap: 34.3, to: ['#contact [name=email]', 0.3, 0.5], type: 'sam@example.com', cps: 20 },
  { at: 35.3, tap: 35.4, to: ['#contact [name=message]', 0.3, 0.3], type: 'Mount a TV, fix a drawer', cps: 20 },
  { at: 36.9, to: ['#contact button[type=submit]', 0.5, 0.55], only: 'desktop' },
];
