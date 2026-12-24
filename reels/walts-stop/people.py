"""Realistic people for Walt's Stop. Body: MPFB (MakeHuman, CC0). Skin: CC0 scan. Hair, hat, scarf and coat are built here."""
import bpy, bmesh, addon_utils, os, math, random, numpy as np
from mathutils import Vector as V, Matrix
AS = os.environ['ASSETS'] + '/'; MH = AS + 'mh/makehuman_system_assets/'; PH = AS + 'ph/'
addon_utils.enable('bl_ext.user_default.mpfb', default_set=True)
from bl_ext.user_default.mpfb.services import HumanService, TargetService
from bl_ext.user_default.mpfb.entities.objectproperties import HumanObjectProperties as HP
TG = os.path.dirname(__import__('bl_ext.user_default.mpfb', fromlist=['x']).__file__) + '/data/targets/'

# ---------- materials
class N:
    def __init__(s, name):
        s.m = bpy.data.materials.new(name); s.m.use_nodes = True; s.n = s.m.node_tree.nodes; s.b = s.n['Principled BSDF']; s.out = s.n['Material Output']
    def __call__(s, t, _o=0, **k):
        x = s.n.new('ShaderNode' + t)
        for a, v in k.items():
            if a.startswith('_'): setattr(x, a[1:], v); continue
            i = x.inputs[int(a[1:])] if a[0] == 'i' and a[1:].isdigit() else x.inputs[a.replace('__', ' ')]
            if isinstance(v, bpy.types.NodeSocket): s.link(v, i)
            else: i.default_value = v
        return x.outputs[_o]
    def link(s, a, b): s.m.node_tree.links.new(a, b)
    def set(s, **k):
        for a, v in k.items():
            i = s.b.inputs[a.replace('__', ' ')]
            if isinstance(v, bpy.types.NodeSocket): s.link(v, i)
            else: i.default_value = v
        return s
def img(p, data=False):
    i = bpy.data.images.load(p, check_existing=True)
    if data: i.colorspace_settings.name = 'Non-Color'
    return i
def fabric(name, tex, size, tint=(1, 1, 1), sat=1., val=1., bump=1., fuzz=.4, rough=1.):
    """photographed cloth wrapped on a mesh from three sides; size is metres per tile"""
    a = N(name); co = a('TexCoord', 3); mp = a('Mapping', Vector=co, Scale=(1 / size,) * 3)
    t = lambda f, d: a('TexImage', Vector=mp, _image=img(PH + tex + '/' + f, d), _projection='BOX', _projection_blend=.25)
    c = a('HueSaturation', Color=t('Diffuse.jpg', False), Saturation=sat, Value=val); c = a('Mix', 2, _data_type='RGBA', _blend_type='MULTIPLY', i0=1., i6=c, i7=(*tint, 1))
    h = a('Bump', Height=t('Displacement.jpg', True), Strength=.7 * bump, Distance=size * .012)
    a.set(Base__Color=c, Roughness=a('Math', _operation='MULTIPLY', i0=t('Rough.jpg', True), i1=rough), Normal=h, Sheen__Weight=fuzz, Sheen__Roughness=.4); return a
def ribs(a, pitch=.0045, depth=.0006, axis=0):
    x = a('SeparateXYZ', axis, Vector=a('TexCoord', 3)); h = a('Math', _operation='SINE', i0=a('Math', _operation='MULTIPLY', i0=x, i1=6.2832 / pitch)); n = a.b.inputs['Normal'].links[0].from_socket; a.set(Normal=a('Bump', Height=h, Strength=.9, Distance=depth, Normal=n)); return a
def dust(a, amount=.5, scale=30):
    """snow caught on the parts that face up"""
    g = a('NewGeometry', 1); z = a('SeparateXYZ', 2, Vector=g); n = a('TexNoise', Vector=a('TexCoord', 3), Scale=scale, Detail=6.); n2 = a('TexNoise', Vector=a('TexCoord', 3), Scale=scale * 9, Detail=3.)
    k = a('Math', _operation='ADD', i0=a('Math', _operation='MULTIPLY', i0=z, i1=.62), i1=a('Math', _operation='ADD', i0=a('Math', _operation='MULTIPLY', i0=n, i1=.9), i1=a('Math', _operation='MULTIPLY', i0=n2, i1=.55)))
    f = a('MapRange', Value=k, i1=1.62 - amount, i2=1.74 - amount); s = a.n.new('ShaderNodeBsdfPrincipled'); s.inputs['Base Color'].default_value = (.86, .9, .95, 1); s.inputs['Roughness'].default_value = .6; s.inputs['Subsurface Weight'].default_value = .5; s.inputs['Subsurface Scale'].default_value = .004
    a.link(a('Bump', Height=n2, Strength=1., Distance=.004), s.inputs['Normal']); mx = a('MixShader', i0=f, i1=a.b.outputs[0], i2=s.outputs[0]); a.link(mx, a.out.inputs[0]); return a
def m_skin(tex, cold=.35, soft=.6, freckles=0.):
    a = N('skin'); t0 = a('TexImage', _image=img(tex)); co = a('TexCoord', 3); p2 = tex[:-4] + '_soft.png'
    if not os.path.exists(p2):
        from PIL import Image, ImageFilter
        Image.open(tex).convert('RGB').filter(ImageFilter.GaussianBlur(14)).save(p2)
    t = a('Mix', 2, _data_type='RGBA', i0=soft, i6=t0, i7=a('TexImage', _image=img(p2))); c = a('HueSaturation', Color=t, Saturation=1.02, Value=.88)
    sc = a('Attribute', 2, _attribute_name='stub'); c = a('Mix', 2, _data_type='RGBA', _blend_type='MULTIPLY', i0=sc, i6=c, i7=(.20, .185, .18, 1))
    # cold cheeks and nose: blood shows where the wind hits
    at = a('Attribute', _attribute_name='cold'); mott = a('TexNoise', Vector=co, Scale=60., Detail=4.); k = a('Math', _operation='MULTIPLY', i0=at, i1=a('MapRange', Value=mott, i1=.3, i2=.75, i3=.35, i4=1.))
    c = a('Mix', 2, _data_type='RGBA', _blend_type='MULTIPLY', i0=a('Math', _operation='MULTIPLY', i0=k, i1=cold * 2), i6=c, i7=(.92, .47, .42, 1))
    if freckles:
        fv = a('TexVoronoi', Vector=a('MixRGB', i0=.02, i1=co, i2=a('TexNoise', 1, Vector=co, Scale=300.)), Scale=230., Randomness=1.); fr = a('MapRange', Value=fv, i1=.16, i2=.30, i3=1., i4=0.); fr = a('Math', _operation='MULTIPLY', i0=fr, i1=a('Math', _operation='MULTIPLY', i0=at, i1=freckles)); c = a('Mix', 2, _data_type='RGBA', _blend_type='MULTIPLY', i0=fr, i6=c, i7=(.62, .36, .25, 1))
    p = a('TexVoronoi', Vector=co, Scale=900.); w = a('TexVoronoi', Vector=co, Scale=230., _feature='DISTANCE_TO_EDGE'); n = a('TexNoise', Vector=co, Scale=140., Detail=5.)
    b1 = a('Bump', Height=p, Strength=.35, Distance=.0005); b2 = a('Bump', Height=a('MapRange', Value=w, i1=0., i2=.12), Strength=.22, Distance=.0005, Normal=b1); b3 = a('Bump', Height=n, Strength=.4, Distance=.0012, Normal=b2); b4 = a('Bump', Height=t, Strength=.45, Distance=.002, Normal=b3)
    r = a('MapRange', Value=n, i1=.3, i2=.7, i3=.38, i4=.58)
    a.set(Base__Color=c, Subsurface__Weight=1., Subsurface__Radius=(1, .3, .15), Subsurface__Scale=.0036, Roughness=r, Specular__IOR__Level=.42, Normal=b4); return a.m
