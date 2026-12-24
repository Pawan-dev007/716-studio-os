# TMP Landscaping, desktop + mobile showcase

44 s, 1080x1920, 60 fps, with sound: `showcase.mp4`. Same format as the other reels: one fixed board, desktop on top, phone
below, both playing the same visit in step. The blue sky, the flowers and the lawn follow the site's own hero video and logo;
Figtree and Playfair Display italic are the site's fonts.

The screens are the live site (tmplandscapingny.com), not a mock-up. `../showcase-kit/capture.js` runs it on a hand-cranked
clock and shoots every frame, the hero video included.

| Time | What both screens do |
|---|---|
| 0-1.7 | logo card, then a round wipe on the first beat |
| 1.7-4.4 | hero: flowers in the wind, headline arrives |
| 4.4-8 | "Your yard is more than empty space" |
| 8-15 | 19 service cards: scroll moves them sideways on desktop, a finger does on the phone |
| 15-21 | how it works, step by step |
| 21-26 | seasonal care, spring to snow |
| 26-31 | project gallery |
| 31-34.6 | numbers count up |
| 34.6-40.6 | estimate form filled in |
| 40.6-44 | last call, wipe back to the logo so it loops |

The estimate form is real, so it is filled with sample text and never sent: the script does not press its button, and the
capture blocks everything except page loads (GET requests).

One thing is held in place for the video: on phones the page starts out 15 px too wide, which cuts off the call bar, so
`journey.js` clips the page to the phone's width. Everything else is shown as it is.

## Change it
- Timing, scroll stops, swipes and taps: `journey.js`. Words and look of the board: `board.html`. Music and effects:
  `sound.py` (original, written in code, nothing licensed).
- A new version of the site only needs a new capture: `../showcase-kit/make.sh /tmp/tmp-landscaping-work`

Needs Node with Playwright, Python with numpy, and ffmpeg, and network access to `tmplandscapingny.com` and, for the form,
`api.leadconnectorhq.com`, `stcdn.leadconnectorhq.com` and `link.msgsndr.com`.
