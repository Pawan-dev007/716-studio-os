---
name: launch-video
description: Make a premium product launch film (10/20/30 s, 16:9 or vertical 9:16) in the user's house style - code-authored UI motion in HyperFrames + GSAP on a 126 BPM beat grid, fictional-but-believable product UI (prompt bars, cursor clicks, streaming answers, build views, dashboards), Base44 / Gemini / Lovable-grade restraint, cue-driven sound mix mastered to -14 LUFS. Use when the user asks for a launch video, product launch film, launch teaser, app/feature announcement video, "Gemini/Lovable/Base44-style" promo, or UI animation spot for a product. Also makes 716 Lawn Care promo films (offers, plans, services). Not for talking-head reels or AI-generated video.
---

# Launch video

A launch film is a 10–30 s piece of **UI motion authored in code**, not AI video. It shows a product *working*: someone asks for something, the product does it, the result is good, and the brand locks up.

The quality bar is two finished films. Their source code is in `references/examples/` and `references/example-storyboards-20s.md`. Read one example's `fNN.js` before you write your first timeline.

## 0 · Brief (ask only what you can't infer)
- **Product:** what it is, who it's for, and the one thing it does best. Get the real name and URL if it is the user's product. Otherwise invent an original fictional brand and mark, and never use a real company's logo or glyph.
- **Length:** 10 s (21 beats), 20 s (42 beats) or 30 s (63 beats) at 126 BPM, where one beat = 0.476 s. The default is 20 s.
- **Theme:** pick one; `references/reference-language.md` describes each.
  - `t-clean`: Base44 warm off-white.
  - `t-omni`: Gemini Omni white.
  - `t-cosmic`: Gemini 3 deep navy.
  - `t-glow`: Lovable charcoal with a horizon arc.
- **The hero prompt:** one specific, human request the product fulfils. Example: "Build a booking site for my ceramics studio, warm and earthy." Specific beats generic.
- **The proof:** one number or result worth a count-up, such as a benchmark, time saved or users.
- **The line:** the closing statement, 2–5 words. One word may be in Instrument Serif italic.

Write `BRIEF.md` in the project folder with all of the above.

## 1 · Storyboard on the beat grid
Write `STORYBOARD.md` as a table of **beat ranges → what happens**. Use the classic launch arc and scale it to the length:

| share | block | what it does |
|---|---|---|
| ~10% | **Open** | Brand atmosphere: a streak, horizon or particle field; the mark forms; or a one-word kinetic hook |
| ~15% | **Ask** | The prompt bar types the hero prompt, chips pop, the cursor clicks Send (ripple) |
| ~30% | **Work** | The product visibly working: streaming steps with checks, a preview assembling, code lines, a split view |
| ~20% | **Range** | 2–4 fast feature beats (edit with words, recolour, mobile FLIP, publish, toast), one per 1–2 beats |
| ~10% | **Proof** | Count-up number, chart scrub, benchmark bars or a "built with" fan of results |
| ~15% | **Close** | The statement line blur-reveals, then the lockup (mark + wordmark + URL), with a slow push to the end |

Cut on beats or half-beats. Mark the **drop** (the first big reveal, usually beat 8–12 of 42); the music beat hits there.

## 2 · Scaffold
```bash
.claude/skills/launch-video/scripts/new_launch.sh <project-dir> <name> <clean|omni|cosmic|glow> <10|20|30> [wide|tall]
```
`wide` is 1920x1080 (default); `tall` is 1080x1920 for Reels, TikTok and Shorts. Paths are from the repo root.

This copies `template/`:
- `index.html`: root and grain layer
- `assets/base.css`: 4 themes plus components (`.card .media .pill .chip .btn .prompt .win .phone .tg .cursor .toast .wave .code .horizon .beam .iris .shimmer .glow`)
- `assets/gsap.min.js`: GSAP 3.14.2, bundled so no CDN is needed
- `assets/kit2.js`: seek-safe GSAP helpers
- fonts: Geist, Plus Jakarta Sans, Geist Mono and Instrument Serif, all embedded
- `film.css` / `film.js` stubs and `cues.json`

Put images in `assets/img/`. Use the user's own renders, Soul/Midjourney stills or public-domain art, framed as content (cards, covers, prints), never as muddy backgrounds.

**KIT helpers** (all take `tl` and an absolute time `t`):
- `T(n)`: time of beat n; `rng(seed)`
- text: `type`, `stream`, `blurReveal`, `scramble`, `shimmer`, `count`, `blink`, `codeLines`
- cursor: `cursorPath(tl,cur,[[x,y,t],…])` (cursor tip = element top-left), `click`, `press`, `ripple`
- UI: `toast`, `progress`, `waveform`
- canvas: `particles(canvas,{mode:'stars'|'warp'|'sphere'|'swirl'|'rise'})` + `bindCanvas`
- `grain`