def m_eyeball(iris):
    a = N('eyeball'); co = a('TexCoord', 3); x = a('SeparateXYZ', 0, Vector=co); z = a('SeparateXYZ', 2, Vector=co); y = a('SeparateXYZ', 1, Vector=co)
    r = a('Math', _operation='SQRT', i0=a('Math', _operation='ADD', i0=a('Math', _operation='MULTIPLY', i0=x, i1=x), i1=a('Math', _operation='MULTIPLY', i0=z, i1=z))); r = a('Math', _operation='ADD', i0=r, i1=a('Math', _operation='MULTIPLY', i0=a('MapRange', Value=y, i1=0., i2=.02), i1=9.))
    ang = a('Math', _operation='ARCTAN2', i0=z, i1=x); st = a('TexNoise', Vector=a('CombineXYZ', X=a('Math', _operation='MULTIPLY', i0=ang, i1=9.), Y=a('Math', _operation='MULTIPLY', i0=r, i1=3.)), Scale=2.2, Detail=4.)
    ir = a('ValToRGB', Fac=r); e = [n for n in a.n if n.type == 'VALTORGB'][-1].color_ramp; e.elements[0].position = .17; e.elements[0].color = (.004, .003, .003, 1); e.elements[1].position = .195; e.elements[1].color = (*[c * 1.5 for c in iris], 1)
    for p, c in ((.36, iris), (.445, [c * .30 for c in iris]), (.485, [c * .10 for c in iris])): q = e.elements.new(p); q.color = (*c, 1)
    ir = a('Mix', 2, _data_type='RGBA', _blend_type='MULTIPLY', i0=.75, i6=ir, i7=a('CombineColor', Red=a('MapRange', Value=st, i1=.3, i2=.7, i3=.45, i4=1.5), Green=a('MapRange', Value=st, i1=.3, i2=.7, i3=.45, i4=1.5), Blue=a('MapRange', Value=st, i1=.3, i2=.7, i3=.45, i4=1.5)))
    c = a('Mix', 2, _data_type='RGBA', i0=a('MapRange', Value=r, i1=.480, i2=.515), i6=ir, i7=(.80, .77, .74, 1)); a.set(Base__Color=c, Roughness=.22, Coat__Weight=1., Coat__Roughness=.01, Coat__IOR=1.45, Subsurface__Weight=.15, Subsurface__Scale=.02, Specular__IOR__Level=.3); return a.m
def m_hair(name, color, rough=.42, var=.5, white=0.):
    a = N(name); a.n.remove(a.b); r = a('HairInfo', 4); w = a('ValToRGB', Fac=r); a.m.node_tree.nodes[-1]
    h = a.n.new('ShaderNodeBsdfHairPrincipled'); h.parametrization = 'COLOR'; e = [n for n in a.n if n.type == 'VALTORGB'][0].color_ramp.elements
    e[0].color = (*[c * (1 - var) for c in color], 1); e[1].color = (*[min(1, c * (1 + var) + white) for c in color], 1); a.link(w, h.inputs['Color']); h.inputs['Roughness'].default_value = rough; h.inputs['Radial Roughness'].default_value = .5; h.inputs['Random Roughness'].default_value = .3; a.link(h.outputs[0], a.out.inputs[0]); return a.m

# ---------- geometry helpers
def ob(name, data, m=None):
    o = bpy.data.objects.new(name, data); bpy.context.scene.collection.objects.link(o)
    if m is not None and hasattr(data, 'materials'): data.materials.append(getattr(m, 'm', m))
    return o
def mesh(name, v, f, m=None, smooth=True):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in v], [], f); me.update()
    if smooth: me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    return ob(name, me, m)
