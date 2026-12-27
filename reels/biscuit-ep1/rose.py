"""Rose, across the street. Body and clothes from MakeHuman (CC0); the pinned-up silver hair and glasses are built here.
BLENDER_USER_RESOURCES=<mh>/buser python rose.py out.blend | test out"""
import sys, os, bpy, math, time, numpy as np
ARG = sys.argv[1:]; R_ = '/home/user/716-studio-os/reels/'; sys.path[:0] = [R_ + 'fall-cleanup', R_ + 'walts-stop/build3d']; sys.argv = ['x', 'p1', 'none']
import crew716 as C, people3 as P3
from crew716 import *
TEST = ARG[0] == 'test'; S = 1. if TEST else 10.; C.SCALE = S; P3.C.SCALE = S; K_ = 'r'
P3.NP[K_] = dict(P3.base, g=0., age=.95, mus=.42, w=.60, h=.42, race=(0, 0, 1), skin='old_caucasian_female', brow='eyebrow002', hair=dict(n=52000, col=(.50, .49, .47), grey=.35), suit='toigo_fisherman_sweater', tan=(1.02, .93, .87), ruddy=.55, freck=.25,
                 shape={'cheek/l-cheek-volume-incr': .35, 'cheek/r-cheek-volume-incr': .35, 'chin/chin-width-incr': .2, 'eyes/l-eye-bag-incr': .4, 'eyes/r-eye-bag-incr': .4, 'asym/asym-eye-1-r': .4, 'asym/asym-mouth-1-l': .4})
def knit(name, tint, d, sat=1.):
    """The photographed knit of the garment in a new colour, with the wool's own relief."""
    g = G(name); t = g.tex(tex_of('clothes/' + d, 'd')); l = g.n('ShaderNodeRGBToBW', {0: t.outputs[0]}).outputs[0]; s = g.rng(l, .03, .40, .35, 1.35); q = g.noise(30, 5, .6); s = g.m_('MULTIPLY', s, g.rng(q, .3, .7, .82, 1.12)); c = g.n('ShaderNodeVectorMath', {0: tint, 1: g.n('ShaderNodeCombineXYZ', {0: s, 1: s, 2: s}).outputs[0]}, operation='MULTIPLY').outputs[0]
    n = tex_of('clothes/' + d, 'n'); nb = g.n('ShaderNodeNormalMap', {'Color': g.tex(n, True).outputs[0], 'Strength': 1.6}).outputs[0] if n else None; return g.out(Base_Color=c, Roughness=.95, Specular_IOR_Level=.2, Sheen_Weight=.25, Sheen_Roughness=.5, Normal=g.bump(l, .5, .003 * S, g.bump(g.noise(520, 3, .7), .35, .0008 * S, nb)))
