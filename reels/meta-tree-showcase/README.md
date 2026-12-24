# Meta Tree Service, desktop + mobile showcase

44 s, 1080x1920, 60 fps, with sound: `showcase.mp4`. Same format as the other reels: one fixed board, desktop on top, phone
below, both playing the same visit in step. Forest green, lime, the leaf shapes and Bricolage Grotesque come from the site itself.

The screens are the live site (metatreeservicesny.com), not a mock-up. `../showcase-kit/capture.js` runs it on a hand-cranked
clock and shoots every frame.

| Time | What both screens do |
|---|---|
| 0-1.7 | logo card, then a round wipe on the first beat |
| 1.7-6 | hero slides in, headline gets its underline |
| 6-10 | who they are |
| 10-17 | six service cards, turning dark green under the pointer |
| 17-22 | the petal diagram |
| 22-27 | tree care tips |
| 27-30 | the flower button |
| 30-37 | estimate form filled in |
| 37-41 | questions, two of them opened |
| 41-44 | footer, wipe back to the logo so it loops |

The estimate form is real, so it is filled with sample text and never sent: the script does not press its button, and the
capture blocks everything except page loads (GET requests). The chat bubble, analytics and small map are not loaded.

## Change it
- Timing, scroll stops and taps: `journey.js`. Words and look of the board: `board.html`. Music and effects: `sound.py`
  (original, written in code, nothing licensed).
- A new version of the site only needs a new capture: `../showcase-kit/make.sh /tmp/meta-tree-work`

Needs Node with Playwright, Python with numpy, and ffmpeg, and network access to `metatreeservicesny.com` and, for the form,
`api.leadconnectorhq.com`, `stcdn.leadconnectorhq.com` and `link.msgsndr.com`.