def baked(o, name=None):
    """a plain mesh copy of what an object looks like right now, in world space"""
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg); me.transform(o.matrix_world); return me
def strands(name, me, count, m, length, r, keep=None, grow=None, clump=0., pts=7, seed=1):
    """hair rooted on a mesh. grow(p, n, rnd) gives the direction and length factor, bend"""
    rnd = random.Random(seed); me.calc_loop_triangles(); vs = np.array([v.co for v in me.vertices]); T = [(t.vertices[:], V(t.normal), t.area) for t in me.loop_triangles]
    if keep: T = [t for t in T if keep(V(vs[list(t[0])].mean(0)), t[1])]
    ar = np.cumsum([t[2] for t in T]); P = []; miss = 0
    guides = []
    while len(P) < count and miss < count * 40:
        tv, nn, _ = T[int(np.searchsorted(ar, rnd.random() * ar[-1]))]; a, b = rnd.random(), rnd.random()
        if a + b > 1: a, b = 1 - a, 1 - b
        p = V(vs[tv[0]] * (1 - a - b) + vs[tv[1]] * a + vs[tv[2]] * b); g = grow(p, nn, rnd)
        if g is None: miss += 1; continue
        d, L, bend = g; L *= length; q = [p - nn * .0008]; dd = V(d).normalized(); bend = V(bend); st = L / (pts - 1); wob = V([rnd.gauss(0, 1) for _ in range(3)]) * .10
        for i in range(1, pts): dd = (dd + bend / (pts - 1) + wob * math.sin(i * 1.3 + p.x * 900) * .5).normalized(); q.append(q[-1] + dd * st)
        P.append(q)
    A = np.array([[tuple(x) for x in q] for q in P], 'f')
    if clump:
        k = max(1, len(P) // 28); idx = np.array(random.Random(seed + 1).sample(range(len(P)), k)); root = A[:, 0]
        near = np.empty(len(P), int)
        for i in range(0, len(P), 2000): near[i:i + 2000] = ((root[i:i + 2000, None] - root[idx][None]) ** 2).sum(-1).argmin(1)
        g = A[idx[near]]; w = (np.linspace(0, 1, pts) ** 1.5 * clump)[None, :, None]; A = A * (1 - w) + (g + (root - g[:, 0])[:, None] * .25) * w
    c = bpy.data.hair_curves.new(name); c.add_curves([pts] * len(P)); c.attributes['position'].data.foreach_set('vector', A.ravel())
    ra = c.attributes.get('radius') or c.attributes.new('radius', 'FLOAT', 'POINT'); ra.data.foreach_set('value', np.tile(np.array([r * (1 - .8 * (i / (pts - 1)) ** 2) for i in range(pts)], 'f'), len(P))); return ob(name, c, m)

# ---------- the person
class Person:
    def __init__(s, macro, targets, skin, eye='bluegreen', cold=.35, soft=.6, freckles=0., head=1., fit=(1., 0, 0, 0)):
        s.fit = fit
        h = s.body = HumanService.create_human()
        for k, v in macro.items(): HP.set_value(k, v, entity_reference=h)
        TargetService.reapply_macro_details(h)
        for n, w in targets.items():
            for q in ([n.replace('*', 'l'), n.replace('*', 'r')] if '*' in n else [n]): k = TargetService.load_target(h, TG + q + '.target.gz', weight=min(1, w)); k = k or h.data.shape_keys.key_blocks[-1]; k.slider_max = 3; k.value = w * random.Random(q).uniform(.97, 1.03)
        s.eyes = HumanService.add_mhclo_asset(MH + 'eyes/high-poly/high-poly.mhclo', h, asset_type='Eyes', subdiv_levels=1)
        s.lash = HumanService.add_mhclo_asset(MH + 'eyelashes/eyelashes01/eyelashes01.mhclo', h, asset_type='Eyelashes', subdiv_levels=0)
        s.rig = HumanService.add_builtin_rig(h, 'default')
        s.iris = eye
        h.data.materials.clear(); h.data.materials.append(m_skin(skin, cold, soft, freckles)); h.data.polygons.foreach_set('use_smooth', [True] * len(h.data.polygons))
        if head != 1: s.rig.pose.bones['head'].scale = (head,) * 3
        sb = h.modifiers.new('sub', 'SUBSURF'); sb.levels = 1; sb.render_levels = 2; bpy.context.view_layer.update()
        s.measure(); s.flush(); s.eyeballs()
    def measure(s):
        h = s.body; bpy.context.view_layer.update(); e = [v.co for v in baked(s.eyes).vertices]; s.le = sum((p for p in e if p.x > 0), V()) / sum(p.x > 0 for p in e); s.re = sum((p for p in e if p.x < 0), V()) / sum(p.x < 0 for p in e); s.eye = (s.le + s.re) / 2
        bm = baked(h); s.rest = bm; vs = np.array([v.co for v in bm.vertices]); E = s.eye
        f = vs[(abs(vs[:, 0]) < .006) & (vs[:, 2] < E.z - .02) & (vs[:, 2] > E.z - .07)]; s.nose = V(f[f[:, 1].argmin()])
        s.top = float(vs[abs(vs[:, 0]) < .1][:, 2].max()); print('FACE eye', tuple(round(x, 3) for x in E), 'nose', tuple(round(x, 3) for x in s.nose), 'top', round(s.top, 3))
        c = vs[(abs(vs[:, 0]) < .012) & (vs[:, 2] < s.nose.z - .05) & (vs[:, 2] > s.nose.z - .125) & (vs[:, 1] < s.nose.y + .06)]; s.chin = V(c[c[:, 2].argmin()]); s.base = s.chin.z - .055; print('CHIN', tuple(round(x, 3) for x in s.chin))
    def eyeballs(s):
        s.balls = []; bpy.context.view_layer.update()
        for k in 'LR':
            pts = [v.co for v in baked(s.eyes).vertices if (v.co.x > 0) == (k == 'L')]; a = np.array([tuple(p) for p in pts]); c = V((a.max(0) + a.min(0)) / 2); r = float((a.max(0) - a.min(0))[[0, 2]].mean() / 2)
            me = bpy.data.meshes.new('eye'); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=64, v_segments=48, radius=1); bm.to_mesh(me); bm.free(); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); o = ob('eye' + k, me, m_eyeball(s.iris)); o.scale = (r * s.fit[0],) * 3; o.rotation_mode = 'QUATERNION'; o.location = c + V(((1 if k == 'L' else -1) * s.fit[1], s.fit[2], s.fit[3])); print('EYEBALL', k, round(r, 4), tuple(round(q, 4) for q in c))
            pb = 'eye.' + k; o.parent = s.rig; o.parent_type = 'BONE'; o.parent_bone = pb; bpy.context.view_layer.update(); b = s.rig.pose.bones[pb]; o.matrix_parent_inverse = (s.rig.matrix_world @ b.matrix @ Matrix.Translation((0, b.length, 0))).inverted(); s.balls.append(o)
        s.eyes.hide_render = True; s.eyes.hide_viewport = False
    def look(s, at):
        bpy.context.view_layer.update()
        for o in s.balls:
            W = o.matrix_world; d = (V(at) - W.translation).normalized(); q = d.to_track_quat('-Y', 'Z'); L, _, C = W.decompose(); o.matrix_world = Matrix.LocRotScale(L, q, C)
    def flush(s):
        h = s.body; at = h.data.attributes.new('cold', 'FLOAT', 'POINT'); ks = h.data.shape_keys.key_blocks; b0 = np.array([k.co for k in ks[0].data]); mix = b0.copy()
        for k in ks[1:]:
            if abs(k.value) > 1e-4: mix += (np.array([q.co for q in k.data]) - b0) * k.value
        er = np.array([v.co for v in s.eyes.data.vertices]); er = np.array([0, er[:, 1].mean(), er[:, 2].mean()]); nb = mix[(abs(mix[:, 0]) < .006) & (mix[:, 2] < er[2] - .02) & (mix[:, 2] > er[2] - .07)]; no = nb[nb[:, 1].argmin()]
        def heat(p):
            g = lambda c, r: math.exp(-(np.linalg.norm(p - np.array(c)) / r) ** 2); x = np.sign(p[0]) or 1; return min(1, g(no, .02) + g((x * .043, no[1] + .035, no[2] + .004), .026) * .85 + g((x * .085, er[1] + .1, er[2] - .02), .04) * .7)
        at.data.foreach_set('value', np.array([heat(p) if p[2] > er[2] - .12 and p[1] < er[1] + .15 else 0 for p in mix], 'f'))
    def head_mesh(s): return baked(s.body)

    def turn(s, bone, deg, axis):
        """rotate a bone about a world axis"""
        pb = s.rig.pose.bones[bone]; bpy.context.view_layer.update(); M = s.rig.matrix_world @ pb.matrix; t = Matrix.Translation(M.translation)
        pb.matrix = s.rig.matrix_world.inverted() @ (t @ Matrix.Rotation(math.radians(deg), 4, V(axis)) @ t.inverted() @ M); bpy.context.view_layer.update()
    def bone(s, n, tail=False):
        b = s.rig.pose.bones[n]; return s.rig.matrix_world @ (b.tail if tail else b.head)

