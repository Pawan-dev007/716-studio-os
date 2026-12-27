"""Puts the sculpt, eyes, claws, skin and coat together in Blender."""
import bpy, math, numpy as np
import anatomy as A
from anatomy import nrm
def lin(h): h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]; return (*[x / 12.92 if x < .04045 else ((x + .055) / 1.055) ** 2.4 for x in c], 1)
class N:
    """Small helper for shader nodes."""
    def __init__(s, name): s.m = bpy.data.materials.new(name); s.m.use_nodes = True; s.t = s.m.node_tree; s.t.nodes.clear()
    def n(s, kind, props={}, **inp):
        q = s.t.nodes.new('ShaderNode' + kind); [setattr(q, k, v) for k, v in props.items()]
        for k, v in inp.items(): s.set(q.inputs[int(k[1:])] if k[0] == '_' and k[1:].isdigit() else q.inputs[k.replace('_', ' ')], v)
        return q
    def set(s, i, v): s.t.links.new(v, i) if isinstance(v, bpy.types.NodeSocket) else setattr(i, 'default_value', v)
    def at(s, name): return s.n('Attribute', dict(attribute_name=name)).outputs['Fac']
    def math(s, op, a, b=0., c=0.): return s.n('Math', dict(operation=op), _0=a, _1=b, _2=c).outputs[0]
    def ramp(s, f, stops):
        q = s.n('ValToRGB', Fac=f); e = q.color_ramp.elements
        while len(e) < len(stops): e.new(.5)
        for x, (p, c) in zip(e, stops): x.position = p; x.color = lin(c)
        return q.outputs[0]
    def mix(s, f, a, b): q = s.n('Mix', dict(data_type='RGBA')); s.set(q.inputs[0], f); s.set(q.inputs[6], a); s.set(q.inputs[7], b); return q.outputs[2]
    def out(s, sh, disp=None):
        o = s.t.nodes.new('ShaderNodeOutputMaterial'); s.t.links.new(sh.outputs[0], o.inputs[0]); return s.m
def fur_mat(kind):
    m = N('fur_' + kind); t = m.n('HairInfo').outputs['Intercept']; r = m.at('rnd'); x = m.math('ADD', t, m.math('MULTIPLY', m.math('SUBTRACT', r, .5), .22)); f2 = m.math('FRACT', m.math('MULTIPLY', r, 7.31))
    if kind == 'tail':
        c = m.ramp(x, [(0, '#7a3a18'), (.28, '#96451a'), (.37, '#24130c'), (.64, '#0f0907'), (.73, '#8c3812'), (.90, '#b8541c'), (1, '#c87436')])
        c = m.mix(m.math('GREATER_THAN', f2, .80), c, m.ramp(x, [(0, '#5a3018'), (.4, '#1a0f0a'), (1, '#0e0806')]))
    elif kind == 'whisk': c = lin('#0c0807')
    else:
        under = kind == 'under'
        back = m.ramp(x, [(0, '#5c5049'), (.55, '#4a3a30'), (1, '#8a6038')]) if under else m.ramp(x, [(0, '#4a3f38'), (.34, '#2a1e17'), (.52, '#120c09'), (.60, '#2a1810'), (.68, '#a5622c'), (.88, '#c4884a'), (.96, '#5a381e')])
        if not under: back = m.mix(m.math('GREATER_THAN', f2, .70), back, m.ramp(x, [(0, '#3a2f29'), (.5, '#17100c'), (1, '#0c0807')]))
        rust = m.ramp(x, [(0, '#6e4028'), (.35, '#8e431c'), (1, '#b2602c')]); cream = m.ramp(x, [(0, '#8a6844'), (.4, '#c2925c'), (1, '#e0bb88')])
        rust = m.mix(m.math('MULTIPLY', f2, .35), rust, lin('#74300f')); z = m.math('GREATER_THAN', m.at('rust'), m.math('ADD', .18, m.math('MULTIPLY', r, .64))); c = m.mix(z, back, rust); c = m.mix(m.at('cream'), c, cream)
    b = m.n('BsdfHairPrincipled', dict(model='CHIANG', parametrization='COLOR'), Color=c, Roughness=.34 if kind != 'under' else .5, Radial_Roughness=.45, Coat=.0, IOR=1.55, Random_Roughness=.25); return m.out(b)
