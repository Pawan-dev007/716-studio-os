/* The one journey both screens play, second by second (video time). 120 BPM: a bar is 2 s, downbeats on odd seconds.
   Scroll keys: [from, to, target, ease]. A target is [selector, align, nudge]: align 0 puts the element's top at the top
   of the screen, 1 its bottom at the bottom; the nudge is a share of the screen height. */
exports.URL = 'https://tmplandscapingny.com/';
exports.READY = '[data-tmp-hscroll-item]';
const up = 'https://tmplandscapingny.com/wp-content/uploads/2026/08/';
exports.VIDEOS = [up + 'tmp-hero-loop-hq-1.mp4', up + 'tmp-hero-loop-sm-1.mp4'];
const sec = (id) => `[aria-labelledby=${id}-heading]`, pin = (id) => `.pin-spacer:has(> ${sec(id)})`;   // on desktop some sections hold still while their content moves
/* the estimate form comes from another service, inside a frame */
exports.FRAME = { sel: 'iframe[data-form-id]', ready: 'input[name=email]' };
/* on phones something 15 px too wide stretches the page until it is scrolled and cuts off the call bar: hold it at the phone's width */
exports.PREP = () => { document.head.insertAdjacentHTML('beforeend', '<style>html,body{overflow-x:clip}</style>'); };
exports.FPS = 60;
exports.DUR = 44;
exports.START = 0.95;            // the page starts just before the wipe opens
exports.WIPE = [1.0, 1.75];
exports.COVER = 4.2;
const row = (id) => sec(id) + ' .tmp-hscroll-viewport';
exports.device = {
  desktop: { viewport: { width: 1366, height: 768 }, scale: 1960 / 1366, mobile: false, scroll: [
    [4.4, 6.2, [sec('story'), 0, 0.02], 'inout'],
    [8.0, 9.4, [pin('services'), 0, 0.005], 'inout'],
    [9.6, 14.8, [pin('services'), 1, -0.125], 'soft'],       // all 19 cards, sideways
    [15.2, 16.6, [pin('process'), 0, 0.1], 'inout'],
    [16.8, 20.2, [pin('process'), 1, -0.1], 'soft'],         // four steps
    [20.8, 22.4, [sec('seasonal'), 0, 0], 'inout'],
    [22.6, 25.6, [sec('seasonal'), 1, 0], 'soft'],
    [26.0, 27.6, [pin('work'), 0, 0.005], 'inout'],
    [27.7, 30.9, [pin('work'), 0, 3.6], 'soft'],             // about half of the gallery
    [31.2, 33.0, [sec('scale'), 0, -0.2], 'inout'],
    [34.6, 36.2, [sec('estimate'), 0, 0.09], 'inout'],
    [40.6, 42.2, [sec('finalcta'), 0, -0.04], 'inout'],
  ] },
  mobile: { viewport: { width: 390, height: 844 }, scale: 744 / 390, mobile: true, scroll: [
    [4.4, 6.2, [sec('story'), 0, 0], 'inout'],
    [8.0, 9.4, [sec('services'), 0, 0], 'inout'],
    [15.2, 16.5, [sec('process'), 0, -0.05], 'inout'],
    [17.0, 18.5, [sec('construction'), 0, -0.02], 'inout'],
    [20.8, 22.4, [sec('seasonal'), 0, 0.2], 'inout'],
    [22.6, 25.6, [sec('seasonal'), 1, 0.05], 'soft'],
    [26.0, 27.6, [sec('work'), 0, -0.05], 'inout'],
    [31.2, 33.0, [sec('scale'), 0, -0.05], 'inout'],
    [34.6, 36.2, [exports.FRAME.sel, 0, -0.15], 'inout'],
    [40.6, 42.2, [sec('finalcta'), 0, -0.05], 'inout'],
  ], swipe: [
    ...[0, 1, 2, 3, 4, 5].map((i) => [9.9 + i * 0.8, 10.5 + i * 0.8, row('services'), 320, 'out']),
    ...[0, 1, 2, 3].map((i) => [27.8 + i * 0.8, 28.4 + i * 0.8, row('work'), 330, 'out']),
  ] },
};
/* the form is only filled in, never sent: nothing here goes near its button */
exports.pointer = [
  { at: 2.7, to: ['.tmp-herovideo a.tmp-btn', 0.6, 0.6], only: 'desktop' },
  { at: 3.7, to: ['.tmp-herovideo a[href*=estimate]', 0.5, 0.6], only: 'desktop' },
  { at: 7.3, to: [sec('story') + ' a', 0.6, 0.6], only: 'desktop' },
  { at: 10.2, to: [sec('services') + ' h2', 0.9, 0.7], only: 'desktop' },
  { at: 23.4, to: [sec('seasonal') + ' h2', 0.6, 0.9], only: 'desktop' },
  { at: 33.4, to: [sec('scale') + ' .grid > :nth-child(2)', 0.5, 0.5], only: 'desktop' },
  { at: 34.2, to: [sec('scale') + ' .grid > :nth-child(3)', 0.5, 0.5], only: 'desktop' },
  { at: 36.4, tap: 36.5, form: true, to: ['input[name=first_name]', 0.4, 0.5], type: 'Sam', cps: 9 },
  { at: 37.2, tap: 37.3, form: true, to: ['input[name=last_name]', 0.4, 0.5], type: 'Miller', cps: 14 },
  { at: 38.1, tap: 38.2, form: true, to: ['input[name=phone]', 0.4, 0.5], type: '7165550142', cps: 16 },
  { at: 39.2, tap: 39.3, form: true, to: ['input[name=email]', 0.4, 0.5], type: 'sam@example.com', cps: 18 },
  { at: 42.5, to: [sec('finalcta') + ' a.tmp-btn', 0.6, 0.6], only: 'desktop' },
];
