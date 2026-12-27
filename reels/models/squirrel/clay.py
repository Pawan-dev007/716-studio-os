"""Clay view of the sculpt. python clay.py IN.npz OUT.png view [view ...]   views: side front back q3 face faceside hand foot"""
import bpy, sys, math, numpy as np
from mathutils import Vector
import anatomy as A
z = np.load(sys.argv[1]); P = A.sit(); hc = P.head; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
me = bpy.data.meshes.new('b'); me.from_pydata([], [], []); v, f = z['v'], z['f']; me.vertices.add(len(v)); me.vertices.foreach_set('co', v.ravel()); me.loops.add(f.size); me.loops.foreach_set('vertex_index', f.ravel()); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start', np.arange(0, f.size, f.shape[1])); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth', np.ones(len(f), bool))
o = bpy.data.objects.new('b', me); sc.collection.objects.link(o)
def mat(n, c, r, **k):
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = r
    for q, w in k.items(): b.inputs[q.replace('_', ' ')].default_value = w
    return m
me.materials.append(mat('clay', (.42, .30, .23), .55))
if 'quad' in sys.argv[1]:
    me.materials.append(mat('wire', (.03, .03, .035), .6)); w_ = o.modifiers.new('w', 'WIREFRAME'); w_.thickness = .0032; w_.use_replace = False; w_.material_offset = 1; w_.use_even_offset = False; w_.offset = 0
for s in (-1, 1):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=A.EYER * A.HS, location=A.eye_world(P, s)); bpy.ops.object.shade_smooth(); bpy.context.object.data.materials.append(mat('eye', (.01, .006, .004), .03, Coat_Weight=1.))
def light(loc, e, size, col=(1, 1, 1)): l = bpy.data.lights.new('l', 'AREA'); l.energy = e; l.size = size; l.color = col; q = bpy.data.objects.new('l', l); sc.collection.objects.link(q); q.location = loc; q.rotation_euler = (Vector((0, 0, 1.)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
light((-4, -4, 5), 330, 2.); light((5, -2, 2.5), 60, 4, (.8, .9, 1)); light((2, 5, 4), 260, 2, (1, .9, .8))
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.16, .17, .19, 1)
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'
q = paw = A.paws(P); hd = P.wri + P.hand * .15; ft = P.toe
V = dict(side=((-1, 0, .06), (0, .42, 1.06), 2.5), front=((0, -1, .06), (0, .4, 1.06), 2.5), back=((0, 1, .1), (0, .4, 1.06), 2.5), q3=((-.75, -.70, .16), (0, .28, 1.12), 2.6), face=((-.62, -.78, .06), hc + A.A(0, -.07, 0), .82), faceside=((-1, 0, .0), hc + A.A(0, -.05, 0), .95), facefront=(tuple(P.look * [1, 1, .6]), hc, .95), hand=((.9, -.8, .5), hd, .62), foot=((.8, -.6, .8), ft, .75))
sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.use_denoising = True; sc.render.resolution_x, sc.render.resolution_y = 760, 874; sc.view_settings.view_transform = 'AgX'; sc.render.use_persistent_data = True; ims = []
for n in sys.argv[3:]:
    d, at, sz = V[n]; d = Vector(d).normalized(); at = Vector(at); cam.location = at + d * 6; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); cam.data.ortho_scale = sz; sc.render.filepath = sys.argv[2] + '.' + n + '.png'; bpy.ops.render.render(write_still=True); ims.append(sc.render.filepath)
import subprocess; subprocess.run([sys.prefix and '/usr/bin/ffmpeg' if False else 'ffmpeg', '-nostdin', '-v', 'error', '-y'] + sum([['-i', i] for i in ims], []) + ['-filter_complex', ''.join(f'[{i}]' for i in range(len(ims))) + (f'hstack={len(ims)}' if len(ims) > 1 else 'null'), sys.argv[2]])
