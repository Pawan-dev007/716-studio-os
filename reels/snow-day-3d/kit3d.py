"""Small modelling kit on top of Blender's Python API: materials, rounded shapes, tubes, blobs, keyframing."""
import bpy, bmesh, math, random, os
from mathutils import Vector, Matrix, Euler, noise
HERE = os.path.dirname(os.path.abspath(__file__)); V = Vector; PI = math.pi; rad = math.radians
_m = {}

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); _m.clear()

def srgb(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c) + (1,)

class N:
    """node graph helper: n('ShaderNodeMath', operation='ADD', _in=[a, b])"""
    def __init__(s, m): m.use_nodes = True; s.t = m.node_tree; s.b = s.t.nodes.get('Principled BSDF')
    def __call__(s, typ, _in=(), **kw):
        n = s.t.nodes.new(typ)
        for k, v in kw.items(): setattr(n, k, v)
        for i, v in (_in.items() if isinstance(_in, dict) else enumerate(_in)):
            if v is None: continue
            k = n.inputs[i]
            if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, k)
            elif isinstance(v, bpy.types.Node): s.t.links.new(v.outputs[0], k)
            else: k.default_value = v
        return n
    def link(s, a, b): s.t.links.new(a.outputs[0] if isinstance(a, bpy.types.Node) else a, s.b.inputs[b] if isinstance(b, str) else b)
    def math(s, op, a, b=None, clamp=False): return s('ShaderNodeMath', [a, b], operation=op, use_clamp=clamp).outputs[0]
    def mix(s, f, a, b): return s('ShaderNodeMix', {0: f, 6: a, 7: b}, data_type='RGBA').outputs[2]
    def ss(s, v, lo, hi, a=0., b=1.): return s('ShaderNodeMapRange', {0: v, 1: lo, 2: hi, 3: a, 4: b}, interpolation_type='SMOOTHSTEP').outputs[0]
    def obj(s): return s('ShaderNodeTexCoord').outputs['Object']
    def noise(s, scale, detail=3, co=None): return s('ShaderNodeTexNoise', {'Vector': co, 'Scale': scale, 'Detail': detail}).outputs[0]
    def bump(s, h, strength=.3, dist=.02): s.link(s('ShaderNodeBump', {'Strength': strength, 'Distance': dist, 'Height': h}), 'Normal')

def mat(name, col='#ffffff', rough=.5, metal=0, coat=0, sss=0, sheen=0, emit=None, power=0, bump=None, spec=.5, alpha=1):
    if name in _m: return _m[name]
    m = bpy.data.materials.new(name); n = N(m); b = n.b.inputs; _m[name] = m
    c = srgb(col); b['Base Color'].default_value = c; b['Roughness'].default_value = rough; b['Metallic'].default_value = metal
    b['Coat Weight'].default_value = coat; b['Coat Roughness'].default_value = .08; b['Specular IOR Level'].default_value = spec; b['Alpha'].default_value = alpha
    if sss: b['Subsurface Weight'].default_value = sss; b['Subsurface Radius'].default_value = (1, .35, .2); b['Subsurface Scale'].default_value = .04
    if sheen: b['Sheen Weight'].default_value = sheen; b['Sheen Roughness'].default_value = .4
    if emit: b['Emission Color'].default_value = srgb(emit); b['Emission Strength'].default_value = power
    if bump: n.bump(n.noise(bump[0], 4, n.obj()), bump[1], bump[2] if len(bump) > 2 else .01)
    return m

def ob(name, data, m=None, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1)):
    o = bpy.data.objects.new(name, data); bpy.context.scene.collection.objects.link(o)
    if m and data is not None: data.materials.append(m)
    o.parent = parent; o.location = loc; o.rotation_euler = rot; o.scale = (scale,) * 3 if isinstance(scale, (int, float)) else scale
    return o

def empty(name, parent=None, **k): return ob(name, None, None, parent, **k)

def from_bm(bm, name, smooth=True):
    me = bpy.data.meshes.new(name); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    if smooth: me.shade_smooth()
    return me

def ball(name, r, m, parent=None, seg=40, **k):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=r); return ob(name, from_bm(bm, name), m, parent, **k)