from mathutils.bvhtree import BVHTree
def bvh(me): me.calc_loop_triangles(); return BVHTree.FromPolygons([v.co for v in me.vertices], [t.vertices[:] for t in me.loop_triangles])
def shell(name, tree, c, axis_up, nu, vs, off, m, close=False, far=.4):
    """a grid wrapped round a body part. vs: list of (elevation radians) ; off(u, k) gives extra thickness"""
    P = []; up = V(axis_up).normalized(); sx = V((1, 0, 0)); sy = up.cross(sx)
    R = np.zeros((len(vs), nu))
    for j, e in enumerate(vs):
        for i in range(nu):
            a = i / nu * 2 * math.pi; d = (sx * math.cos(a) + sy * math.sin(a)) * math.cos(e) + up * math.sin(e); h = tree.ray_cast(c + d * far, -d, far); R[j, i] = (h[0] - c).length if h[0] else (R[j - 1, i] if j else .1)
    for _ in range(6): R = (R + np.roll(R, 1, 1) + np.roll(R, -1, 1) + np.vstack([R[:1], R[:-1]]) + np.vstack([R[1:], R[-1:]])) / 5
    for j, e in enumerate(vs):
        for i in range(nu):
            a = i / nu * 2 * math.pi; d = (sx * math.cos(a) + sy * math.sin(a)) * math.cos(e) + up * math.sin(e); P.append(c + d * (R[j, i] + off(a, j / (len(vs) - 1))))
    F = [(j * nu + i, j * nu + (i + 1) % nu, (j + 1) * nu + (i + 1) % nu, (j + 1) * nu + i) for j in range(len(vs) - 1) for i in range(nu)]
    if close: P.append(sum((V(p) for p in P[-nu:]), V()) / nu); F += [((len(vs) - 1) * nu + i, (len(vs) - 1) * nu + (i + 1) % nu, len(P) - 1) for i in range(nu)]
    return mesh(name, P, F, m)

def beard(w, color=(.36, .33, .31), long=.03, n=26000, seed=3):
    me = w.head_mesh(); E = w.eye; nz = w.nose; zl = nz.z - .036; hair = m_hair('beard', color, .45, .62, .12)
    def zone(p):
        x = abs(p.x); front = p.y < E.y + .095
        if not front or p.z < zl - .085 or x > .085: return 0
        cheek = zl + .006 + max(0, x - .026) * 1.18
        if p.z > cheek and not (x < .034 and zl + .006 < p.z < nz.z - .010 - x * .12): return 0
        if (x / .0265) ** 2 + ((p.z - zl) / .0075) ** 2 < 1: return 0
        return min(1, (cheek - p.z) / .012 + .15) if p.z <= cheek else 1
    def grow(p, nn, r):
        k = zone(p)
        if k <= 0 or r.random() > k: return None
        x = abs(p.x); mous = p.z > zl + .004 and x < .036
        if mous: return (nn * .55 + V(((1 if p.x > 0 else -1) * .75, 0, -.75)) + V([r.gauss(0, .12) for _ in range(3)]), .62 * r.uniform(.7, 1.1), V((0, .1, -.7)))
        chin = max(0, 1 - x / .055) * max(0, min(1, (zl - p.z) / .02)); L = (.42 + .75 * chin) * r.uniform(.55, 1.15)
        return (nn * .8 + V((p.x * 2, 0, -1.0)) + V([r.gauss(0, .2) for _ in range(3)]), L, V((-p.x * 4, .25, -.9)))
    return strands('beard', me, n, hair, long, .000055, lambda p, nn: abs(p.x) < .1 and p.z < E.z + .02 and p.z > E.z - .19, grow, .62, 8, seed)
def brows(w, color=(.34, .31, .29), n=1100, seed=5):
    me = w.head_mesh(); E = w.eye; gx = w.le.x
    def grow(p, nn, r):
        x = abs(p.x); u = (x - .012) / .046
        if not 0 < u < 1: return None
        zc = E.z + .0205 + .006 * math.sin(u * 2.2) - .004 * u; h = .0052 * (1 - .55 * u)
        if abs(p.z - zc) > h: return None
        return (nn * .7 + V(((1 if p.x > 0 else -1) * (.35 + .9 * u), -.1, .75 - 1.0 * u)) + V([r.gauss(0, .22) for _ in range(3)]), r.uniform(.5, 1.2), V((0, .2, -.7)))
    return strands('brows', me, n, m_hair('browhair', color, .4, .6, .1), .0135, .00006, lambda p, nn: E.z < p.z < E.z + .045 and p.y < E.y + .06, grow, .35, 6, seed)
def sides(w, color=(.36, .33, .31), n=9000, seed=7):
    me = w.head_mesh(); E = w.eye
    def grow(p, nn, r):
        if p.y < E.y + .07 or p.z < E.z - .055 or p.z > E.z + .05 or (abs(p.x) < .092 and p.y < E.y + .125 and p.z < E.z + .0): return None
        return (nn * .22 + V((0, .5, -1)) + V([r.gauss(0, .14) for _ in range(3)]), r.uniform(.6, 1.1), V((-p.x * 3, 0, -.4)))
    return strands('sides', me, n, m_hair('sidehair', color, .45, .6, .1), .022, .00006, lambda p, nn: E.z - .06 < p.z < E.z + .06 and p.y > E.y + .05, grow, .5, 6, seed)
