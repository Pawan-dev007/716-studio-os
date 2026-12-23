/* Every word on the page, and the content each block is built from. Edit here; the markup follows.
   Lines given as arrays are set on separate lines (a <br> between them). */

export type Link = [text: string, href: string];
export type BitKind = 'basil' | 'pep' | 'olive' | 'chili';
export type StepIcon = 'slice' | 'flame' | 'helmet' | 'bell';

export type MenuItem = { name: string; desc: string; price: number; tags: string[]; tile: string; image: string };
export type Review = { stars: number; title: string; text: string; pie: string; name: string; where: string; face: string };

export const DATA = {
  /* the label that stays on screen while this is a demo; set to null for a real store */
  demo: ['Demo site', 'no real orders'] as [string, string] | null,
  header: {
    brand: 'Licious Pizza',
    nav: [['Menu', '#menu'], ['How it works', '#delivery']] as Link[],
    hours: ['Every day', '11am – 2am'],
    cta: ['Order now', '#order'] as Link
  },
  hero: {
    title: ['Hot in', '25 minutes'],
    pills: [
      { text: 'Free delivery', x: '-7%', y: '30%', r: -9 },
      { text: 'Or it’s on us', x: '74%', y: '-2%', r: 4 },
      { text: 'Open till 2am', x: '78%', y: '79%', r: -6 }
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
  ribbon: ['Hot in 25 minutes', 'Or it’s on us', 'Wood-fired since 2016', 'Slices from $4'],
  about: {
    label: 'About the kitchen',
    text: 'We’re a small pizzeria on Fulton Street with one wood-fired oven and a serious clock habit. The dough rests for 48 hours, a pie bakes in 90 seconds, and then somebody on a scooter gets it to your door while it’s still too hot to eat.',
    facts: [{ text: '48h dough', r: 5 }, { text: 'Wood-fired at 450°', r: -6 }, { text: '12 000 slices a month', r: 4 }]
  },
  conveyor: [
    { tile: 'var(--c-tomato)', image: 'img/pizza-margherita.webp', alt: 'Margherita pizza' },
    { tile: 'var(--c-ink)', ink: 'var(--c-yellow)', big: '450°', note: ['Oak and beech', 'One oven'] },
    { tile: 'var(--c-yellow)', image: 'img/courier.webp', art: true, alt: 'Courier on a red scooter' },
    { tile: 'var(--c-basil)', image: 'img/pizza-garden.webp', alt: 'Vegetable pizza' },
    { tile: 'var(--c-paper)', ink: 'var(--c-tomato)', big: '48h', note: ['Slow dough', 'Every day'] },
    { tile: 'var(--c-yellow)', image: 'img/pizza-diavola.webp', alt: 'Spicy salami pizza' },
    { tile: 'var(--c-tomato)', ink: 'var(--c-cream)', big: '25′', note: ['Door to door', 'Or it’s free'] },
    { tile: 'var(--c-sand)', image: 'img/pizza-funghi.webp', alt: 'Mushroom pizza' }
  ] as { tile: string; ink?: string; image?: string; alt?: string; art?: boolean; big?: string; note?: [string, string] }[],
  menu: {
    label: 'Today’s menu',
    title: ['Fresh out', 'the oven'],
    filters: ['All', 'Classic', 'Spicy', 'Veggie', 'Meat', 'New'],
    items: [
      { name: 'The Marg', desc: 'Tomato · Fior di latte · Basil', price: 14, tags: ['Classic', 'Veggie'], tile: 'var(--c-yellow)', image: 'img/pizza-margherita.webp' },
      { name: 'Double Pep', desc: 'Pepperoni twice · Mozzarella', price: 17, tags: ['Classic', 'Meat'], tile: 'var(--c-tomato)', image: 'img/pizza-pepperoni.webp' },
      { name: 'Hot Head', desc: 'Spicy salami · Chili · Olives', price: 18, tags: ['Spicy', 'Meat'], tile: 'var(--c-ink)', image: 'img/pizza-diavola.webp' },
      { name: 'Garden Party', desc: 'Peppers · Cherry tomato · Olives', price: 16, tags: ['Veggie'], tile: 'var(--c-basil)', image: 'img/pizza-garden.webp' },
      { name: 'Honey Bianca', desc: 'Four cheeses · Hot honey', price: 17, tags: ['Spicy', 'New'], tile: 'var(--c-sand)', image: 'img/pizza-cheese.webp' },
      { name: 'Fun Guy', desc: 'Mushrooms · Garlic cream · Thyme', price: 16, tags: ['Veggie', 'New'], tile: 'var(--c-yellow)', image: 'img/pizza-funghi.webp' }
    ] as MenuItem[],
    end: { title: ['Can’t pick?', 'Go half and half.'], pills: ['Any two pies', 'Same price'], cta: ['Order now', '#order'] as Link }
  },
  delivery: {
    label: 'How it works',
    title: ['Order to doorbell', 'in four moves'],
    minutes: 25,
    /* x: where the name sits on desktop; pad: its inset on phones (odd steps from the right) */
    steps: [
      { a: 'Pick', b: 'a pie', icon: 'slice', text: 'Choose a whole pie or a couple of slices. Takes about a minute.', status: 'Order’s in', x: '52%', pad: '7%' },
      { a: 'Bake', b: 'it hot', icon: 'flame', text: 'Into a 450° wood-fired oven and out again in 90 seconds.', status: 'In the oven', x: '13%', pad: '3%' },
      { a: 'Ride', b: 'it over', icon: 'helmet', text: 'Boxed, strapped on and out the door on a scooter.', status: 'On the road', x: '42%', pad: '14%' },
      { a: 'Ring', b: 'the bell', icon: 'bell', text: 'Hot pizza at your door. Cash or card, your call.', status: 'At your door', x: '18%', pad: '9%' }
    ] as { a: string; b: string; icon: StepIcon; text: string; status: string; x: string; pad: string }[],
    end: 'Ding dong'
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
    label: 'Frequently asked',
    title: ['Fair', 'questions'],
    items: [
      { q: 'What if it takes longer than 25 minutes?', a: 'Then it’s free. The clock starts when you pay and stops when we ring your bell.' },
      { q: 'Where do you deliver?', a: 'Downtown, Riverside, Old Mill, North Park and University. If you can see the river, we can probably reach you.' },
      { q: 'Can I order just one slice?', a: 'Yes. Slices start at $4 and the delivery minimum is $12. One slice at the counter counts as lunch.' },
      { q: 'How late are you open?', a: 'Every day from 11am to 2am. The last delivery order goes in at 1:30am.' },
      { q: 'Do you have vegan or gluten-free pizza?', a: 'Vegan cheese on any pie for $2. Gluten-free base for $3, baked in the same oven, so it isn’t safe for celiacs.' },
      { q: 'Can I pay the courier in cash?', a: 'Cash or card at the door, whichever you find first. Couriers carry change for a twenty.' }
    ]
  },
  order: {
    title: 'Ring ring.',
    pills: ['25 min or it’s free', 'Cash or card'],
    lead: 'Dinner is 25 minutes away. Tell us where the door is.',
    ticket: 'Order ticket',
    number: '№ 0025',
    submit: 'Send it over',
    note: 'Free delivery, $12 minimum.',
    doorSays: 'Pizza!'
  },
  footer: {
    say: ['Okay, that’s', 'enough pizza talk.'],
    cta: ['Order now', '#order'] as Link,
    contact: ['Call the kitchen', '(555) 025-0025', 'tel:+15550250025'],
    cols: [
      { title: 'Menu', links: [['Today’s menu', '#menu'], ['How it works', '#delivery'], ['Reviews', '#reviews'], ['Questions', '#faq']] as Link[] },
      { title: 'Hours', rows: [['Every day', '11am – 2am'], ['Last order', '1:30am']] },
      { title: 'Find us', rows: [['214 Fulton St'], ['hey@licious.example'], ['Instagram'], ['TikTok']] }
    ] as { title: string; links?: Link[]; rows?: string[][] }[],
    legal: ['© 2026 Licious Pizza Co.', 'Concept site. No pizza was ordered.'],
    brand: 'LICIOUS PIZZA'
  }
};

export const money = (n: number) => '$' + n;
export const pad2 = (n: number) => String(n).padStart(2, '0');
