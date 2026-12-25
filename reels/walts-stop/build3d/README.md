# 3D characters from the approved sheets

1. `cut.py` cuts each view out of the character sheets in `../design`.
2. `gen.py image out.npz 30` makes the shape with TripoSG (MIT license) on the CPU, about 4 minutes.
3. `dec.py out.npz mesh.ply 8` turns it into a mesh.
4. `paint.py` puts the approved art on the front of Walt's head and paints the sides and back.
5. `show.py mesh.ply art.png colours.npz out.png` adds hair and beard in Blender and renders four views.

6. `cut_back.py` and `paintbody.py walt` colour the body from the front and back views.
7. `rig.py walt` joins body and head, adds the skeleton and saves `walt.blend`. `pose.py` and `walk.py` are movement tests.

8. `paint_nina.py` does step 4 for Nina.
9. `close.py out.png 1080 1920 72` renders the closing shot of episode 1: hat, settled snow, falling snow and the street behind him. The street, hat and hair are built in the script. The sky is Poly Haven's `snowy_park_01` (CC0).

10. `shot5.py outprefix 576 1024 20 0 100` animates that shot (blink, glance, breathing, falling snow, the plow's beacon) and `shot5_sound.py voice.wav out.wav` makes its sound.
11. `cut_apose.py` cuts the arms-out drawing (`design/walt-apose.png`) for the new body.

12. New body from the arms-out drawing: `gen.py wa-front.png wa.npz 30`, `dec.py wa.npz wa.ply 8` (or start from `walt-apose.npz`), then `clean.py`, `paint_apose.py`, `inner.py`, `rig_apose.py`. That saves `walt2.blend`, with finger joints, gloves and the knit hat. `pose2.py walt2 rest walk dig` checks it. This replaces the older body from steps 5 to 7.
13. `actor.py` poses Walt from a few targets (hips, bend, hands on the shovel, planted feet). `yard.py` is the street, houses, snow and shovel in metres.
14. `shot3.py b out 576 1024 18 0 126` is the close shovel shot, `shot3.py a out 576 1024 20 0 62` the wide one.

The arms had to be cut free from the coat because the sheet shows them hanging down. A sheet with the arms held out will give a cleaner model.

`walt-head.npz` and `walt-body.npz` are the saved shapes, so step 2 doesn't need repeating. TripoSG's own background remover is non-commercial and isn't used. Paths at the top of the scripts point at the session's scratch folder.

## Episode 1, the other shots

15. `patch_coat.py`: closes small holes in the back hem of Walt's coat (keep a copy of `walt2.blend` as `walt2-holes.blend` first).
16. `coat.py`: takes the coat off the model and hangs it on a hook as cloth, saves `coat.blend`.
17. `shot1.py`: kitchen, coat and bus driver's cap, 106 frames into `s1/`.
18. `shot2.py`: front door, 128 frames into `s2/`.
19. `cityplow.py` is the orange city plow truck. `shot4.py` drives it past Walt, 104 frames into `s4/`.
20. `foley.py` holds the made-up sounds, `ep1_sound.py voice.mp3 ep1.wav` mixes the whole episode.
21. `node cards.js` makes the title, captions (`caps.json`) and end card, then `assemble.sh OUT` writes `OUT.mp4` and `OUT-no-captions.mp4`.

## Episode 2, "I'm good"

22. `truck716.py save` builds the green 716 pickup, `face.py` holds Walt's expressions, `nina.py` puts Nina behind the wheel.
23. `neckfix.py` closes the join between Walt's head and his coat (walt2.blend -> walt3.blend). Every episode from here on should use walt3.blend.
24. `ep2.py` is the shared street, ridge, camera and render settings. `e2s1.py a`/`b`, `e2s2.py`, `e2s3.py`, `e2s4.py`, `e2s5.py` are the shots.
25. `e2render.sh` renders all 620 frames in two queues at 12 samples. Run it again after a stop and it carries on.
26. `ep2_sound.py e2a.mp3 e2b.mp3 ep2.wav` mixes the sound. `vmix.py ep2_sound.py e2a.mp3 e2b.mp3 /dev/null` measures how far the voice sits above the rest.
27. `node cards.js "Episode 2: I'm good" caps2.json ov2`, then `assemble2.sh OUT`.
28. Snow on Walt's clothes: pass `W` and a frame number to `run()` in `ep2.py`. The snow is worked out once in that pose and then moves with the cloth. Pick a pose with his arms down. Without it, snow vanishes as he bends or straightens.
29. `e2patch.sh` and `e2s3b.sh` re-rendered shots 1a, 1b, 2 and 3b this way. `patch.py OLD PATCH OUT N` lays the re-rendered area over the finished frames (into `ep2z/`), which is where `assemble2.sh` reads 1a, 1b and 2.