def beanie(w, tint=(.10, .13, .20), snow=.5):
    me = w.head_mesh(); t = bvh(me); c = V((0, w.eye.y + .095, w.eye.z + .012)); up = V((0, .20, 1)); rib = 58
    def wool(nm, v):
        a = fabric(nm, 'wool_boucle', .16, tint, .7, v, .7, .8); return dust(a, snow, 55) if snow else a
    knit = lambda x: (abs(math.cos(x * rib / 2)) ** .7 - .5) * .0034
    vs = [.10 + (math.pi / 2 - .16) * (i / 60) for i in range(61)]
    hat = shell('hat', t, c, up, 696, vs, lambda a, k: .007 + knit(a) * (1 - k ** 4) + .020 * k ** 2.2 + .004 * math.sin(a * 3 + 1) * math.sin(k * 5) , wool('hatwool', .9), True)
    cv = [.055 + .43 * (i / 26) for i in range(27)]
    cuff = shell('cuff', t, c, up, 696, cv, lambda a, k: .0105 + knit(a) * 1.15 + .0055 * math.sin(min(1, k * 1.02) * math.pi) ** .45 + .0015 * math.sin(a * 5), wool('cuffwool', 1.1))
    f = []
    for o, n in ((hat, 9000), (cuff, 9000)): f.append(strands('fuzz', baked(o), n, m_hair('fuzz', [min(1, x * 1.8 + .02) for x in tint], .5, .4), .006, .00003, None, lambda p, nn, r: (nn * .5 + V([r.gauss(0, .7) for _ in range(3)]), r.uniform(.4, 1.3), V([r.gauss(0, 1.2) for _ in range(3)])), 0, 5, 9))
    return [hat, cuff] + f
def scarf(w, tint=(.42, .07, .06), snow=.35):
    me = w.head_mesh(); t = bvh(me); c0 = V((0, w.bone('neck01').y, w.base)); out = []; rnd = random.Random(4)
    for k, (z, r, tilt) in enumerate(((-.022, .027, .08), (.010, .024, -.06), (.034, .017, .05))):
        P = []; nu, nv = 220, 26
        for i in range(nu):
            a = i / nu * 2 * math.pi; d = V((math.cos(a), math.sin(a), 0)); c = c0 + V((0, -.012, z + tilt * .25 * math.sin(a + k) + .012 * (-math.sin(a)) * (-1))); h = t.ray_cast(c + d * .4, -d, .4); R = min(.098, (h[0] - c).length if h[0] else .08) + r * .55
            for j in range(nv):
                b = j / nv * 2 * math.pi; fold = 1 + .16 * math.sin(b * 3 + a * 2.0 + k * 2) + .10 * math.sin(b * 5 - a * 3 + k) + .06 * math.sin(a * 11 + b * 2)
                P.append(c + d * (R + math.cos(b) * r * .72 * fold) + V((0, 0, math.sin(b) * r * 1.0 * fold)))
        F = [(i * nv + j, ((i + 1) % nu) * nv + j, ((i + 1) % nu) * nv + (j + 1) % nv, i * nv + (j + 1) % nv) for i in range(nu) for j in range(nv)]
        a = fabric('scarfwool', 'wool_boucle', .13, tint, 1, 1.25, 1.2, .9); o = mesh('scarf', P, F, dust(a, snow, 60) if snow else a); o.modifiers.new('s', 'SUBSURF').render_levels = 1; out.append(o)
        out.append(strands('sfuzz', baked(o), 7000, m_hair('sfuzz', [min(1, x * 1.5 + .03) for x in tint], .5, .4), .009, .00004, None, lambda p, nn, r: (nn * .7 + V([r.gauss(0, .6) for _ in range(3)]), r.uniform(.4, 1.3), V([r.gauss(0, 1) for _ in range(3)])), 0, 5, k))
    return out
def coat(w, tint=(.60, .47, .33), hem=.80, snow=.45, frames=34, tex='caban', loose=.024):
    """cut a coat pattern from the body, let the cloth solver hang it, then keep the result"""
    sb = w.body.modifiers['sub']; sb.show_viewport = False; bpy.context.view_layer.update(); me = baked(w.body); sb.show_viewport = True; vg = {g.index: g.name for g in w.body.vertex_groups}; rb = {b.name for b in w.rig.pose.bones}
    dom = [max(((g.weight, vg[g.group]) for g in v.groups if vg.get(g.group) in rb), default=(0, ''))[1] for v in me.vertices]
    ok = lambda n: any(n.startswith(q) for q in ('spine', 'breast', 'clavicle', 'shoulder', 'upperarm', 'lowerarm', 'pelvis', 'root', 'upperleg'))
    neck = w.base; cut = w.bone('spine05').z + .035; bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not (ok(dom[v.index]) and v.co.z > cut - .02 or dom[v.index].startswith('neck') and v.co.z < neck - .015) ], context='VERTS')
    wr = [w.bone('wrist.L'), w.bone('wrist.R')]
    arms = lambda v: min((v.co - p).length for p in wr) < .16
    r = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, cut), plane_no=(0, 0, 1)); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < cut - 1e-4 and abs(v.co.x) < .24 and not arms(v)], context='VERTS')
    for i in range(14): bmesh.ops.smooth_vert(bm, verts=[v for v in bm.verts if not v.is_boundary], factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bm.normal_update()
    for v in bm.verts: v.co += v.normal * (loose + .008)
    lo = [e for e in bm.edges if e.is_boundary and all(abs(v.co.z - cut) < .035 and abs(v.co.x) < .26 and not arms(v) for v in e.verts)]
    ring = lo; steps = 5
    for i in range(steps):
        g = bmesh.ops.extrude_edge_only(bm, edges=ring); nv = [q for q in g['geom'] if isinstance(q, bmesh.types.BMVert)]; ring = [q for q in g['geom'] if isinstance(q, bmesh.types.BMEdge) and all(x in set(nv) for x in q.verts)]
        cc = sum((v.co for v in nv), V()) / len(nv)
        for v in nv: v.co.z = cut - (cut - hem) * (i + 1) / steps; d = V((v.co.x - cc.x, v.co.y - cc.y, 0)); v.co += d.normalized() * .006
    top = [e for e in bm.edges if e.is_boundary and all(v.co.z > neck - .09 and abs(v.co.x) < .13 for v in e.verts)]
    for i in range(3):
        g = bmesh.ops.extrude_edge_only(bm, edges=top); nv = [q for q in g['geom'] if isinstance(q, bmesh.types.BMVert)]; top = [q for q in g['geom'] if isinstance(q, bmesh.types.BMEdge) and all(x in set(nv) for x in q.verts)]; cc = sum((v.co for v in nv), V()) / len(nv)
        for v in nv: d = V((v.co.x - cc.x, v.co.y - cc.y, 0)).normalized(); v.co += d * (.010 if i else .016) + V((0, 0, (.016 if i < 2 else .008)))
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=1, use_grid_fill=True, smooth=.6); cm = bpy.data.meshes.new('coat'); bm.to_mesh(cm); bm.free(); cm.polygons.foreach_set('use_smooth', [True] * len(cm.polygons))
    o = ob('coat', cm); pin = o.vertex_groups.new(name='pin'); pin.add([v.index for v in cm.vertices if v.co.z > neck - .035 and abs(v.co.x) < .13], 1., 'REPLACE'); pin.add([v.index for v in cm.vertices if any((v.co - p).length < .035 for p in wr)], .6, 'REPLACE')
    body = ob('bodycol', me); body.modifiers.new('c', 'COLLISION'); body.collision.thickness_outer = .012; body.collision.cloth_friction = 18
    c = o.modifiers.new('cloth', 'CLOTH'); q = c.settings; q.quality = 6; q.mass = .55; q.tension_stiffness = 22; q.compression_stiffness = 22; q.shear_stiffness = 9; q.bending_stiffness = 2.2; q.vertex_group_mass = 'pin'; q.shrink_min = -.075; q.shrink_max = -.075; q.air_damping = 2.5
    c.collision_settings.distance_min = .006; c.collision_settings.use_self_collision = True; c.collision_settings.self_distance_min = .006; c.collision_settings.collision_quality = 3
    sc = bpy.context.scene; f0 = sc.frame_current; c.point_cache.frame_start = 1; c.point_cache.frame_end = frames
    for f in range(1, frames + 1): sc.frame_set(f)
    out = baked(o); bpy.data.objects.remove(o); bpy.data.objects.remove(body); sc.frame_set(f0)
    a = fabric('coatcloth', tex, .22, tint, .25, 1.0, 1.0, .35); co = ob('coat', out, dust(a, snow, 26) if snow else a); m = co.modifiers.new('t', 'SOLIDIFY'); m.thickness = .005; m.offset = 0; co.modifiers.new('s', 'SUBSURF').render_levels = 1; w.coat = co; return co
