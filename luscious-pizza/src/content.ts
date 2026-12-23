/* Every word and price on the page, and the content each block is built from. Edit here; the markup follows.
   Lines given as arrays are set on separate lines (a <br> between them).
   Prices are copied from the shop's printed menu board. */

export type Link = [text: string, href: string];
export type BitKind = 'basil' | 'pep' | 'olive' | 'chili';
export type StepIcon = 'slice' | 'flame' | 'chair' | 'bell';
/* veg and non-veg follow the menu board; rows it doesn't class are left unmarked and stay in view under every filter */
export type Kind = 'Veg' | 'Non veg';

export type MenuCard = { name: string; desc: string; from: number; tags: Kind[]; image: string; alt: string; to: string };
export type MenuRow = { name: string; note?: string; kind?: Kind; price?: number; sizes?: [number, number, number] };
export type MenuGroup = { id: string; title: string; note?: string; rows: MenuRow[] };
export type Review = { stars: number; title: string; text: string; pie: string; name: string; where: string; face: string };

const PHONE = '+91 93958 76767', TEL = 'tel:+919395876767', MAP = 'https://share.google/GnoiL7Q231lNaia2F';
/* the shop's name in Assamese, as on the sign */
export const ASSAMESE = 'লুচিয়াছ পিজ্জা';

const veg = (name: string, ...sizes: [number, number, number]): MenuRow => ({ name, kind: 'Veg', sizes });
const non = (name: string, ...sizes: [number, number, number]): MenuRow => ({ name, kind: 'Non veg', sizes });
const one = (name: string, price: number, kind?: Kind, note?: string): MenuRow => ({ name, price, kind, note });

