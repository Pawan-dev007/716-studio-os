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

## Order of models
1. Squirrel (Biscuit and Gary share it, with different coats)
2. Rose
3. The 716 crew and Dave
4. The truck
5. The street: houses, trees, snow

## Squirrel
- `anatomy.py` skeleton, muscles, carved face, hands and feet. Real fox squirrel sizes.
- `sculpt.py` turns that into a mesh. `retopo.py` makes the clean quads.
- `groom.py` grows the coat: undercoat, banded guard hairs, tail, whiskers.
- `squirrel.py` eyes, claws, skin, fur materials. `look.py` look dev, stills and turntable. `clay.py` clay and wireframe.
- Sky light: "Snowy Park 01" from Poly Haven, CC0. Photos were used only to look at.
