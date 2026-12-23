/* The one journey both screens play, second by second (video time). 120 BPM: a bar is 2 s.
   Scroll keys: [from, to, target, ease]. A target is [selector, align]: align 0 puts the element's top at the top of
   the screen, 1 puts its bottom at the bottom, and a third number nudges it by that share of the screen height. */
exports.URL = 'http://localhost:8123/docs/';
exports.READY = '.hero-title';
exports.FPS = 60;
exports.DUR = 44;
exports.START = 0.95;            // the page's own clock starts here, behind the logo card
exports.WIPE = [1.0, 1.75];

const ALL = [
  [4.0, 6.6, ['.about', 0, 0.02], 'inout'],
  [6.6, 10.6, ['.about', 1, -0.02], 'soft'],
];
exports.device = {
  desktop: {
    viewport: { width: 1200, height: 675 }, scale: 1960 / 1200, mobile: false,
    scroll: [...ALL,
      [10.8, 13.4, ['.menu-filters', 0, -0.52], 'soft'],
      [15.8, 18.0, ['.menu-card:nth-child(4)', 0, -0.14], 'inout'],
      [18.8, 20.4, ['#menu-pizza', 0, -0.16], 'inout'],
      [24.9, 26.9, ['.delivery-stage', 0, -0.12], 'inout'],
      [26.9, 30.6, ['.delivery-end', 0, -0.62], 'soft'],
      [30.6, 32.6, ['.visit-grid', 0, -0.13], 'inout'],
      [33.6, 35.4, ['.order-main', 1, 0.03], 'inout'],
      [40.6, 42.4, ['.foot', 1, 0], 'inout'],
    ],
  },
  mobile: {
    viewport: { width: 390, height: 844 }, scale: 744 / 390, mobile: true,
    scroll: [...ALL,
      [10.8, 13.4, ['.menu-filters', 0, -0.40], 'soft'],
      [15.8, 18.0, ['.menu-card:nth-child(4)', 0, -0.12], 'inout'],
      [18.8, 20.4, ['#menu-pizza', 0, -0.12], 'inout'],
      [24.9, 26.9, ['.delivery-stage', 0, -0.12], 'inout'],
      [26.9, 30.6, ['.delivery-end', 0, -0.62], 'soft'],
      [30.6, 32.6, ['.visit-grid', 0, -0.14], 'inout'],
      [33.6, 35.4, ['.order-ticket', 1, 0.03], 'inout'],
      [40.6, 42.4, ['.foot', 1, 0], 'inout'],
    ],
  },
};
/* what the pointer (desktop) or finger (phone) does. at: when it arrives; tap: when it presses. */
exports.pointer = [
  { at: 2.9, to: ['.hero-pill:nth-of-type(4)', 0.1, 1.5], only: 'desktop' },
  { at: 3.8, to: ['.hero-rider', 0.75, 0.3], only: 'desktop' },
  { at: 13.9, tap: 14.0, to: ['[data-filter="Veg"]', 0.5, 0.55] },
  { at: 14.9, tap: 15.0, to: ['[data-filter="All"]', 0.5, 0.55] },
  { at: 20.9, tap: 21.0, to: ['#menu-pizza .board-row:nth-child(3) .board-price:nth-child(2)', 0.5, 0.55] },
  { at: 21.9, tap: 22.0, to: ['#menu-pizza .board-row:nth-child(5) .board-price:nth-child(3)', 0.5, 0.55] },
  { at: 22.9, tap: 23.0, to: ['#menu-pizza .board-row:nth-child(9) .board-price:nth-child(1)', 0.5, 0.55] },
  { at: 24.2, to: ['.cart', 0.5, 0.55], only: 'desktop' },
  { at: 35.7, tap: 35.8, to: ['#order-place', 0.3, 0.55], type: 'Eat in', cps: 11 },
  { at: 36.7, tap: 36.8, to: ['#order-name', 0.3, 0.55], type: 'Rima', cps: 9 },
  { at: 38.0, tap: 38.5, to: ['.order-submit', 0.6, 0.55] },
];