export const DATA = {
  /* the label that stays on screen until the shop has approved the site; set to null when it goes live */
  demo: ['Preview', 'not the shop’s live site yet'] as [string, string] | null,
  shop: { phone: PHONE, tel: TEL, map: MAP },
  header: {
    nav: [['Menu', '#menu'], ['Find us', '#visit']] as Link[],
    hours: ['Titabor', 'Upper Assam'],
    cta: ['Order now', '#order'] as Link
  },
  hero: {
    title: ['Say yes', 'to pizza'],
    pills: [
      { text: ASSAMESE, x: '-12%', y: '34%', r: -9 },
      { text: 'Veg and chicken', x: '95%', y: '12%', r: 4 },
      { text: 'Pizzas from ₹100', x: '86%', y: '76%', r: -6 }
    ],
    pizza: 'img/pizza-hero.webp',
    rider: 'img/courier.webp',
    /* loose toppings: kind, position, size in design px, base angle, float period in seconds */
    bits: [
      { k: 'basil', x: '21%', y: '60%', s: 54, a: -24, t: 7 }, { k: 'pep', x: '24%', y: '76%', s: 46, a: 0, t: 5.5 },
      { k: 'olive', x: '9%', y: '82%', s: 30, a: 0, t: 6.5 }, { k: 'chili', x: '80%', y: '60%', s: 60, a: 18, t: 6 },
      { k: 'basil', x: '88%', y: '79%', s: 40, a: 140, t: 7.5 }, { k: 'pep', x: '73%', y: '80%', s: 34, a: 0, t: 5 },
      { k: 'olive', x: '30%', y: '50%', s: 24, a: 0, t: 8 }, { k: 'pep', x: '68%', y: '46%', s: 26, a: 0, t: 6.8 }
    ] as { k: BitKind; x: string; y: string; s: number; a: number; t: number }[]
  },
  ribbon: ['Say yes to pizza', 'Buy a large, get a small', 'Wednesday 6–8 pm', 'Made in Titabor'],
  about: {
    label: 'About the shop',
    text: 'We’re a pizza place in Titabor, with a big red sign over the door. There’s paneer pizza, chicken pizza and one that comes in a clay matka. Sit under the bamboo, take the green chair or the swing, and say yes to a slice.',
    facts: [{ text: '19 pizzas', r: 5 }, { text: 'Yes, there’s a swing', r: -6 }, { text: ASSAMESE, r: 4 }]
  },
  /* photo: fills the tile; without it the picture is a cut-out that turns with the scroll */
  conveyor: [
    { tile: 'var(--c-tomato)', image: 'img/photo-pizza.webp', photo: true, alt: 'A corn and cheese pizza in front of the shop window' },
    { tile: 'var(--c-ink)', ink: 'var(--c-yellow)', big: 'Wed', note: ['Buy a large, get a small', '6–8 pm'] },
    { tile: 'var(--c-yellow)', image: 'img/plate-popcorn.webp', alt: 'A plate of popcorn bites with ketchup and mayonnaise' },
    { tile: 'var(--c-basil)', image: 'img/shop-inside.webp', photo: true, alt: 'Inside the shop: spotted bamboo beams, cane lamps and a pizza painted on the wall' },
    { tile: 'var(--c-paper)', ink: 'var(--c-tomato)', big: 'S·M·L', note: ['Three sizes', 'Cheese burst from ₹50'] },
    { tile: 'var(--c-tomato)', image: 'img/plate-momo.webp', alt: 'A plate of fried momo' },
    { tile: 'var(--c-sand)', image: 'img/photo-white-pasta.webp', photo: true, alt: 'White sauce pasta with paneer and corn' },
    { tile: 'var(--c-yellow)', image: 'img/shop-night.webp', photo: true, alt: 'The shop front at night under strings of lights' }
  ] as { tile: string; ink?: string; image?: string; alt?: string; photo?: boolean; big?: string; note?: [string, string] }[],
  menu: {
    label: 'The menu',
    title: ['What are you', 'saying yes to?'],
    filters: ['All', 'Veg', 'Non veg'],
    cards: [
      { name: 'Pizza', desc: 'Small, medium or large', from: 100, tags: ['Veg', 'Non veg'], image: 'img/photo-pizza.webp', alt: 'A corn and cheese pizza on a black plate', to: 'menu-pizza' },
      { name: 'Meals', desc: 'Two pizzas, fries and Coke', from: 320, tags: ['Veg', 'Non veg'], image: 'img/photo-share.webp', alt: 'Three hands holding slices of corn pizza', to: 'menu-meals' },
      { name: 'Burgers', desc: 'Veg, paneer or chicken', from: 100, tags: ['Veg', 'Non veg'], image: 'img/photo-burger.webp', alt: 'A burger with lettuce, cheese and red sauce', to: 'menu-burgers' },
      { name: 'Pasta', desc: 'White sauce or red sauce', from: 120, tags: ['Veg', 'Non veg'], image: 'img/photo-pasta.webp', alt: 'A bowl of penne pasta in a creamy sauce', to: 'menu-pasta' },
      { name: 'Momo', desc: 'Chicken, plain or fried', from: 60, tags: ['Non veg'], image: 'img/photo-momo.webp', alt: 'A plate of fried momo with a white dip', to: 'menu-momo' },
      { name: 'Starters', desc: 'Popcorn chicken and nuggets', from: 140, tags: ['Non veg'], image: 'img/photo-popcorn.webp', alt: 'A plate of popcorn bites with two dips', to: 'menu-starters' }
    ] as MenuCard[],
    hint: 'Tap a price to put it in your box.',
    groups: [
      { id: 'menu-pizza', title: 'Veg pizza', rows: [
        veg('Cheese Pizza', 100, 250, 400), veg('Sweet Corn Onion Pizza', 150, 280, 450), veg('Paneer Pizza', 250, 400, 550),
        veg('Spicy Paneer Pizza', 300, 430, 600), veg('Spicy Paneer & Corn Pizza', 350, 460, 650), veg('Mushroom Pizza', 280, 450, 600),
        veg('Paneer Mushroom Mix Pizza', 350, 500, 650), veg('Masala Tandoori Paneer Pizza', 330, 450, 600), veg('Luscious Special Pizza', 350, 500, 850),
        one('Paneer Matka Pizza', 150, 'Veg', 'In a clay pot')
      ] },
      { id: 'menu-pizza-chicken', title: 'Non veg pizza', rows: [
        non('Chicken Pizza', 180, 300, 550), non('Spicy Chicken Pizza', 300, 360, 680), non('Spicy Chicken & Corn Pizza', 350, 470, 700),
        non('Chicken Mushroom Pizza', 390, 500, 720), non('Chicken Sausage Pizza', 350, 580, 800), non('Masala Tandoori Chicken Pizza', 350, 500, 600),
        non('Luscious Special Chicken Pizza', 400, 750, 900), non('BBQ Chicken Pizza', 250, 340, 600),
        one('Chicken Matka Pizza', 180, 'Non veg', 'In a clay pot')
      ] },
      { id: 'menu-burgers', title: 'Burgers', rows: [
        one('Veg Cheese Burger', 100, 'Veg'), one('Paneer Burger', 150, 'Veg'), one('Luscious Special Veg Burger', 200, 'Veg'),
        one('Chicken Burger', 100, 'Non veg'), one('BBQ Chicken Burger', 150, 'Non veg'), one('Luscious Special Chicken Burger', 200, 'Non veg')
      ] },
      { id: 'menu-pasta', title: 'Pasta', rows: [
        one('White Sauce Pasta, veg', 150, 'Veg'), one('Red Sauce Pasta, veg', 120, 'Veg'),
        one('White Sauce Pasta, non veg', 200, 'Non veg'), one('Red Sauce Pasta, non veg', 170, 'Non veg')
      ] },
      { id: 'menu-extras', title: 'Fries and dips', note: 'Coke and water are sold at MRP.', rows: [
        one('French Fry', 80), one('Peri Peri French Fry', 120), one('Peri Peri Dip', 20), one('Tandoori Dip', 30), one('Cheesy Dip', 50)
      ] },
      { id: 'menu-add-on', title: 'Add on', rows: [{ name: 'Cheese Burst', note: 'For any size of pizza', sizes: [50, 70, 90] }] },
      { id: 'menu-meals', title: 'Meal for 2', note: '2 small pizzas, 1 French fry and 1 Coke', rows: [
        one('Sweet Corn Onion + Cheese', 320, 'Veg'), one('Paneer + Mushroom', 600, 'Veg'), one('Spicy Paneer + Spicy Paneer & Corn', 720, 'Veg'),
        one('Chicken + Chicken Sausage', 600, 'Non veg'), one('Spicy Chicken & Corn + Chicken Mushroom', 840, 'Non veg')
      ] },
      { id: 'menu-meals-4', title: 'Meal for 4', note: '2 medium pizzas, 1 French fry and 2 Cokes', rows: [
        one('Sweet Corn Onion + Spicy Paneer', 800, 'Veg'), one('Spicy Paneer & Corn + Paneer Mushroom', 1000, 'Veg'),
        one('Spicy Chicken + Spicy Chicken & Corn', 920, 'Non veg'), one('Chicken Sausage + Luscious Special', 1400, 'Non veg')
      ] },
      { id: 'menu-starters', title: 'Starters', rows: [
        one('Chicken Popcorn', 140, 'Non veg', '20 pcs'), one('Peri Peri Chicken Popcorn', 180, 'Non veg', '20 pcs'),
        one('Chicken Nuggets', 190, 'Non veg', '10 pcs'), one('Peri Peri Chicken Nuggets', 220, 'Non veg', '10 pcs')
      ] },
      { id: 'menu-momo', title: 'Momo', rows: [one('Chicken Momo', 60, 'Non veg', '5 pcs'), one('Fried Chicken Momo', 80, 'Non veg', '5 pcs')] }
    ] as MenuGroup[],
    end: { title: ['Buy a large,', 'get a small free.'], pills: ['Wednesday', '6–8 pm'], cta: ['Order now', '#order'] as Link }
  },
  delivery: {
    label: 'How it works',
    title: ['Hungry to happy', 'in four moves'],
    /* x: where the name sits on desktop; pad: its inset on phones (odd steps from the right) */
    steps: [
      { a: 'Pick', b: 'a pizza', icon: 'slice', text: 'Tap the prices on the menu. Your box adds them up as you go.', status: 'Pick a pizza', x: '46%', pad: '7%' },
      { a: 'Ring', b: 'the shop', icon: 'bell', text: 'Call and read out your list. Ask about delivery while you’re on the phone.', status: 'Ring the shop', x: '9%', pad: '3%' },
      { a: 'Bake', b: 'it hot', icon: 'flame', text: 'The kitchen takes it from there. Cheese burst goes in now too.', status: 'In the oven', x: '44%', pad: '10%' },
      { a: 'Eat', b: 'it here', icon: 'chair', text: 'Grab a green chair, or have it packed to go.', status: 'Time to eat', x: '16%', pad: '9%' }
    ] as { a: string; b: string; icon: StepIcon; text: string; status: string; x: string; pad: string }[],
    end: 'You said yes'
  },
  visit: {
    label: 'Find us',
    title: ['Look for the', 'big red sign'],
    photo: { src: 'img/shop-day.webp', alt: 'The Luscious Pizza shop front in Titabor: a red sign with the name in English and Assamese over a glass front' },
    side: [
      { src: 'img/shop-inside.webp', alt: 'Bamboo beams, cane lamps and food painted on the dark wall inside' },
      { src: 'img/shop-night.webp', alt: 'The shop at night with strings of lights hanging over the sign' }
    ],
    address: ['Tiniali, Dhodar Ali Road', 'Titabor, Assam 785630'],
    map: ['Open in Google Maps', MAP] as Link
  },
  reviews: {
    label: 'Reviews',
    title: ['Said with their', 'mouths full'],
    /* Empty until there are real ones: with no items the whole block, and its footer link, stay off the page.
       stats: { value: 4.9, decimals: 1, suffix: '', label: 'rating' }; items: see the Review type above. */
    stats: [] as { value: number; decimals: number; suffix: string; label: string }[],
    items: [] as Review[]
  },
  faq: {
    label: 'Good to know',
    title: ['Fair', 'questions'],
    items: [
      { q: 'What’s the Wednesday offer?', a: 'Buy a large pizza, get a small one free. It’s happy hour, every Wednesday from 6 to 8 pm.' },
      { q: 'What does cheese burst cost?', a: '₹50 on a small pizza, ₹70 on a medium and ₹90 on a large.' },
      { q: 'Do you have meals for sharing?', a: 'Yes. The meal for 2 is two small pizzas, a French fry and a Coke, from ₹320. The meal for 4 is two medium pizzas, a French fry and two Cokes, from ₹800.' },
      { q: 'What’s a matka pizza?', a: 'Pizza in a clay pot. The paneer one is ₹150 and the chicken one is ₹180.' },
      { q: 'Is there a packing charge?', a: 'Yes, ₹10. It’s printed on the menu and isn’t in the total on this page.' },
      { q: 'What time do you close?', a: `Call ${PHONE} before you set out and we’ll tell you today’s hours.` }
    ]
  },
  order: {
    title: 'Ring ring.',
    pills: ['Order by phone', 'Say yes to pizza'],
    lead: 'Build your list here, then call the shop and read it out.',
    ticket: 'Your list',
    submit: 'Get my list ready',
    note: 'Packing is ₹10 extra. The shop confirms the final bill.',
    doorSays: 'Pizza!',
    done: { title: 'Your list is ready.', how: 'Nothing has been sent. Call the shop and read this out to place the order.', call: 'Call the shop', edit: 'Change my list' }
  },
  footer: {
    say: ['Go on,', 'say yes.'],
    cta: ['Order now', '#order'] as Link,
    contact: ['Call the shop', PHONE, TEL],
    cols: [
      { title: 'Menu', links: [['Pizza', '#menu-pizza'], ['Meals', '#menu-meals'], ['Burgers', '#menu-burgers'], ['Pasta', '#menu-pasta'], ['Momo', '#menu-momo']] as Link[] },
      { title: 'More', links: [['How it works', '#delivery'], ['Reviews', '#reviews'], ['Questions', '#faq']] as Link[] },
      { title: 'Find us', rows: ['Tiniali,', 'Dhodar Ali Road,', 'Titabor 785630'], links: [['Google Maps', MAP]] as Link[] }
    ] as { title: string; links?: Link[]; rows?: string[] }[],
    legal: ['© 2026 Luscious Pizza', 'Prices from the shop’s menu board. Please check when you call.']
  }
};

export const SIZES = [['S', 'small'], ['M', 'medium'], ['L', 'large']] as const;
export const money = (n: number) => '₹' + n.toLocaleString('en-IN');
export const pad2 = (n: number) => String(n).padStart(2, '0');