def skin_mat():
    m = N('skin'); g = m.n('NewGeometry').outputs['Position']; v = m.n('TexVoronoi', dict(feature='F1'), Vector=g, Scale=170.).outputs['Distance']; no = m.n('TexNoise', Vector=g, Scale=34., Detail=6.).outputs[0]
    nose = m.at('nose'); lid = m.at('lid'); ear = m.at('earin'); pad = m.at('pad'); c = m.mix(m.at('rust'), lin('#33261f'), lin('#8a5a34')); c = m.mix(m.at('cream'), c, lin('#7d5f42')); c = m.mix(ear, c, lin('#8c5238')); c = m.mix(pad, c, m.mix(no, lin('#5a3a30'), lin('#8a5c4c'))); c = m.mix(nose, c, m.mix(no, lin('#2c1a17'), lin('#4e2f29'))); c = m.mix(lid, c, lin('#140d0b'))
    wet = m.math('MAXIMUM', nose, lid); bump = m.n('Bump', Strength=.35, Distance=.004, Height=m.math('ADD', v, m.math('MULTIPLY', no, .4))).outputs[0]
    return m.out(m.n('BsdfPrincipled', Base_Color=c, Roughness=m.math('SUBTRACT', .55, m.math('MULTIPLY', wet, .24)), Subsurface_Weight=.25, Subsurface_Radius=(.03, .012, .008), Subsurface_Scale=1., Normal=bump, Coat_Weight=m.math('MULTIPLY', wet, .35), Coat_Roughness=.2))
def eye_mats():
    i = N('iris'); o = i.n('TexCoord').outputs['Object']; z = i.n('SeparateXYZ', Vector=o).outputs[2]; ang = i.math('ARCCOSINE', i.math('DIVIDE', z, A.EYER * A.HS * .985)); fib = i.n('TexNoise', Vector=i.n('Mapping', Vector=o, Scale=(60., 60., 4.)).outputs[0], Scale=6., Detail=5.).outputs[0]
    c = i.ramp(i.math('ADD', ang, i.math('MULTIPLY', i.math('SUBTRACT', fib, .5), .10)), [(0, '#000000'), (.66, '#000000'), (.72, '#0e0603'), (.86, '#241008'), (.95, '#0c0503'), (1., '#050302')]); im = i.out(i.n('BsdfPrincipled', Base_Color=c, Roughness=.6, Specular_IOR_Level=0.))
    k = N('cornea'); lp = k.n('LightPath'); gl = k.n('BsdfPrincipled', Base_Color=(1, 1, 1, 1), Roughness=.0, IOR=1.42, Transmission_Weight=1.); tr = k.n('BsdfTransparent'); q = k.t.nodes.new('ShaderNodeMixShader'); k.t.links.new(lp.outputs['Is Shadow Ray'], q.inputs[0]); k.t.links.new(gl.outputs[0], q.inputs[1]); k.t.links.new(tr.outputs[0], q.inputs[2]); return im, k.out(q)
def claw_mat():
    m = N('claw'); c = m.ramp(m.at('t'), [(0, '#5a4234'), (.5, '#2a1c15'), (1, '#120b08')]); return m.out(m.n('BsdfPrincipled', Base_Color=c, Roughness=.28, Coat_Weight=.3))
def link(name, d): o = bpy.data.objects.new(name, d); bpy.context.scene.collection.objects.link(o); return o
def attr(d, name, v, dom='POINT'): a = d.attributes.get(name) or d.attributes.new(name, 'FLOAT', dom); a.data.foreach_set('value', np.asarray(v, np.float32).ravel())
def mesh(name, v, f, mat, smooth=True):
    me = bpy.data.meshes.new(name); me.vertices.add(len(v)); me.vertices.foreach_set('co', np.asarray(v, np.float32).ravel()); me.loops.add(f.size); me.loops.foreach_set('vertex_index', f.astype(np.int32).ravel()); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start', np.arange(0, f.size, f.shape[1], dtype=np.int32)); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth', np.full(len(f), smooth)); me.materials.append(mat); return me
def acorn(at, axis, size=1.):
    """The acorn modelled for the first film."""
    import sys; R = '/home/user/716-studio-os/reels/squirrel'; sys.path.append(R); import geo, world, mats, hero; world.MAT.update(nut=mats.mat('nut', mats.nut, fog=False), cap=mats.mat('cap', mats.cap, fog=False)); from mathutils import Vector, Matrix
    e = hero.group(hero.acorn(), 'acorn'); e.matrix_world = Matrix.Translation(at) @ Vector(axis).to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Scale(size, 4); return e
