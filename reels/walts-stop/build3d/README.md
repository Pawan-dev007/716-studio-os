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

The arms had to be cut free from the coat because the sheet shows them hanging down. A sheet with the arms held out will give a cleaner model.

`walt-head.npz` and `walt-body.npz` are the saved shapes, so step 2 doesn't need repeating. TripoSG's own background remover is non-commercial and isn't used. Paths at the top of the scripts point at the session's scratch folder.
