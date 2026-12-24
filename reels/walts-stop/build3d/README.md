# 3D characters from the approved sheets

1. `cut.py` cuts each view out of the character sheets in `../design`.
2. `gen.py image out.npz 30` makes the shape with TripoSG (MIT license) on the CPU, about 4 minutes.
3. `dec.py out.npz mesh.ply 8` turns it into a mesh.
4. `paint.py` puts the approved art on the front of Walt's head and paints the sides and back.
5. `show.py mesh.ply art.png colours.npz out.png` adds hair and beard in Blender and renders four views.

`walt-head.npz` is Walt's saved head shape, so step 2 doesn't need repeating. TripoSG's own background remover is non-commercial and isn't used. Paths at the top of the scripts point at the session's scratch folder.