def box(name, size, m, parent=None, bev=.03, seg=3, taper=None, **k):
    """rounded box; taper=(tx, ty, shift_y) scales the top face"""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        top = v.co.z > 0; v.co = V((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
        if taper and top: v.co.x *= taper[0]; v.co.y = v.co.y * taper[1] + (taper[2] if len(taper) > 2 else 0)
    if bev: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(bev, min(size) * .49), segments=seg, profile=.5, affect='EDGES')
    me = from_bm(bm, name, False)
    if bev: me.shade_smooth(); o = ob(name, me, m, parent, **k); w = o.modifiers.new('wn', 'WEIGHTED_NORMAL'); w.keep_sharp = False; return o
    return ob(name, me, m, parent, **k)

def lathe(name, prof, m, parent=None, seg=48, sub=1, **k):
    """prof = [(radius, z)...] turned around Z"""
    bm = bmesh.new(); rings = []
    for r, z in prof:
        rings.append([bm.verts.new((0, 0, z))] if r < 1e-5 else [bm.verts.new((r * math.cos(2 * PI * i / seg), r * math.sin(2 * PI * i / seg), z)) for i in range(seg)])
    for a, b in zip(rings, rings[1:]):
        for i in range(seg):
            j = (i + 1) % seg
            if len(a) == 1 and len(b) == 1: continue
            bm.faces.new([a[0], b[j], b[i]] if len(a) == 1 else [a[i], a[j], b[0]] if len(b) == 1 else [a[i], a[j], b[j], b[i]])
    o = ob(name, from_bm(bm, name), m, parent, **k)
    if sub: s = o.modifiers.new('sub', 'SUBSURF'); s.levels = s.render_levels = sub
    return o

def cyl(name, r, h, m, parent=None, bev=.01, seg=40, r2=None, **k):
    q = r if r2 is None else r2; b = min(bev, h * .4)
    return lathe(name, [(0, -h / 2), (r - b, -h / 2), (r - b * .3, -h / 2 + b * .3), (r, -h / 2 + b), (q, h / 2 - b), (q - b * .3, h / 2 - b * .3), (q - b, h / 2), (0, h / 2)], m, parent, seg, 0, **k)

def tube(name, pts, r, m, parent=None, radii=None, res=10, **k):
    c = bpy.data.curves.new(name, 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = res; c.resolution_u = 14; c.use_fill_caps = True
    s = c.splines.new('NURBS'); s.points.add(len(pts) - 1); s.use_endpoint_u = True; s.order_u = min(4, len(pts))
    for i, p in enumerate(pts): s.points[i].co = (*p, 1); s.points[i].radius = radii[i] if radii else 1
    return ob(name, c, m, parent, **k)

def set_tube(o, pts):
    for p, q in zip(o.data.splines[0].points, pts): p.co = (*q, 1)

def blob(name, balls, m, parent=None, voxel=.03, smooth=6, lump=0, lscale=4, **k):
    """soft union of spheres [(x, y, z, r) or (x, y, z, rx, ry, rz)]"""
    bm = bmesh.new()
    for b in balls:
        r = b[3:] if len(b) > 4 else (b[3],) * 3
        bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1, matrix=Matrix.Translation(b[:3]) @ Matrix.Diagonal((*r, 1)))
    o = ob(name, from_bm(bm, name), m, parent, **k)
    a = o.modifiers.new('r', 'REMESH'); a.mode = 'VOXEL'; a.voxel_size = voxel; a.use_smooth_shade = True
    if smooth: s = o.modifiers.new('s', 'SMOOTH'); s.iterations = smooth; s.factor = .6
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = me
    if lump:
        for v in me.vertices: v.co += v.normal * lump * noise.fractal(v.co * lscale + V((3, 7, 1)), 1, 2, 3)
    me.shade_smooth()
    if not me.materials: me.materials.append(m)
    return o

def text(name, s, size, m, parent=None, ext=.06, bev=.015, align='CENTER', **k):
    f = bpy.data.fonts.get('Geist') or next((x for x in bpy.data.fonts if 'Geist' in x.filepath), None) or bpy.data.fonts.load(HERE + '/assets/Geist-800.ttf')
    c = bpy.data.curves.new(name, 'FONT'); c.body = s; c.font = f; c.size = size; c.extrude = ext; c.bevel_depth = bev; c.bevel_resolution = 3; c.align_x = align; c.space_character = .96; c.space_line = .86
    return ob(name, c, m, parent, **k)

def picture(name, file, w, h, parent=None, rough=.5, **k):
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=.5, calc_uvs=False); uv = bm.loops.layers.uv.new()
    for f in bm.faces:
        for l in f.loops: l[uv].uv = (l.vert.co.x + .5, l.vert.co.y + .5)
    for v in bm.verts: v.co.x *= w; v.co.y *= h
    m = bpy.data.materials.new(name); n = N(m); t = n('ShaderNodeTexImage', image=bpy.data.images.load(file, check_existing=True)); n.link(t, 'Base Color'); n.link(t.outputs['Alpha'], 'Alpha'); n.b.inputs['Roughness'].default_value = rough
    return ob(name, from_bm(bm, name, False), m, parent, **k)

def key(o, f, *paths):
    for p in paths or ('location', 'rotation_euler', 'scale'): o.keyframe_insert(p, frame=f)

def key_tube(o, f):
    for p in o.data.splines[0].points: p.keyframe_insert('co', frame=f)

# ---- timing ----
def clamp(x, a=0., b=1.): return max(a, min(b, x))
def ease(t, a, b):
    x = clamp((t - a) / (b - a)); return x * x * x * (x * (6 * x - 15) + 10)
def lerp(a, b, k): return a + (b - a) * k
def back(t, a, b, s=1.7):
    x = clamp((t - a) / (b - a)) - 1; return 1 + (s + 1) * x ** 3 + s * x * x
def spring(t, a, amp=1, f=3, d=5): return 0 if t < a else amp * math.sin((t - a) * f * 2 * PI) * math.exp(-(t - a) * d)
def track(t, ks):
    """ks = [(time, value)...] eased between; values may be tuples"""
    if t <= ks[0][0]: return ks[0][1]
    for (a, x), (b, y) in zip(ks, ks[1:]):
        if t <= b: k = ease(t, a, b); return tuple(lerp(p, q, k) for p, q in zip(x, y)) if isinstance(x, tuple) else lerp(x, y, k)
    return ks[-1][1]
