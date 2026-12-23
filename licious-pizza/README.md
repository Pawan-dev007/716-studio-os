# Licious Pizza

One-page site for Licious Pizza. Vite, React, TypeScript, GSAP (ScrollTrigger) and Lenis.

```bash
npm install
npm run dev      # http://localhost:5613
npm run build    # type check + production build in dist/
npm run lint
```

- All copy, prices, hours, contacts, reviews and FAQs are in `src/content.ts`.
- Colours and type sizes are in `src/styles/base.css`.
- The order form is a front-end demo: nothing is sent anywhere.
- Fonts are self-hosted under the OFL (licences in `public/fonts`).
- Reviews are switched off until there are real ones: fill `reviews` in `src/content.ts`.
- The "Demo site" label is `demo` in the same file.

## Publishing

GitHub Pages serves the repository's `/docs` folder, which holds the built site. After a change:

```bash
npm run pages    # builds and copies dist/ to ../docs
```

Then commit and push.