def patch(w, x0, x1, z0, z1, lift, m, nx=10, nz=40, name='patch', thick=.004):
    """a strip of cloth laid on the front of the coat"""
    t = bvh(baked(w.coat)); P = []
    for j in range(nz + 1):
        for i in range(nx + 1):
            x = x0 + (x1 - x0) * i / nx; z = z0 + (z1 - z0) * j / nz; h = t.ray_cast(V((x, -1, z)), V((0, 1, 0)), 2); edge = min(i, nx - i, j, nz - j); P.append((h[0] if h[0] else V((x, -.1, z))) + V((0, -lift * min(1, .3 + edge * .7), 0)))
    P = np.array([tuple(p) for p in P]).reshape(nz + 1, nx + 1, 3)
    for _ in range(3): P[1:-1, 1:-1] = (P[1:-1, 1:-1] * 2 + P[:-2, 1:-1] + P[2:, 1:-1] + P[1:-1, :-2] + P[1:-1, 2:]) / 6
    o = mesh(name, P.reshape(-1, 3), [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(nz) for i in range(nx)], m); s = o.modifiers.new('t', 'SOLIDIFY'); s.thickness = thick; s.offset = 1; return o
def frost(hairs, n, r=.0011, seed=2, up=.35):
    """bits of snow stuck in hair and wool"""
    rnd = random.Random(seed); bm = bmesh.new()
    for o in hairs:
        c = o.data; P = np.empty(len(c.points) * 3, 'f'); c.attributes['position'].data.foreach_get('vector', P); P = P.reshape(-1, 3); k = len(P) // len(c.curves)
        for _ in range(n):
            i = rnd.randrange(len(c.curves)); p = V(P[i * k + rnd.randrange(k // 2, k)]); s = r * rnd.lognormvariate(0, .45); T = Matrix.Translation(p) @ Matrix.Rotation(rnd.random() * 6, 4, V((rnd.random(), rnd.random(), 1))) @ Matrix.Diagonal((s, s * rnd.uniform(.6, 1.2), s * rnd.uniform(.5, 1), 1)); g = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1, matrix=T)
    me = bpy.data.meshes.new('frost'); bm.to_mesh(me); bm.free(); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); a = N('frost').set(Base__Color=(.88, .92, .97, 1), Roughness=.45, Subsurface__Weight=.8, Subsurface__Scale=.002); return ob('frost', me, a)
WALT = dict(macro=dict(gender=1., age=.93, muscle=.55, weight=.66, height=.52, proportions=.5, african=0., asian=0., caucasian=1.),
            targets={'nose/nose-scale-horiz-incr': .45, 'nose/nose-hump-incr': .4, 'nose/nose-point-down': .3, 'nose/nose-volume-incr': .35, 'cheek/*-cheek-bones-incr': .4, 'eyes/*-eye-bag-incr': .7, 'eyes/*-eye-eyefold-down': .5, 'eyes/*-eye-corner2-down': .4, 'head/head-square': .3, 'forehead/forehead-temple-decr': .3, 'ears/*-ear-scale-incr': .4, 'neck/neck-double-incr': .35, 'eyes/*-eye-scale-incr': 1., 'nose/nose-scale-depth-incr': .4, 'neck/neck-scale-vert-incr': .6, 'neck/neck-scale-horiz-decr': .25},
            skin=MH + 'skins/old_caucasian_male/old_lightskinned_male_diffuse.png', eye='brownlight', cold=.42, soft=.62, head=1.13)

def garment(w, name, keep, m, off=.007, smooth=8, grow=-.035, frames=14, pin=None, thick=.0025, clearance=.004, sub=1):
    """fitted clothes: cut from the body, relaxed by the cloth solver so real folds form"""
    sb = w.body.modifiers['sub']; sb.show_viewport = False; bpy.context.view_layer.update(); me = baked(w.body); sb.show_viewport = True; vg = {g.index: g.name for g in w.body.vertex_groups}; rb = {b.name for b in w.rig.pose.bones}
    dom = [max(((g.weight, vg[g.group]) for g in v.groups if vg.get(g.group) in rb), default=(0, ''))[1] for v in me.vertices]
    bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not keep(dom[v.index], v.co)], context='VERTS')
    for i in range(22):   # tidy the cut edges
        for v in [v for v in bm.verts if v.is_boundary]:
            n = [e.other_vert(v).co for e in v.link_edges if e.is_boundary]
            if len(n) == 2: v.co = v.co * .4 + (n[0] + n[1]) * .3
    for i in range(smooth): bmesh.ops.smooth_vert(bm, verts=[v for v in bm.verts if not v.is_boundary], factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bm.normal_update()
    for v in bm.verts: v.co += v.normal * off
    if sub: bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=1, use_grid_fill=True, smooth=.5)
    cm = bpy.data.meshes.new(name); bm.to_mesh(cm); bm.free(); cm.polygons.foreach_set('use_smooth', [True] * len(cm.polygons)); o = ob(name, cm)
    if frames:
        g = o.vertex_groups.new(name='pin'); g.add([v.index for v in cm.vertices if pin and pin(v.co)], 1., 'REPLACE'); body = ob('bodycol', me); body.modifiers.new('c', 'COLLISION'); body.collision.thickness_outer = clearance; body.collision.cloth_friction = 25
        c = o.modifiers.new('cloth', 'CLOTH'); q = c.settings; q.quality = 5; q.mass = .25; q.tension_stiffness = 15; q.compression_stiffness = 15; q.bending_stiffness = .35; q.vertex_group_mass = 'pin'; q.shrink_min = q.shrink_max = grow; q.air_damping = 3; c.collision_settings.distance_min = clearance; c.point_cache.frame_end = frames; sc = bpy.context.scene
        for f in range(1, frames + 1): sc.frame_set(f)
        n = baked(o); bpy.data.objects.remove(o); bpy.data.objects.remove(body); sc.frame_set(1); o = ob(name, n)
    o.data.materials.clear(); o.data.materials.append(m.m); s = o.modifiers.new('t', 'SOLIDIFY'); s.thickness = thick; s.offset = 1; o.modifiers.new('s', 'SUBSURF').render_levels = 1; return o