def build(sculpt, coat=None, clay=None):
    z = np.load(sculpt); P = A.sit(); Q = A.paws(P); v, f = z['v'].astype(float), z['f']; sk = clay or skin_mat(); me = mesh('squirrel_body', v, f, sk); O = [link('body', me)]
    q = (v - P.head) @ P.H.T / A.HS; q[:, 0] = np.abs(q[:, 0]); G = np.load(coat) if coat else None
    attr(me, 'nose', np.clip((.044 - np.linalg.norm((q - A.A(0, .358, -.070)) / A.A(1., .9, .85), axis=1)) / .006, 0, 1)); attr(me, 'lid', np.clip((A.EYER + .013 - np.linalg.norm(q - A.EYE, axis=1)) / .004, 0, 1)); attr(me, 'earin', np.clip((q[:, 2] - .19) / .04, 0, 1) * (np.linalg.norm(q - A.A(.17, -.10, .22), axis=1) < .2)); attr(me, 'pad', G['skin_bare'] if coat else 0 * v[:, 0]); attr(me, 'rust', G['skin_rust'] if coat else 0 * v[:, 0]); attr(me, 'cream', G['skin_cream'] if coat and 'skin_cream' in G.files else 0 * v[:, 0])
    im, cm = eye_mats()
    for s in (-1, 1):
        ax = A.nrm(P.H.T @ (A.EYEAX * A.A(s, 1, 1))); R = A.EYER * A.HS; th = np.linspace(0, math.pi, 40); ph = np.linspace(0, 2 * math.pi, 64, endpoint=False); TH, PH = np.meshgrid(th, ph, indexing='ij'); B = np.stack([np.sin(TH) * np.cos(PH), np.sin(TH) * np.sin(PH), np.cos(TH)], -1).reshape(-1, 3); i, j = np.meshgrid(np.arange(39), np.arange(64), indexing='ij'); F = np.stack([i * 64 + j, (i + 1) * 64 + j, (i + 1) * 64 + (j + 1) % 64, i * 64 + (j + 1) % 64], -1).reshape(-1, 4)
        from mathutils import Vector
        rot = Vector(ax).to_track_quat('Z', 'Y').to_euler(); c = A.eye_world(P, s)
        for nm, V, m in (('iris', B * R * .955 * A.A(1, 1, .93), im), ('cornea', B * R * (1 + .045 * np.exp(-(TH.ravel() / .62) ** 4))[:, None], cm)): o = link(nm, mesh(nm, V, F, m)); o.location = c; o.rotation_euler = rot; O.append(o)
    ch = clay or claw_mat()
    for s in (-1, 1):
        for c, e, dn, L, r in Q['claws']:
            t = np.linspace(0, 1, 12); pts = c - e * .012 + e * (L * np.sin(t * 1.25) / .95)[:, None] + dn * (L * (1 - np.cos(t * 1.25)) * .85)[:, None]; rr = r * (1 - t ** 1.6 * .96); sd = nrm(np.cross(e, dn)); T = nrm(np.gradient(pts, axis=0)); u = np.cross(T, sd); a = np.linspace(0, 2 * math.pi, 12, endpoint=False); V = (pts[:, None] + rr[:, None, None] * (np.cos(a)[None, :, None] * sd * .72 + np.sin(a)[None, :, None] * u[:, None] * 1.25)).reshape(-1, 3) * A.A(s, 1, 1); i, j = np.meshgrid(np.arange(11), np.arange(12), indexing='ij'); F = np.stack([i * 12 + j, (i + 1) * 12 + j, (i + 1) * 12 + (j + 1) % 12, i * 12 + (j + 1) % 12], -1).reshape(-1, 4); d = mesh('claw', V, F, ch); attr(d, 't', np.repeat(t, 12)); O.append(link('claw', d))
    if coat:
        for k in ('under', 'guard', 'tail', 'whisk'):
            X = G[k + '_X']; n, m = X.shape[:2]; h = bpy.data.hair_curves.new('fur_' + k); h.add_curves([m] * n); h.position_data.foreach_set('vector', X.ravel()); attr(h, 'radius', G[k + '_r']); [attr(h, a, G[f'{k}_{a}'], 'CURVE') for a in ('rust', 'cream', 'rnd')]; h.materials.append(fur_mat(k)); O.append(link('fur_' + k, h))
    return O, P