def build():
    P, b, rig, O, R0, rng = P3.person(K_); A = lambda p, t: H.add_mhclo_asset(f1(p), b, asset_type=t, subdiv_levels=1, material_type='MAKESKIN'); O['pants'] = A('clothes/toigo_wool_pants/*.mhclo', 'Clothes'); O['flats'] = A('clothes/toigo_ballet_flats/*.mhclo', 'Clothes'); O['boots'].hide_render = True
    for k in ('pants', 'flats'): o = O[k]; o.name = K_ + '_' + k; c = np.empty(len(o.data.vertices) * 3, 'f'); o.data.vertices.foreach_get('co', c); attr(o, 'rest', c, 'FLOAT_VECTOR'); o.data.shade_smooth(); R0[k] = c.reshape(-1, 3)
    tr = os.path.join(L.get_mpfb_data('targets')); X = 'expression/units/caucasian/'
    for k in ('mouth-open', 'mouth-corner-puller', 'mouth-parling', 'mouth-pursing', 'eye-left-closure', 'eye-right-closure', 'eye-left-slit', 'eye-right-slit', 'eyebrows-left-inner-up', 'eyebrows-right-inner-up'):
        f = os.path.join(tr, X + k + '.target.gz')
        if os.path.exists(f): T.load_target(b, f, weight=0.)
        else: print('NO TARGET', k)
    V = R0['body']; x, y, z = V.T; hb = rig.data.bones; body = group(b, 'body') > 0; eye = R0['eyes'].mean(0); ears = group(b, 'ears'); lw = group(b, 'lips'); mouth = (V * lw[:, None]).sum(0) / lw.sum(); hz = float(hb['head'].head_local.z); hd = body & (z > mouth[2] - .06) & (np.abs(x) < .13); print('eye', eye.round(3), 'mouth', mouth.round(3), 'top', V[hd][:, 2].max().round(3))
    attr(b, 'lipsm', lw); attr(b, 'tee', np.zeros(len(V))); attr(b, 'ruddy', (np.exp(-((np.abs(x) - .043) / .022) ** 2 - ((z - (mouth[2] + eye[2]) / 2) / .020) ** 2) + .6 * ears) * hd); coat(b, skin(P)); q = b.modifiers.new('sub', 'SUBSURF'); q.levels = 0; q.render_levels = 1
    coat(O['suit'], knit('sweater', (.52, .17, .19), 'toigo_fisherman_sweater')); coat(O['pants'], knit('wpants', (.13, .13, .15), 'toigo_wool_pants')); coat(O['flats'], plain('flats', (.10, .030, .035), .85, None, .4, 60, (.2, .16, .14, 1), .2, .2))
    hem = R0['suit'][:, 2].min(); vg = O['pants'].vertex_groups.new(name='low'); vg.add(np.nonzero(R0['pants'][:, 2] < hem + .05)[0].tolist(), 1., 'REPLACE'); q = O['pants'].modifiers.new('low', 'MASK'); q.vertex_group = 'low'
    so = O['suit'].modifiers.new('t', 'SOLIDIFY'); so.thickness = .006; so.offset = 1
    for q in O['eyes'].data.materials:
        p = next((n for n in q.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if p: p.inputs['Roughness'].default_value = .06; p.inputs['Coat Weight'].default_value = 1.; p.inputs['Coat Roughness'].default_value = .02
    # ---- silver hair combed back into a bun
    sc = group(b, 'scalp'); nr = np.empty(len(V) * 3, 'f'); q = b.data.copy(); q.vertices.foreach_set('co', V.astype('f').ravel()); q.update(); q.vertex_normals.foreach_get('vector', nr); nr = nr.reshape(-1, 3).astype(float); q.calc_loop_triangles(); t = np.empty(len(q.loop_triangles) * 3, 'i'); q.loop_triangles.foreach_get('vertices', t); t = t.reshape(-1, 3); t = t[hd[t].all(1)]; h = P['hair']; M = hairmat(h['col'], h['grey']); SS = []
    w = sc * (ears < .1); bs, ns = sample(V, nr, t, w, h['n'], rng); yM = y[hd].max(); top = V[hd][:, 2].max(); B = np.array([0, yM + .022, eye[2] + .058]); cen = np.array([0, (y[hd].mean()) + .015, eye[2] + .015]); s = np.linspace(0, 1, 11)[None, :, None]; nl = 90; lk = rng.integers(0, nl, len(bs)); e = B + rng.normal(0, .010, bs.shape); Q = bs[:, None] * (1 - s) + e[:, None] * s; u = Q - cen; rr = np.linalg.norm(u, axis=2, keepdims=True); r0 = np.linalg.norm(bs - cen, axis=1)[:, None, None]
    lay_ = rng.random(len(bs))[:, None, None]; wave = .0045 * np.sin(np.arctan2(bs[:, 0], bs[:, 2] - cen[2])[:, None, None] * 26 + s * 7) + .0035 * np.sin(np.arctan2(bs[:, 0], bs[:, 2] - cen[2])[:, None, None] * 61 + 2); pf = (.004 + .012 * lay_ + wave) * np.sin(np.pi * np.clip(s * .92 + .02, 0, 1)) ** .7; tgt = np.maximum(rr, r0 * (1 - s) + np.linalg.norm(e - cen, axis=1)[:, None, None] * s) + pf; Q = cen + u / rr * tgt; SS.append(strands('hair', Q, .000085, M))
    n = 15000; a = rng.uniform(0, 6.283, n); band = rng.uniform(-1, 1, n); s = np.linspace(0, 1, 14)[None]; th = a[:, None] + s * 1.9; ph = band[:, None] * 1.25 + .35 * np.sin(th * 2 + 1); r = (.036 + .004 * np.cos(ph * 9)) * (1 + rng.normal(0, .035, n)[:, None]); X_ = np.cos(th) * np.cos(ph) * r * 1.05; Z_ = np.sin(th) * np.cos(ph) * r; Y_ = np.sin(ph) * r * .72; SS.append(strands('bun', np.stack([X_, Y_ + B[1] + .012, Z_ + B[2] + .004], -1), .000085, M))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.031, location=B + [0, .012, .004]); o = bpy.context.object; o.name = K_ + '_buncore'; o.scale = (1, .72, 1); o.data.materials.append(plain('buncore', (.30, .29, .28), .8)); core = o
    n = 260; fs = sample(V, nr, t, w * (y < ymn(V, hd, eye) + .06), n, rng)[0]; k = np.linspace(0, 1, 9)[None]; sg = np.sign(fs[:, 0] + 1e-4)[:, None]; l = rng.uniform(.03, .075, n)[:, None]; SS.append(strands('wisps', np.stack([fs[:, :1] + sg * .010 * k + .006 * np.sin(k * 5 + fs[:, :1] * 300), fs[:, 1:2] - .012 * np.sin(k * 3.1) + .01 * k, fs[:, 2:] + .008 * np.sin(k * 3.14) - l * k ** 1.4], -1), .00006, M))
    bv = R0['brow']; sd = np.sign(bv[:, 0]); BB = []; MB = hairmat((.30, .27, .25), .3)
    for s_ in (-1, 1):
        q = bv[sd == s_]; n = 420; uu = rng.random(n); xs = np.abs(q[:, 0]); XX = xs.min() + (xs.max() - xs.min()) * uu; kk = np.array([[np.mean(q[np.argsort(np.abs(xs - a_))[:14], j]) for j in (1, 2)] for a_ in XX]); p0 = np.c_[s_ * XX, kk[:, 0], kk[:, 1] - rng.uniform(-.3, .5, n) * .005]; j = ((p0[:, None] - V[hd][None]) ** 2).sum(-1).argmin(1); p0[:, 1] = V[hd][j][:, 1] + .0005; g_ = np.c_[s_ * (.5 + .5 * uu), -.30 * np.ones(n), .7 - 1.0 * uu] + rng.normal(0, .15, (n, 3)); g_ /= np.linalg.norm(g_, axis=1)[:, None]; tt = np.linspace(0, 1, 4)[None, :, None]; BB.append(p0[:, None] + g_[:, None] * tt * rng.uniform(.004, .008, n)[:, None, None])
    SS.append(strands('brows', np.concatenate(BB), .00005, MB)); O['brow'].hide_render = True
    # ---- glasses: thin rounded frames resting on the nose
    ev_ = R0['eyes']; gx = np.abs(ev_[:, 0]).mean(); gy = ev_[:, 1].min() - .012; ex = np.abs(V[ears > .5][:, 0]).max(); ey = V[ears > .5][:, 1].mean(); G_ = []
    fm = bpy.data.materials.new('frame'); fm.use_nodes = True; q = fm.node_tree.nodes['Principled BSDF']; q.inputs['Base Color'].default_value = (.16, .055, .030, 1); q.inputs['Roughness'].default_value = .18; q.inputs['Coat Weight'].default_value = .6
    def wire(pts, r, cyc=False):
        cu = bpy.data.curves.new('gl', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 4; sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1); [setattr(p, 'co', (*c, 1)) for p, c in zip(sp.points, pts)]; sp.use_cyclic_u = cyc; o = bpy.data.objects.new(K_ + '_gl', cu); bpy.context.scene.collection.objects.link(o); cu.materials.append(fm); return o
    a = np.linspace(0, 6.283, 48, endpoint=False); sq = lambda v, k: np.sign(v) * np.abs(v) ** k
    for s_ in (-1, 1): xx = s_ * (gx + .002) + .0245 * sq(np.cos(a), .8); G_.append(wire(np.c_[xx, gy + .012 * (np.abs(xx) / .06) ** 2, eye[2] - .004 + .0195 * sq(np.sin(a), .85)], .0016, True)); G_.append(wire([(s_ * (gx + .0265), gy + .013, eye[2] + .006), (s_ * (ex - .010), ey - .02, eye[2] + .008), (s_ * (ex - .012), ey + .004, eye[2] - .010)], .0015))
    G_.append(wire([(-.0095, gy + .001, eye[2] - .001), (0, gy - .003, eye[2] + .003), (.0095, gy + .001, eye[2] - .001)], .0016))
    for o in SS: o.name = K_ + '_' + o.name if not o.name.startswith(K_ + '_') else o.name
    [P3.on_head(rig, o) for o in SS + G_ + [core]]
    zt = float(hb['neck_01'].head_local.z); hand = sum(group(b, n) for n in [g.name for g in b.vertex_groups] if n.startswith(('hand_', 'index', 'middle', 'ring', 'pinky', 'thumb'))); vgp = b.vertex_groups.new(name='show'); foot = sum(group(b, n) for n in [g.name for g in b.vertex_groups] if n.startswith(('foot_', 'ball_'))); vgp.add(np.nonzero(body & ((z > zt - .05) & (np.abs(x) < .12) | (hand > .3) | (foot > .5)))[0].tolist(), 1., 'REPLACE')
    for q in b.modifiers:
        if q.type == 'MASK' and q.name.startswith('Hide'): q.vertex_group = 'show'
        elif q.type == 'MASK': q.show_render = q.show_viewport = False
    rig['eye'] = [float(a) for a in eye]; return rig, O, eye, float(top)
def ymn(V, hd, eye): return V[hd & (V[:, 2] > eye[2] + .02)][:, 1].min()
if __name__ == '__main__':
    t0 = time.time(); rig, O, eye, top = build(); print('built', round(time.time() - t0, 1), 'top', round(top, 3), [(q.name, q.vertex_group) for q in O['body'].modifiers if q.type == 'MASK'])
    if TEST: K = O['body'].data.shape_keys.key_blocks; [setattr(K[k], 'value', v) for k, v in (('mouth-corner-puller', .8), ('eye-left-slit', .35), ('eye-right-slit', .35), ('mouth-parling', .3)) if k in K]
    if TEST: sc = world((300, 460), 12); shot(sc, (0, 0, top * .52), top * 2.4, .55, .05, 50, ARG[1] + '_f.png'); shot(sc, (0, 0, top * .52), top * 2.4, 2.75, .12, 50, ARG[1] + '_b.png'); shot(sc, (0, 0, top * .93), top * .45, .4, .03, 50, ARG[1] + '_h.png'); shot(sc, (0, 0, top * .93), top * .45, 2.0, .10, 50, ARG[1] + '_s.png'); print('done')
    else: bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(ARG[0]))