def shoes(w, path):
    o = HumanService.add_mhclo_asset(AS + 'mh/' + path, w.body, asset_type='Clothes', subdiv_levels=1); return o
def stubble(w, *zones):
    """darken the skin under hair so roots never look sparse. zones: functions of a world point"""
    h = w.body; at = h.data.attributes.new('stub', 'FLOAT', 'POINT'); mk = [m for m in h.modifiers if m.type in ('MASK', 'SUBSURF')]
    for m in mk: m.show_viewport = False
    bpy.context.view_layer.update(); me = baked(h); at.data.foreach_set('value', np.array([max(z(v.co) for z in zones) if v.co.z > w.base else 0 for v in me.vertices], 'f'))
    for m in mk: m.show_viewport = True
def relax(w, k, curl=16, twist=55):
    """palms in, fingers loosely curled. k is L or R"""
    e, r = w.bone('lowerarm01.' + k), w.bone('wrist.' + k); g = 1 if k == 'L' else -1; w.turn('lowerarm02.' + k, twist * g, (r - e))
    ax = (w.bone('metacarpal4.' + k, True) - w.bone('metacarpal1.' + k, True)).normalized(); d = (w.bone('metacarpal2.' + k, True) - w.bone('wrist.' + k)).normalized(); inward = V((-g, 0, 0)); s = 1 if ax.cross(d).dot(inward) > 0 else -1
    for f in range(2, 6):
        for q in (1, 2, 3):
            n = f'finger{f}-{q}.{k}'
            if n in w.rig.pose.bones: w.turn(n, s * curl * (.75 + .12 * f) * (1 if q > 1 else .55), ax)
        w.turn(f'finger{f}-1.{k}', -g * (3.5 - f) * 3.0, V((0, 0, 1)).cross(ax).normalized()) if f'finger{f}-1.{k}' in w.rig.pose.bones else 0
    for q in (1, 2, 3):
        n = f'finger1-{q}.{k}'
        if n in w.rig.pose.bones: w.turn(n, s * 8, ax)
def crop_zone(w):
    E = w.eye; H = w.top - E.z
    def z(p):
        x = abs(p.x); y = p.y - w.nose.y; h = (p.z - E.z) / H; line = .60 - .12 * min(1, x / .05) ** 3 if y < .085 else (.60 - (y - .085) * 9 if y < .14 else (-.05 if y < .175 else -.42)); return min(1, max(0, (h - line) / .07))
    return z
def beard_zone(w):
    E = w.eye; nz = w.nose; zl = nz.z - (nz.z - w.chin.z) * .40
    def z(p):
        x = abs(p.x); k = (p.y - nz.y); top = zl + .010 + max(0, x - .030) * 1.25
        if p.z < w.chin.z - .035 or k > .150 or p.z > E.z + .01: return 0
        if (x / .034) ** 2 + ((p.z - zl) / .011) ** 2 < 1: return 0
        m = 1 if x < .040 and zl + .009 < p.z < nz.z - .017 - x * .15 else 0
        return max(m, min(1, max(0, (top - p.z) / .012))) * min(1, max(0, (p.z - w.chin.z + .035) / .02))
    return z
def shortbeard(w, color=(.12, .115, .11), n=60000, long=.011, seed=3):
    me = w.head_mesh(); zf = beard_zone(w); zl = w.nose.z - (w.nose.z - w.chin.z) * .40
    def grow(p, nn, r):
        k = zf(p)
        if k <= 0 or r.random() > k: return None
        sx = 1 if p.x > 0 else -1; mous = p.z > zl + .005 and abs(p.x) < .042; c = max(0, 1 - abs(p.x) / .05)
        return (nn * .38 + V((sx * (.8 if mous else .1), .15, -.8)) + V([r.gauss(0, .10) for _ in range(3)]), (.75 if mous else .6 + .7 * c) * r.uniform(.7, 1.15), V((0, .25, -.3)))
    return strands('beard', me, n, m_hair('beard', color, .42, .55, .10), long, .00008, lambda p, nn: p.z < w.eye.z + .02 and p.z > w.chin.z - .05 and p.y < w.nose.y + .17, grow, .45, 6, seed)
def crop(w, color=(.13, .125, .12), n=95000, long=.013, seed=8):
    """short cropped hair with a clean hairline"""
    me = w.head_mesh(); E = w.eye; H = w.top - E.z; zone = crop_zone(w)
    def grow(p, nn, r):
        k = zone(p); x = abs(p.x)
        if k <= 0 or r.random() > k: return None
        top = max(0, min(1, (p.z - E.z) / H * 1.8 - .8)); return (nn * .55 + V((p.x * 1.5, -.55 * top + .6 * (1 - top), -.5 * (1 - top))) + V([r.gauss(0, .10) for _ in range(3)]), (.45 + 1.0 * top) * r.uniform(.8, 1.15), V((0, 0, -.25)))
    return strands('crop', me, n, m_hair('crophair', color, .4, .45, .08), long, .00007, lambda p, nn: p.z > E.z - .09, grow, .25, 5, seed)
