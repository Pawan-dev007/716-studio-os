"""Clean quads for rigging: python retopo.py SCULPT.npz OUT.npz faces"""
import bpy, sys, time, numpy as np, squirrel
t = time.time(); z = np.load(sys.argv[1]); m = bpy.data.materials.new('m'); o = squirrel.link('b', squirrel.mesh('b', z['v'], z['f'], m)); bpy.context.view_layer.objects.active = o; o.select_set(True)
o.data.remesh_voxel_size = .0095; bpy.ops.object.voxel_remesh(); print('sealed', len(o.data.polygons), round(time.time() - t, 1), flush=True)
import bmesh
def bad(): b = bmesh.new(); b.from_mesh(o.data); e = [x for x in b.edges if not x.is_manifold]; v = [x for x in b.verts if not x.is_manifold]; vol = b.calc_volume(signed=True); r = [tuple(round(c, 2) for c in x.co) for x in v[:6]]; b.free(); return len(e), len(v), round(vol, 3), r
print('holes', bad())
for k in range(6):                      # open up any spot where two skins touch at one corner
    b = bmesh.new(); b.from_mesh(o.data); v = [x for x in b.verts if not x.is_manifold]
    if not v: b.free(); break
    fs = {f for x in v for f in x.link_faces}; bmesh.ops.delete(b, geom=list(fs), context='FACES'); bmesh.ops.delete(b, geom=[x for x in b.verts if not x.link_faces], context='VERTS'); bmesh.ops.holes_fill(b, edges=[e for e in b.edges if e.is_boundary], sides=0); bmesh.ops.triangulate(b, faces=[f for f in b.faces if len(f.verts) > 4]); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(o.data); b.free()
b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.recalc_face_normals(b, faces=b.faces); seen = set(); isl = []
for x in b.verts:
    if x in seen: continue
    st = [x]; seen.add(x); c = []
    while st: y = st.pop(); c.append(y); st += [w for e in y.link_edges if (w := e.other_vert(y)) not in seen and not seen.add(w)]
    isl.append(c)
isl.sort(key=len); print('pieces', [len(c) for c in isl][-5:]); bmesh.ops.delete(b, geom=[x for c in isl[:-1] for x in c], context='VERTS'); b.to_mesh(o.data); b.free(); print('after', bad(), flush=True)
from mathutils import Matrix
b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.triangulate(b, faces=b.faces); print('shortest edge', min(e.calc_length() for e in b.edges)); bmesh.ops.dissolve_degenerate(b, dist=.0012, edges=b.edges); b.to_mesh(o.data); b.free(); print('cleaned', bad())
o.data.transform(Matrix.Scale(20, 4)); print(bpy.ops.object.quadriflow_remesh(mode='FACES', target_faces=int(sys.argv[3]), use_preserve_sharp=False, use_preserve_boundary=False, use_mesh_symmetry=False, seed=1), round(time.time() - t, 1), flush=True); o.data.transform(Matrix.Scale(.05, 4))
q = squirrel.link('hi', squirrel.mesh('hi', z['v'], z['f'], m)); s = o.modifiers.new('s', 'SHRINKWRAP'); s.target = q; s.wrap_method = 'NEAREST_SURFACEPOINT'; bpy.ops.object.modifier_apply(modifier='s'); me = o.data; print('faces', len(me.polygons), 'quads', sum(len(p.vertices) == 4 for p in me.polygons)); v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); f = np.array([list(p.vertices) for p in me.polygons if len(p.vertices) == 4], np.int32); np.savez(sys.argv[2], v=v.reshape(-1, 3), f=f)
