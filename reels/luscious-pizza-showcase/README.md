# Luscious Pizza, desktop + mobile showcase

44 s, 1080x1920, 60 fps, with sound: `showcase.mp4`. The layout follows the reference reel (one fixed board, desktop on
top, phone below, both playing the same visit in step), in the shop's own colours, lettering and art.

The screens are the real page (`docs/`), not a mock-up. `../showcase-kit/capture.js` runs it on a hand-cranked clock and shoots every
frame, so all of its own scroll motion, hovers, filters, box and order form are live.

| Time | What both screens do |
|---|---|
| 0-1.7 | logo card, then a round wipe on the first beat |
| 1.7-6.6 | hero lands, pizza rolls away with the scroll |
| 6.6-10.6 | the shop's story inks in letter by letter |
| 10.8-18.8 | food tiles, menu cards, veg filter |
| 18.8-24.9 | three prices tapped, the box adds up to ₹1,400 |
| 24.9-30.6 | the courier draws the line through the four steps |
| 30.6-33.6 | shop photos and address |
| 33.6-40.6 | order form filled in, door opens, list ready |
| 40.6-44 | footer sign springs up, wipe back to the logo so it loops |

## Change it
- Timing, scroll stops and taps: `journey.js`. Words and look of the board: `board.html`. Music and effects: `sound.py`
  (original, written in code, nothing licensed).
- A new version of the site only needs a new capture.

```
git worktree add /tmp/site origin/claude/vigilant-franklin-6h85wu && (cd /tmp/site && python3 -m http.server 8123 &)
../showcase-kit/make.sh /tmp/showcase-work
```
Needs Node with Playwright, Python with numpy, and ffmpeg.