def slabbrow(w, color=(.028, .024, .022), thick=.0062):
    """bold drawn brow with real hairs on it"""
    me = w.head_mesh(); t = bvh(me); out = []
    for k in (-1, 1):
        P = []; nu, nv = 40, 10; ex = abs(w.le.x)
        for i in range(nu + 1):
            u = i / nu; x = k * (ex - .021 + .054 * u); zc = w.eye.z + .0245 + .0075 * math.sin(min(1, u * 1.35) * math.pi * .62) - .013 * max(0, u - .62) ** 1.2 * 2; h = thick * (.75 + .5 * math.sin(min(1, u * 1.6 + .2) * math.pi * .5)) * (1 - max(0, u - .35) / .65) ** .55 + .0004
            for j in range(nv + 1):
                v = j / nv * 2 - 1; hit = t.ray_cast(V((x, -1, zc + v * h)), V((0, 1, 0)), 2); p = hit[0]; P.append(p + hit[1] * (.0021 * math.sqrt(max(0, 1 - v * v)) * min(1, u * 9 + .1) - .0004))
        o = mesh('slab', P, [(i * (nv + 1) + j, (i + 1) * (nv + 1) + j, (i + 1) * (nv + 1) + j + 1, i * (nv + 1) + j + 1) if k > 0 else (i * (nv + 1) + j + 1, (i + 1) * (nv + 1) + j + 1, (i + 1) * (nv + 1) + j, i * (nv + 1) + j) for i in range(nu) for j in range(nv)], N('slab').set(Base__Color=(*color, 1), Roughness=.6)); out.append(o)
        out.append(strands('slabhair', baked(o), 1700, m_hair('slabhair', color, .4, .45, .05), .0075, .00008, None, lambda p, nn, r: (V((k * 1., 0, .55 - max(0, (abs(p.x) - ex) / .03))) + nn * .22 + V([r.gauss(0, .12) for _ in range(3)]), r.uniform(.6, 1.15), V((0, 0, -.3))), .3, 5, 11))
    return out
def trim(w, name, keep, r, m, lift=.0):
    """a ribbed band along an open edge of a garment"""
    me = baked(bpy.data.objects[name]); bm = bmesh.new(); bm.from_mesh(me); bm.edges.ensure_lookup_table()
    src = bpy.data.objects[name].data; b2 = bmesh.new(); b2.from_mesh(src); L = {}
    for e in b2.edges:
        if e.is_boundary:
            a, b = e.verts; L.setdefault(a.index, []).append(b.index); L.setdefault(b.index, []).append(a.index)
    b2.verts.ensure_lookup_table(); seen = set(); out = []
    for q in L:
        if q in seen: continue
        loop = [q]; seen.add(q)
        while True:
            n = [i for i in L[loop[-1]] if i not in seen]
            if not n: break
            loop.append(n[0]); seen.add(n[0])
        P = [b2.verts[i].co.copy() for i in loop]; c = sum(P, V()) / len(P)
        if len(P) < 12 or not keep(c): continue
        for _ in range(12): P = [(P[i - 1] + P[i] * 2 + P[(i + 1) % len(P)]) / 4 for i in range(len(P))]
        cu = bpy.data.curves.new('trim', 'CURVE'); cu.dimensions = '3D'; sp = cu.splines.new('NURBS'); sp.points.add(len(P) - 1); sp.use_cyclic_u = True
        for i, p in enumerate(P): sp.points[i].co = (*(p + V((0, 0, lift))), 1)
        cu.bevel_depth = r; cu.bevel_resolution = 5; o = ob('trim', cu, m); out.append(o)
    bm.free(); b2.free(); return out
FILM_WALT = dict(macro=dict(gender=1., age=.80, muscle=.42, weight=.32, height=.66, proportions=.6, african=0., asian=0., caucasian=1.),
    targets={'neck/neck-scale-vert-incr': 2.3, 'neck/neck-trans-up': 0., 'neck/neck-scale-horiz-decr': 1.0, 'neck/neck-scale-depth-decr': .9, 'torso/measure-shoulder-dist-decr': 1.2, 'arms/*-upperarm-shoulder-muscle-decr': 1., 'arms/*-upperarm-scale-horiz-decr': .8, 'arms/*-upperarm-scale-depth-decr': .7, 'arms/*-lowerarm-scale-horiz-decr': .5, 'torso/torso-muscle-pectoral-decr': .8, 'torso/torso-scale-depth-decr': .4, 'ears/*-ear-scale-incr': 1., 'ears/*-ear-wing-incr': 1., 'eyes/*-eye-scale-incr': 1.7, 'eyes/*-eye-height2-incr': .5, 'eyes/*-eye-height1-incr': .3,
             'nose/nose-scale-horiz-incr': .7, 'nose/nose-volume-incr': .5, 'nose/nose-scale-vert-incr': .5, 'nose/nose-scale-depth-incr': .45, 'nose/nose-hump-incr': .25, 'cheek/*-cheek-bones-incr': .8, 'cheek/*-cheek-volume-decr': .7, 'head/head-rectangular': .7, 'head/head-scale-vert-incr': .5,
             'chin/chin-width-incr': .6, 'chin/chin-height-incr': .5, 'chin/chin-bones-incr': .6, 'mouth/mouth-lowerlip-volume-incr': .4, 'torso/torso-scale-horiz-decr': .45, 'torso/torso-vshape-incr': .1, 'hip/hip-scale-horiz-decr': .7, 'stomach/stomach-tone-incr': .6,
             'legs/upperlegs-height-incr': .9, 'legs/lowerlegs-height-incr': .9, 'legs/*-upperleg-scale-horiz-decr': .5, 'legs/*-lowerleg-scale-horiz-decr': .4, 'arms/*-lowerarm-scale-vert-incr': .5, 'arms/*-upperarm-scale-vert-incr': .4, 'hands/*-hand-scale-incr': .5, 'hands/*-hand-fingers-length-incr': .5, 'feet/*-foot-scale-incr': .5},
    skin=MH + 'skins/middleage_caucasian_male/middleage_lightskinned_male_diffuse.png', eye=(.16, .20, .17), cold=.30, soft=.82, head=1.16, fit=(1.24, .0045, .003, -.0005))
