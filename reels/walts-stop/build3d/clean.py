# clean.py : merges sliver triangles in the arms-out body, evens the surface a little, saves wa-f.ply
import bpy,bmesh,numpy as np; D='/tmp/claude-0/s/371896340450/scratchpad/tsg/'; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.wm.ply_import(filepath=D+'wa.ply'); o=bpy.context.object; b=bmesh.new(); b.from_mesh(o.data); L=lambda: np.percentile([e.calc_length() for e in b.edges],[0,1,50,99]).round(5)
print('before',len(b.verts),L()); bmesh.ops.holes_fill(b,edges=[e for e in b.edges if e.is_boundary],sides=0)
bmesh.ops.remove_doubles(b,verts=b.verts,dist=.0026); bmesh.ops.dissolve_degenerate(b,edges=b.edges,dist=.0012)
hand=lambda v: abs(v.co.x)>.42
for _ in range(3): bmesh.ops.smooth_vert(b,verts=[v for v in b.verts if not hand(v)],factor=.35,use_axis_x=True,use_axis_y=True,use_axis_z=True)
bmesh.ops.triangulate(b,faces=b.faces); bmesh.ops.recalc_face_normals(b,faces=b.faces); print('after',len(b.verts),L()); b.to_mesh(o.data); b.free(); bpy.ops.wm.ply_export(filepath=D+'wa-f.ply',export_normals=False,export_uv=False,ascii_format=False,forward_axis='Y',up_axis='Z')
