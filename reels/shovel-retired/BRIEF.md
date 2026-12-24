# Shovel, retired (January 2027, Instagram and Facebook)
716 Lawn Care plows the driveway now, so the orange snow shovel from "Put the shovel down" has retired. Each episode is one day of his retirement, and the day number is the date it goes out.

- **Shape:** 1080x1920, 12 s (Day 22 is 14 s), 60 fps. Story, then the same end card every time.
- **Cast:** the shovel (deadpan, no arms, no voice), the neighbor's blue shovel, the rake, the mower.
- **Tone:** dry. He never sells. The end card does.
- **Rhythm:** episodes Tuesday and Friday, tips Monday, real job footage Thursday. Dates and captions are in `posts.json`.
- **Honesty:** plowing, spring and fall cleanups, mowing and free estimates are services 716 advertises. No prices, response times, ratings or customer claims in the episodes. The likes and comments on Day 12 come from garage tools.

## Files
- `assets/set.js` the garage, the cast, the props. `assets/episodes.js` the eight stories. `assets/engine.js` titles, end card, covers.
- `WORKERS=4 ./build.sh 5` checks, renders and mixes episode 5 into `out/`. `./tips.sh` exports the four tip posts.
- `page/make.sh` builds the content calendar from `posts.json` and `out/`.
- Preview in a browser: `index.html?ep=5`, or `index.html?ep=5&cover=1` for the cover.

## Adding an episode
Add an entry to `EPISODES`: `day`, `title`, `next`, `caps` (captions with beats), `draw(g, b, t)`, `cover(g)`, `cues`, `bed`, `drop`. Keep the story inside y 200-1600 and finish by beat 19.
