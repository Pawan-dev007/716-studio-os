# How we build every model from now on

Each model has to pass its step before the next one starts. Nothing goes into an episode until step 7 is approved.

1. Reference. Collect real photos and real measurements.
2. Blockout. Skeleton and big shapes first. Check the silhouette from the side, front and back.
3. Sculpt. Muscle, fat, bone, then small parts: lids, nostrils, knuckles, claws. Judge it in plain clay, with no colour to hide behind.
4. Retopology. A clean mesh of four-sided faces that bends well when it moves.
5. Look dev. Materials, eyes, fur or hair, cloth, tested under a real sky (HDRI) and one key light.
6. Rig. Bones and skin weights, then extreme poses to find where it breaks.
7. Model sheet and turntable. This is what gets approved.
8. Only then: blocking, spline, polish, lighting, render, compositing, sound.

## Asset breakdown
Everything on screen is built to the squirrel's standard: real photos, real sizes, a clean mesh, layered materials, checked up close. The user asked for this for "each and everything" on 2026-12-27.

| Group | Models | Needed from |
|---|---|---|
| Animals | Biscuit; Gary (same body, different coat and scruffier ears); baby Biscuit | Episode 1; baby in 10 |
| People | Rose, Dave, three 716 crew; Annie, Frank in the photo | Episode 1; Annie in 11, Frank in 10 |
| Vehicles | Green and white 716 truck with a plow and salt spreader; parked neighborhood cars; city plow; loader | Episode 1; city plow in 4, loader in 5 |
| Places | Dave's house, Rose's house and porch, the houses along the street, back yard with patio, fire pit, wall and fence, corner store lot | Episode 1; store in 5 |
| Nature | The big oak with Biscuit's hole, street trees, shrubs, grass tips, leaves, snow in four states (thin, fresh, plowed, icy) | Episode 1 |
| Props | Acorn, bird feeder and seed, blow-up snowman, Christmas lights, ladder, lamp post, mailbox, shovels, snow blower, salt bags | Episode 1 |

Order: Biscuit and Gary, Rose, the crew and Dave, the truck, the two main houses, the oak and the snow, then the props. Each one gets a model sheet and a turntable.

## Squirrel
- `anatomy.py` skeleton, muscles, carved face, hands and feet. Real fox squirrel sizes.
- `sculpt.py` turns that into a mesh. `retopo.py` makes the clean quads.
- `groom.py` grows the coat: undercoat, banded guard hairs, tail, whiskers.
- `squirrel.py` eyes, claws, skin, fur materials. `look.py` look dev, stills and turntable. `clay.py` clay and wireframe.
- Sky light: "Snowy Park 01" from Poly Haven, CC0. Photos were used only to look at.
