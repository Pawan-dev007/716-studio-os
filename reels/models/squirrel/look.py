"""Look dev. python look.py SCULPT.npz COAT.npz OUT view samples width [sky]"""
import bpy, sys, math, numpy as np
from mathutils import Vector
import anatomy as A, squirrel
a = sys.argv; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; O, P = squirrel.build(a[1], a[2] if a[2] != '-' else None); squirrel.acorn((0, -.575, 1.185), (.10, -.35, .9), .64); view, spp, W = a[4], int(a[5]), int(a[6]); sky = a[7] if len(a) > 7 else 'snowy_park_01'; hc = P.head
V = dict(side=((-1, -.05, .10), (0, .42, 1.08), 3.0), front=((-.12, -1, .10), (0, .4, 1.10), 2.9), q3=((-.75, -.70, .16), (0, .42, 1.10), 3.05), back=((.55, .85, .2), (0, .5, 1.12), 3.), turn=((-1, 0, .16), (0, .50, 1.08), 3.05), face=((-.66, -.75, .10), tuple(hc + A.A(0, -.06, -.02)), 1.12), hand=((-.8, -.8, .3), tuple(P.wri * A.A(0, 1, 1) + P.hand * .1), .75))
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; t = w.node_tree; e = t.nodes.new('ShaderNodeTexEnvironment'); e.image = bpy.data.images.load(f'/tmp/claude-0/s/371896340450/scratchpad/sq/hdr/{sky}.hdr'); mp = t.nodes.new('ShaderNodeMapping'); tc = t.nodes.new('ShaderNodeTexCoord'); t.links.new(tc.outputs['Generated'], mp.inputs[0]); t.links.new(mp.outputs[0], e.inputs[0]); t.links.new(e.outputs[0], t.nodes['Background'].inputs[0]); mp.inputs['Rotation'].default_value[2] = float(a[8]) if len(a) > 8 else 0.
t.nodes['Background'].inputs[1].default_value = .75
def light(loc, en, size, col): l = bpy.data.lights.new('l', 'AREA'); l.energy = en; l.size = size; l.color = col; q = bpy.data.objects.new('l', l); sc.collection.objects.link(q); q.location = loc; q.rotation_euler = (Vector((0, .2, 1.2)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
light((-3.2, -5.2, 4.6), 360, 1.7, (1, .90, .78)); light((3.5, 4.5, 4.5), 420, 1.2, (1, .93, .85))
gm = squirrel.N('floor'); no = gm.n('TexNoise', Scale=3., Detail=8.).outputs[0]; gm.out(gm.n('BsdfPrincipled', Base_Color=(.72, .74, .78, 1), Roughness=.6, Subsurface_Weight=.4, Subsurface_Radius=(.1, .13, .2), Normal=gm.n('Bump', Strength=.6, Distance=.02, Height=gm.math('ADD', no, gm.n('TexNoise', Scale=60., Detail=6.).outputs[0])).outputs[0])); 
from scipy.ndimage import gaussian_filter as gf
g = np.random.default_rng(4); n = 700; half = 3.2; x = np.linspace(-half, half, n); X, Y = np.meshgrid(x, x, indexing='ij'); H = .16 * gf(g.normal(0, 1, (n, n)), 60) * 60 + .010 * gf(g.normal(0, 1, (n, n)), 5) * 5 + .0035 * gf(g.normal(0, 1, (n, n)), 1.2) * 1.5
press = np.zeros_like(H)
for cx, cy, r, d in [(0, .42, .42, .07), (.33, .12, .11, .006), (-.33, .12, .11, .006), (.345, -.08, .11, .016), (-.345, -.08, .11, .016), (.36, -.32, .15, .022), (-.36, -.32, .15, .022), (0, 1.0, .25, .05)]: q = np.hypot(X - cx, Y - cy) / r; press += d * (np.exp(-q ** 4) - .35 * np.exp(-((q - 1.25) / .28) ** 2))
H = H * np.clip(np.hypot(X, Y - .3) / 1.6, .12, 1) - np.minimum(press, .075) + .035; i, j = np.meshgrid(np.arange(n - 1), np.arange(n - 1), indexing='ij'); F = np.stack([i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1], -1).reshape(-1, 4); me = squirrel.mesh('snow', np.stack([X, Y, H], -1).reshape(-1, 3), F, gm.m); squirrel.link('snow', me); bpy.ops.mesh.primitive_plane_add(size=80, location=(0, 0, -.12)); bpy.context.object.data.materials.append(gm.m)
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; d, at, sz = V[view]; d = Vector(d).normalized(); at = Vector(at); cam.data.lens = 85; cam.data.sensor_fit = 'VERTICAL'; cam.data.sensor_height = 24; dist = sz * 85 / 24; cam.location = at + d * dist; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); cam.data.dof.use_dof = True; cam.data.dof.focus_distance = dist - (.15 if view == 'face' else .3); cam.data.dof.aperture_fstop = .9 if view != 'face' else .7
r = sc.render; r.engine = 'CYCLES'; c = sc.cycles; c.samples = spp; c.use_adaptive_sampling = True; c.adaptive_threshold = .02; c.use_denoising = True; c.max_bounces = 10; c.transmission_bounces = 8; c.transparent_max_bounces = 16; c.caustics_reflective = c.caustics_refractive = False; sc.cycles_curves.shape = 'RIBBONS'; sc.cycles_curves.subdivisions = 2; r.resolution_x, r.resolution_y = W, int(W * 1.15); sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; r.filepath = a[3]
if view == 'turn':
    import os; k, m_ = (int(q) for q in a[9].split('/')); r.use_persistent_data = True; os.makedirs(a[3], exist_ok=True); N_ = 96; cam.data.dof.use_dof = False; c.max_bounces = 6; c.adaptive_threshold = .05
    for f in range(k, N_, m_):
        p = f'{a[3]}/{f:04d}.png'
        if os.path.exists(p): continue
        q = -2.35 + 2 * math.pi * f / N_; d = Vector((math.cos(q), math.sin(q), .16)).normalized(); cam.location = at + d * dist; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); r.filepath = p; bpy.ops.render.render(write_still=True)
else: bpy.ops.render.render(write_still=True)
