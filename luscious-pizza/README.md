# Luscious Pizza

One-page site for Luscious Pizza in Titabor, Assam. Vite, React, TypeScript, GSAP (ScrollTrigger) and Lenis.

```
npm install
npm run dev      # work on it
npm run lint
npm run build    # type-check and build into dist/
npm run pages    # build and copy into ../docs for GitHub Pages
```

Every word, price and phone number is in `src/content.ts`.

## Where the content comes from

- **Menu and prices:** the shop's printed menu board (from a photo). "Per Peri" on the board is written "Peri Peri" here.
- **Photos:** the shop's Google profile. They are cropped so no customer's face is in them. Get the shop's permission before going live, as customers may have taken some of them.
- **Lettering and badge** (`src/components/Brand.tsx`): traced and redrawn from photos of the shop sign. Replace them with the original logo file when there is one.
- **Phone:** from the shop's Facebook page. **Address:** from Justdial. Neither has been confirmed by the shop.
- **Hero pizza, scooter and door:** template illustrations, recoloured to the sign's red.

## Before it goes live

1. Confirm the phone number, address and prices with the shop.
2. Add the opening hours. Online listings disagree, so the site asks people to call.
3. Set `demo` to `null` in `src/content.ts` to remove the Preview label.

Ordering is by phone: the page builds a list to read out and sends nothing. Reviews stay hidden until real ones are added to `reviews.items`.

## Brand

Red `#D0142B` (from the sign), yellow `#FFC93C`, menu gold `#F5A623`, green `#1E8E4E`, cream `#FFF4DA`, ink `#23120B`. Headings are set in Caprasimo, the closest free font to the sign; text is Geist; the Assamese name is Noto Serif Bengali. All three are under the OFL, with licences in `public/fonts`.
