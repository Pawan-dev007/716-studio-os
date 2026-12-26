# There you are

Idea: a 716 Lawn Care fall cleanup ad in the style of the squirrel film. Seen through a squirrel's eyes, in a Buffalo front yard.
Hero: the lost acorn. Change: a yard buried in oak leaves becomes a clean green lawn, and the acorn turns up.
Look: the same Blender world as `reels/squirrel` (low gold sun from the front left, real leaves, fur, wide lens close to the ground). Orange and brown first, then green.
Shape: 1080x1920, 24 fps, 26.6 s. Voice: the squirrel, dry and unimpressed. Captions on, since most people watch with the sound off.

| Time | What we see | Camera | Voice | Sound |
|---|---|---|---|---|
| 0.0-3.4 | Paws run through deep leaves to an old oak. House behind. | squirrel height, bounding, slows at the tree | "I left an acorn by this tree." | leaf steps, wind, birds |
| 3.4-6.8 | Up the trunk. The crown is almost bare and the leaves are still coming down. | tilts up the bark | "Then the tree dropped every leaf it had." | wind, leaves landing |
| 6.8-10.8 | Paws dig. Leaves fly past. Bare, empty ground. They stop. Blink. | looks down, leans in, holds | "I dug for two days. Nothing." | nine scratches, then silence |
| 10.8-13.2 | Head comes up out of the leaves. The green 716 truck rolls up the drive and stops, two of the crew in the cab. | rises, follows the truck | "Then a green truck pulled in." | engine, tires, brake, doors |
| 13.2-15.8 | The crew of three walks over: rake, backpack blower, rolled tarp. | low, looking up at them, backs away | "Huh." | boots in leaves |
| 15.8-19.6 | From behind the oak: one blows, one rakes, one drags the full tarp to the truck. Green grass behind the leaves. Blink. | hidden by the trunk, leans out | "There's grass under here." | blower, rake, leaves rushing |
| 19.6-23.2 | Clean lawn in the sun. The acorn is right there. Paws pick it up. The crew stands by the loaded truck and one of them waves. | walks in low, looks up over the acorn | "And there you are." | birds, soft steps, click |
| 23.2-26.6 | End card: logo, Fall cleanup, (716) 466-9969, Request a free estimate. | last picture, out of focus | "Fall cleanup, by 716 Lawn Care." | warm chord |

The crew: three different people with real skin, hair and cloth, in the same dark green shirt and cap with the logo, jeans, boots and gloves. The one with the blower wears ear protection.
What a real crew does: blows and rakes the leaves into a pile, drags them to the truck on a tarp, takes them away. In fall the truck has no plow and no salt spreader.

How it is made: Blender by Python only. `crew716.py` builds the people (MakeHuman bodies, CC0 parts), `crewpose.py` moves them, `tools716.py` has the blower, rake and tarp, `yard716.py` the yard, `film.py` the seven shots, `full.sh` draws every frame, `sound716.py` the sound, `cards.js` and `finish716.py` the captions, end card and final file.