## 3 · Look rules (non-negotiable)
1. **Clean and premium; restraint wins.**
   - Product UI at believable scale: body 22–34 px, headings 56–128 px, weight 500.
   - Hero words appear only on one-word kinetic beats (≤ 200 px, weight 500), never heavy, condensed or black.
   - No full-frame colour blocks except a deliberate flash of 0.5 s or less.
2. **One theme per film, one sans family.** Instrument Serif italic is reserved for one key word (the brand's idea word).
3. **Copy:** short, real and specific, with fictional people and venues. No lorem ipsum, and no "Feature 1".
4. **Density:** every 1–2 beats something UI-real happens: typing, streaming, a click with ripple, a toggle, chips, a counter, progress, a toast, check-offs, a drag with snap guides, a FLIP morph, tabs, a slider, a marquee, a waveform. Something is always moving (camera drift, parallax, particles). Never hold still for more than 0.4 s, except the lockup, which keeps a slow push.
5. **Motion craft:**
   - Entrances: `expo.out` 0.35–0.6 s, blur→sharp or a y offset.
   - Moves: `power3.inOut`.
   - Pops: `back.out(1.6–2.4)`, sparingly.
   - Stagger 0.03–0.08 s.
   - Transitions: blur-zoom push, collapse-to-dot, iris bloom, whip pan (x move + horizontal blur), FLIP morph from one UI to the next, or a match cut on shape.
6. **Energy level.** Ask or infer: *calm* (Paper-style, one idea per 2–4 beats, slow pushes) or *dynamic* (the user has asked for "more dynamic").
   - Dynamic means a cut every 1–2 beats and one-word slams every half beat (≤ 0.2 s entrances so they never overlap).
   - It also means a 3D tilted wall of cards scrolling in parallax (perspective parent; `rotationX` ~34, `rotationZ` ~−16 set by GSAP; columns at different speeds).
   - Use whip pans in and out of every section, cards bursting from a dot into a 3D fan (`rotationY` ±16), a pink/accent dot that collapses one scene and seeds the next, and a half-beat full-bleed montage.
7. **Real brands (spec pieces).** Use the product name and voice, but draw an original stand-in mark, never their logo. Fill "content" with the user's own work, never other people's shots or screenshots, and invent no company statistics. Say it is a spec piece.

## 4 · Technical contract (HyperFrames 0.8.152)
- **Root:** `#root` carries `data-composition-id="main" data-start="0" data-duration="<len>" data-width="1920" data-height="1080"` and the theme class.
- **Scenes:** each scene is `<section class="scene clip" data-start data-duration data-track-index="1">`. The grain layer is on track 9.
- **Timeline:** goes in `assets/film.js` as `window.buildMain = () => { const tl = gsap.timeline({paused:true}); …; return tl; }`, registered inline at the end of `index.html` (already in the template).
- **Determinism:** `KIT.rng` only. No `Math.random`, `Date` or network. Canvases are `width=1920 height=1080`, absolute inset 0.
- **Lint traps:**
  - Never set a CSS `transform` on an element GSAP also transforms; use `fromTo`.
  - Never tween `visibility`, `display` or `autoAlpha` on a `.clip`.
  - Add no `<audio>`; the sound is mixed afterwards.
- **Layout:**
  - Compute cursor targets from your own CSS numbers (absolute layout). Never read the DOM at build time.
  - Single-line labels get `white-space:nowrap` and wide-enough boxes.

## 5 · Check loop (at least 2 passes)
```bash
cd <project-dir>
export PRODUCER_BROWSER_GPU_MODE=hardware
npx --yes hyperframes@0.8.152 check .
npx --yes hyperframes@0.8.152 snapshot . --at 0.5,1.5,2.5,…   # 12–16 times across the film
```
- **Check:** `check` must report **0 errors**. These warnings are acceptable:
  - `nested_structure_needs_subcomposition`, `timeline_track_too_dense`, `duplicate_media_discovery_risk`
  - contrast or overlap warnings during an entrance, or on intentionally stacked cards
- **Snapshots:** **read the contact sheets** and fix anything off-centre, overlapping, clipped, empty, cheap-looking or static. Judge against the reference films, not against "it renders".

## 6 · Sound cues → mix
Write `cues.json`:
```json
{"drop": 4.76, "stop": null, "cues": [{"t": 1.23, "s": "click", "g": -6}, ...]}
```
- **Cue types:** `whoosh whoosh_fast whoosh_airy whoosh_heavy passby pop click click_soft key typing_start typing_end ping chime sparkle impact impact_soft riser_peak glitch notification swipe scrape clang`.
- **Where cues go:**
  - a whoosh on every scene cut
  - a click on every button press
  - pops on chip or tile groups (grouped, not 30 pops)
  - a ping or chime on successes
  - `typing_start`/`typing_end` around typing
  - `riser_peak` + `impact` into the big reveal and the lockup
- **Count:** aim for 25–60 cues. Each `t` is the exact frame of the event.

## 7 · Ship
```bash
.claude/skills/launch-video/scripts/ship.sh <project-dir> <bright|dark|warm|pulse|airy> [out.mp4]
```
This runs `check`, then renders at 60 fps (`-q looks`) to `renders/silent.mp4`. It then mixes with `scripts/sound/mix.py`:
- an Apple Loops Electro House bed at 126 BPM: a low-passed intro, the full beat and bass at the drop, a topper 16 beats later, and an optional hard stop
- without Apple Loops (Linux, cloud), the same four stems synthesised in code by `scripts/sound/beds.py`, also licence-free
- the mapped UI SFX (made in code by `scripts/sound/make_sfx.py`, so there is nothing to license), with sub accents on cuts
- mastering to −14 LUFS / −1.5 dBTP, then a mux onto the video

Bed moods: `bright` (cosmic/product), `dark` (glow/dev tools), `warm` (clean/lifestyle), `pulse` (fintech), `airy` (calm close). Rendering takes a few minutes, so run `ship.sh` in the background; `WORKERS=4` splits the frames across four browsers (safe when every frame depends only on its time).

Deliver the mp4 and one contact sheet. Say what each beat block shows and name any weak spots honestly.

## Pitfalls seen before
- **Poster-loud type** or full-frame colour blocks make it cheap. Small, real UI at product scale makes it premium.
- **Mixing real footage with rough mockups** looks sloppy, so check every frame.
- **Static holds:** a frame held still reads as broken.
- **Generic sound:** the same click everywhere is annoying. Vary takes and gains, and tie every sound to a visible event.
- **Never show Midjourney or other tool UIs** in a film unless asked; redact account names.
- **Empty frames from a container:** a wrapper `div` that GSAP transforms becomes the containing block for its absolute children. If the wrapper is static with zero height, everything inside renders at zero size. Give every tweened wrapper `position:absolute; inset:0`.
- **Elements that won't hide:** if an entrance tween is longer than the gap before the hide tween, the entrance wins and the element stays visible. Keep entrances shorter than the slot. Write hides and stepped moves as `fromTo(..., {immediateRender:false})` rather than `.to`.
- **Intentional floating windows** (a terminal or code panel over the app) trigger layout "errors". Accept them only when the overlap is the design, and say so.

## 716 Lawn Care films
Worked example: `reels/one-crew-all-year/` (20 s, tall). Read its `film.js` and `assets/yard.js` first.
Second example, single service: `reels/put-the-shovel-down/` (snow plowing). `assets/snow.js` has full-screen snow, a branded plow truck and flakes that stay off the text; its `yard.js` is the property in winter, storm by storm.
Series: `reels/shovel-retired/` ("Shovel, retired", eight 12 s episodes with a recurring cast, covers, tip posts, captions and a content calendar). For more episodes, read its `BRIEF.md` and add to `assets/episodes.js`; don't start a new project.
**3D is the default look now.** The owner did not like the flat 2D series and asked for films made in Blender only. Use `reels/snow-day-3d/` (its `BRIEF.md` explains the kit): Walt, the shovel, the truck and the street are ready to reuse. Preview small first (`--pct 20 --step 2`), then `render.sh`, then `finish.sh`.
- **Shape:** `tall`. Keep anything important between y 200 and y 1600; the apps' buttons cover the rest.
- **Palette:** `t-clean` recoloured in `film.css`: green `#0d2410`, orange `#d4721a`, yellow `#f5c820`, on warm off-white.
- **Contact:** (716) 466-9969, 716lawncare.com. Logo: `reels/one-crew-all-year/assets/img/logo.png`.
- **See-through canvases over text** trip the check's `text_occluded`. Look at the frames first; if the text reads, add `data-layout-allow-occlusion` to those text elements.
- **The product is a service**, so the UI shows the job: reminders, a search bar, a map of the property, the plan card. `yard.js` draws a property that changes with the season and can be reused for single-service films.
- **Claims:** use only offers and services 716 has published. Check that an offer is still running. Label weather or property screens so they can't be read as a real forecast or a real job. No invented ratings, response times, prices or customer counts, and no customer names or addresses.

## Music from Epidemic Sound
For a music bed or a track to cut to, prefer the `epidemic-music` skill (Epidemic Sound API: search by mood, genre or BPM, MP3 and stems, real beat timestamps via `es_music.py beats`). It needs the user's own API key; if none is set up, ask them. Free API keys are prototype-only, so check the licence before delivery.
