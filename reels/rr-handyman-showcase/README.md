# RR Handyman Service, desktop + mobile showcase

44 s, 1080x1920, 60 fps, with sound: `showcase.mp4`. Same format as the Luscious Pizza reel: one fixed board, desktop on
top, phone below, both playing the same visit in step. Lime, dark teal and Geist come from the site itself.

The screens are the live preview page, not a mock-up. `../showcase-kit/capture.js` runs it on a hand-cranked clock and shoots
every frame, so the 3D hero, card stack, gallery, questions, form and falling tags are all the page's own motion.

| Time | What both screens do |
|---|---|
| 0-2 | logo card, then the page's own curtain lifts |
| 2-7 | 3D photo tunnel, then the intro lines slide in |
| 7-11 | intro photo, services heading |
| 11-20 | service cards fold over one another |
| 20-25 | gallery slides sideways |
| 25-31 | questions, two of them opened |
| 31-37 | request form filled in |
| 37-41 | service tags fall and bounce |
| 41-44 | footer, wipe back to the logo so it loops |

The contact form is real, so it is filled with sample text and never sent: the script does not press Submit, and the capture
blocks everything except page loads (GET requests).

## Change it
- Timing, scroll stops and taps: `journey.js`. Words and look of the board: `board.html`. Music and effects: `sound.py`
  (original, written in code, nothing licensed).
- A new version of the site only needs a new capture: `../showcase-kit/make.sh /tmp/handyman-work`

Needs Node with Playwright, Python with numpy, and ffmpeg, and network access to `storage.googleapis.com`, `api.webild.io` and
`img.b2bpic.net` (the page's photos).
