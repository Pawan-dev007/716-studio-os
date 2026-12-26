"""Builds the three crew members from MakeHuman (CC0) bodies, skins and clothes and saves one .blend each.
Run: BLENDER_USER_RESOURCES=<mh>/buser python crew716.py a|b|c out.blend [test.png]   Units: metres, facing -y."""
import bpy, sys, os, math, glob, time, numpy as np, addon_utils
addon_utils.enable('bl_ext.user_default.mpfb', default_set=True)
from bl_ext.user_default.mpfb.services.humanservice import HumanService as H
from bl_ext.user_default.mpfb.services.targetservice import TargetService as T
from bl_ext.user_default.mpfb.services.locationservice import LocationService as L
from mathutils import Matrix, Vector
D = L.get_user_data(); LOGO = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'snow-day-3d', 'assets', 'logo.png')
f1 = lambda p: sorted(glob.glob(os.path.join(D, p)))[0]
PEOPLE = {
 'a': dict(g=1., age=.70, mus=.60, w=.66, h=.52, race=(0, 0, 1), skin='middleage_caucasian_male', brow='eyebrow006', top=(.017, .080, .028), jeans=(.62, .74, 1.0), suit='male_casualsuit01',
           beard=dict(n=26000, l=.013, col=(.050, .027, .015), grey=.16), hair=dict(n=22000, l=.018, col=(.040, .023, .013), grey=.14), brows=(.075, .045, .028), freck=.35, ruddy=.60, tan=(.90, .77, .68), eyes='bluegreen',
           shape={'chin/chin-width-incr': .5, 'nose/nose-scale-horiz-incr': .35, 'nose/nose-hump-incr': .4, 'cheek/l-cheek-volume-incr': .35, 'cheek/r-cheek-volume-incr': .3, 'asym/asym-jaw-1-l': .5, 'asym/asym-nose-2-r': .5, 'asym/asym-eye-3-l': .4, 'eyes/l-eye-bag-incr': .5, 'eyes/r-eye-bag-incr': .5}),
 'b': dict(g=1., age=.56, mus=.72, w=.50, h=.62, race=(1, 0, 0), skin='mindfront_skin_male_african_middleage', brow='eyebrow008', top=(.017, .080, .028), jeans=(.50, .50, .55), suit='male_casualsuit01',
           beard=dict(n=16000, l=.0045, col=(.012, .010, .009), grey=.0), hair=dict(n=26000, l=.0045, col=(.012, .010, .009), grey=0.), brows=(.012, .010, .009), freck=.12, ruddy=.15, tan=(.92, .92, .92), eyes='brown',
           shape={'chin/chin-prominent-incr': .3, 'cheek/l-cheek-bones-incr': .4, 'cheek/r-cheek-bones-incr': .4, 'asym/asym-mouth-1-l': .5, 'asym/asym-brown-1-r': .5, 'head/head-oval': .4}),
 'c': dict(g=0., age=.60, mus=.56, w=.56, h=.50, race=(0, .12, .88), skin='middleage_caucasian_female', brow='eyebrow002', top=(.017, .080, .028), jeans=(.66, .80, 1.1), suit='male_casualsuit01',
           beard=None, hair=dict(n=24000, l=.05, col=(.040, .018, .009), grey=.02, tail=True), brows=(.050, .028, .018), freck=.7, ruddy=.45, tan=(.93, .82, .74), eyes='brownlight',
           shape={'nose/nose-scale-horiz-incr': .25, 'cheek/l-cheek-volume-incr': .4, 'cheek/r-cheek-volume-incr': .4, 'asym/asym-eye-1-r': .5, 'asym/asym-nose-3-l': .5, 'asym/asym-mouth-2-r': .5, 'chin/chin-width-incr': .3}),
}

# ---------------------------------------------------------------- materials
class G:
    def __init__(s, name):
        s.m = bpy.data.materials.new(name); s.m.use_nodes = True; s.N, s.L = s.m.node_tree.nodes, s.m.node_tree.links; s.b = s.N['Principled BSDF']
    def n(s, t, ins={}, **kw):
        q = s.N.new(t)
        for k, v in kw.items(): setattr(q, k, v)
        for k, v in ins.items(): s.set(q.inputs[k], v)
        return q
    def set(s, i, v): s.L.new(v, i) if isinstance(v, bpy.types.NodeSocket) else setattr(i, 'default_value', v)
    def m_(s, op, a, b=0., c=0.): q = s.n('ShaderNodeMath', operation=op); s.set(q.inputs[0], a); s.set(q.inputs[1], b); s.set(q.inputs[2], c); return q.outputs[0]
    def rng(s, v, a, b, c=0., d=1.): q = s.n('ShaderNodeMapRange'); [s.set(q.inputs[i], x) for i, x in enumerate((v, a, b, c, d))]; return q.outputs[0]
    def mix(s, f, a, b, mode='MIX'): q = s.n('ShaderNodeMix', data_type='RGBA', blend_type=mode); s.set(q.inputs[0], f); s.set(q.inputs[6], a); s.set(q.inputs[7], b); return q.outputs[2]
    def at(s, name): q = s.n('ShaderNodeAttribute', attribute_name=name); return q
    def noise(s, sc, det=4, r=.6, v=None): q = s.n('ShaderNodeTexNoise', {'Scale': sc, 'Detail': det, 'Roughness': r}); s.L.new(v or s.at('rest').outputs['Vector'], q.inputs['Vector']); return q.outputs[0]
    def tex(s, path, nc=False, uv=None):
        i = bpy.data.images.load(path, check_existing=True); q = s.n('ShaderNodeTexImage', image=i)
        if nc: i.colorspace_settings.name = 'Non-Color'
        if uv is not None: s.L.new(uv, q.inputs[0])
        return q
    def bump(s, h, st, dist, prev=None): q = s.n('ShaderNodeBump', {'Height': h, 'Strength': st, 'Distance': dist}); prev and s.L.new(prev, q.inputs['Normal']); return q.outputs[0]
    def out(s, **kw): [s.set(s.b.inputs[k.replace('_', ' ')], v) for k, v in kw.items()]; return s.m
def tex_of(d, *keys):
    F = [f for f in glob.glob(os.path.join(D, d, '*')) if f.lower().endswith(('.png', '.jpg', '.jpeg'))]
    for f in F:
        n = os.path.basename(f).lower(); nrm = 'norm' in n or 'nrm' in n; sp = 'spec' in n; ao = n.endswith('_ao.png')
        k = 'n' if nrm else 's' if sp else 'ao' if ao else 'd'
        if k == keys[0]: return f
def skin(P):
    g = G('skin'); d = 'skins/' + P['skin']; c = g.tex(tex_of(d, 'd')).outputs[0]; pores = g.noise(1500, 3, .7); blot = g.noise(38, 4, .6); fr = g.noise(420, 2, .5); red = g.at('ruddy').outputs['Fac']
    c = g.mix(g.rng(blot, .35, .7, 0., .22), c, (.62, .40, .33, 1), 'MULTIPLY'); c = g.mix(g.m_('MULTIPLY', red, P['ruddy']), c, (.86, .42, .36, 1), 'MULTIPLY')
    c = g.mix(g.m_('MULTIPLY', g.rng(fr, .62, .72), P['freck']), c, (.52, .30, .20, 1), 'MULTIPLY'); nrm = None; n = tex_of(d, 'n')
    if n: q = g.n('ShaderNodeNormalMap', {'Color': g.tex(n, True).outputs[0], 'Strength': .8}); nrm = q.outputs[0]
    lips = g.at('lipsm').outputs['Fac']; r = g.rng(g.noise(60, 5, .7), .3, .7, .40, .56); r = g.m_('SUBTRACT', r, g.m_('MULTIPLY', lips, .12))
    c = g.mix(g.m_('MULTIPLY', lips, .35), c, (.72, .38, .36, 1), 'MULTIPLY')
    te = g.at('tee').outputs['Fac']; kn = g.n('ShaderNodeTexWave', {'Scale': 900., 'Distortion': .5}); g.L.new(g.at('rest').outputs['Vector'], kn.inputs['Vector']); c = g.mix(1., c, (*P['tan'], 1), 'MULTIPLY'); c = g.mix(te, c, g.mix(g.rng(g.noise(40, 4), .3, .7, 0., .4), (.30, .30, .31, 1), (.20, .20, .21, 1))); r = g.m_('MAXIMUM', r, g.m_('MULTIPLY', te, .92)); pores = g.m_('ADD', pores, g.m_('MULTIPLY', te, kn.outputs[1]))
    return g.out(Base_Color=c, Roughness=r, Specular_IOR_Level=.42, Subsurface_Weight=.22 if P['race'][0] < .5 else .10, Subsurface_Radius=(1., .32, .16), Subsurface_Scale=.012 * SCALE, Normal=g.bump(pores, .22, .0006 * SCALE, g.bump(g.noise(260, 4, .7), .25, .0012 * SCALE, nrm)))
def print_(g, c, cx, cz, w, side, keep=.86):
    """Prints the logo in one light colour, flat from the front or back, using the rest position."""
    p = g.n('ShaderNodeSeparateXYZ', {0: g.at('rest').outputs['Vector']}).outputs; h = w * .795; u = g.m_('DIVIDE', g.m_('SUBTRACT', p[0], cx), w * (1 if side < 0 else -1)); v = g.m_('DIVIDE', g.m_('SUBTRACT', p[2], cz), h)
    uv = g.n('ShaderNodeCombineXYZ', {0: g.m_('ADD', u, .5), 1: g.m_('ADD', v, .5)}).outputs[0]; t = g.tex(LOGO, uv=uv); t.extension = 'CLIP'; hsv = g.n('ShaderNodeSeparateColor', {0: t.outputs[0]}); 
    # the bar with LAWN CARE stays readable: letters are cut out of the light bar
    white = g.m_('GREATER_THAN', hsv.outputs[2], .55); a = g.m_('MULTIPLY', t.outputs[1], g.m_('SUBTRACT', 1., white)); a = g.m_('MULTIPLY', a, g.m_('LESS_THAN' if side < 0 else 'GREATER_THAN', p[1], 0.))
    wear = g.rng(g.noise(900, 3, .8), .30, .45, .55, 1.); return g.mix(g.m_('MULTIPLY', g.m_('MULTIPLY', a, keep), wear), c, (.80, .82, .76, 1)), a
def cloth(P, zc):
    g = G('suit'); d = 'clothes/' + P['suit']; tx = g.tex(tex_of(d, 'd')); lum = g.n('ShaderNodeRGBToBW', {0: tx.outputs[0]}).outputs[0]; top = g.at('top').outputs['Fac']; ao = tex_of(d, 'ao')
    if ao: lum = g.m_('MULTIPLY', lum, g.rng(g.tex(ao, True).outputs[0], 0., 1., .45, 1.))
    k = g.n('ShaderNodeMix', data_type='FLOAT'); g.set(k.inputs[0], top); g.set(k.inputs[2], 1.); g.set(k.inputs[3], 1.)
    shade = g.rng(lum, .02, .16, .42, 1.12); hv = lambda col: g.n('ShaderNodeVectorMath', {0: col, 1: g.n('ShaderNodeCombineXYZ', {0: shade, 1: shade, 2: shade}).outputs[0]}, operation='MULTIPLY').outputs[0]
    dirt = g.rng(g.noise(9, 6, .7), .45, .75, 0., .35); dust = g.rng(g.n('ShaderNodeSeparateXYZ', {0: g.at('rest').outputs['Vector']}).outputs[2], .05, .55, .55, 0.)
    green = hv(P['top']); green, a1 = print_(g, green, 0., zc - .02, .27, 1); green, a2 = print_(g, green, .092, zc + .03, .085, -1)
    jeans = g.mix(1., tx.outputs[0], (*P['jeans'], 1), 'MULTIPLY'); c = g.mix(top, jeans, green); c = g.mix(g.m_('MULTIPLY', dirt, .5), c, (.16, .115, .07, 1)); c = g.mix(g.m_('MULTIPLY', dust, g.rng(g.noise(30, 5, .7), .4, .65)), c, (.17, .12, .075, 1))
    n = tex_of(d, 'n'); q = g.n('ShaderNodeNormalMap', {'Color': g.tex(n, True).outputs[0], 'Strength': 1.25}).outputs[0] if n else None
    w1 = g.n('ShaderNodeTexWave', {'Scale': 700., 'Distortion': .6}, bands_direction='DIAGONAL'); g.L.new(g.at('rest').outputs['Vector'], w1.inputs['Vector']); fold = g.noise(16, 5, .62)
    nb = g.bump(w1.outputs[1], .25, .0008 * SCALE, g.bump(fold, .75, .016 * SCALE, g.bump(g.noise(48, 4, .6), .25, .003 * SCALE, q))); return g.out(Base_Color=c, Roughness=.88, Specular_IOR_Level=.22, Sheen_Weight=.04, Sheen_Roughness=.5, Normal=nb)
def plain(name, col, rough, tex=None, nz=.4, sc=60, wear=(.2, .16, .10, 1), spec=.35, wearamt=.35, weave=0, normal=None, logo=None):
    g = G(name); c = (*col, 1)
    if tex: lum = g.n('ShaderNodeRGBToBW', {0: g.tex(tex).outputs[0]}).outputs[0]; s = g.rng(lum, .0, .5, .55, 1.5); c = g.n('ShaderNodeVectorMath', {0: col, 1: g.n('ShaderNodeCombineXYZ', {0: s, 1: s, 2: s}).outputs[0]}, operation='MULTIPLY').outputs[0]
    n = g.noise(sc, 6, .7); c = g.mix(g.rng(n, .45, .75, 0., wearamt), c, wear); q = g.n('ShaderNodeNormalMap', {'Color': g.tex(normal, True).outputs[0]}).outputs[0] if normal else None
    if logo: c, _ = print_(g, c, *logo, -1, .95)
    nb = g.bump(n, nz, .004 * SCALE, q)
    if weave: w = g.n('ShaderNodeTexWave', {'Scale': weave, 'Distortion': .3}, bands_direction='DIAGONAL'); g.L.new(g.at('rest').outputs['Vector'], w.inputs['Vector']); nb = g.bump(w.outputs[1], .3, .0008 * SCALE, nb)
    return g.out(Base_Color=c, Roughness=rough, Specular_IOR_Level=spec, Normal=nb)
def hairmat(col, grey):
    g = G('hair'); r = g.n('ShaderNodeHairInfo').outputs['Random']; c = g.mix(g.rng(r, 0., 1., .0, .5), (*col, 1), (*[x * 1.9 for x in col], 1)); c = g.mix(g.m_('LESS_THAN', g.m_('FRACT', g.m_('MULTIPLY', r, 17.3)), grey), c, (.42, .40, .37, 1))
    h = g.n('ShaderNodeBsdfHairPrincipled', parametrization='COLOR', model='CHIANG'); h.inputs['Roughness'].default_value = .32; h.inputs['Radial Roughness'].default_value = .6; g.L.new(c, h.inputs['Color']); g.L.new(h.outputs[0], g.N['Material Output'].inputs[0]); return g.m
SCALE = 10.         # the crew stands in the yard at 10 units per metre, and Cycles measures bumps and skin depth in world units

# ---------------------------------------------------------------- mesh helpers
def ev(o):
    dg = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(dg); me = e.to_mesh(); n = len(me.vertices); v, m = np.empty(n * 3, 'f'), np.empty(n * 3, 'f'); me.vertices.foreach_get('co', v); me.vertex_normals.foreach_get('vector', m)
    me.calc_loop_triangles(); t = np.empty(len(me.loop_triangles) * 3, 'i'); me.loop_triangles.foreach_get('vertices', t); e.to_mesh_clear(); return v.reshape(-1, 3).astype(float), m.reshape(-1, 3).astype(float), t.reshape(-1, 3)
def group(o, name):
    i = o.vertex_groups[name].index; return np.array([next((g.weight for g in v.groups if g.group == i), 0.) for v in o.data.vertices])
def attr(o, name, val, typ='FLOAT'): a = o.data.attributes.new(name, typ, 'POINT'); a.data.foreach_set('vector' if typ == 'FLOAT_VECTOR' else 'value', np.asarray(val, 'f').ravel())
def coat(o, m): o.data.materials.clear(); o.data.materials.append(m)
def curves(name, base, nor, L_, rad, down, stand, spread, m, rng, seg=5, clump=0.):
    n = len(base); g = nor * stand + np.asarray(down) + rng.normal(0, spread, (n, 3)); g /= np.linalg.norm(g, axis=1, keepdims=True); d2 = g + np.asarray(down) * .8; d2 /= np.linalg.norm(d2, axis=1, keepdims=True); t = np.linspace(0, 1, seg)[None, :, None]
    ln = (L_ * rng.uniform(.55, 1.15, n))[:, None, None]; P = base[:, None] + g[:, None] * t * ln * .6 + d2[:, None] * t ** 1.6 * ln * .4; return strands(name, P, rad, m)
def strands(name, P, rad, m):
    n, s = P.shape[:2]; h = bpy.data.hair_curves.new(name); h.add_curves([s] * n); h.position_data.foreach_set('vector', P.astype('f').ravel()); r = h.attributes.get('radius') or h.attributes.new('radius', 'FLOAT', 'POINT'); r.data.foreach_set('value', np.tile(rad * np.linspace(1, .25, s) ** .7, n).astype('f'))
    o = bpy.data.objects.new(name, h); bpy.context.scene.collection.objects.link(o); h.materials.append(m); return o
def sample(v, nr, t, w, n, rng):
    a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]; ar = np.linalg.norm(np.cross(b - a, c - a), axis=1) * w[t].mean(1); i = rng.choice(len(t), n, p=ar / ar.sum()); q = rng.random((n, 2)); f = q.sum(1) > 1; q[f] = 1 - q[f]
    k = np.c_[1 - q.sum(1), q][:, :, None]; return (v[t[i]] * k).sum(1), (nr[t[i]] * k).sum(1)

def build(key):
    P = PEOPLE[key]; [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; rng = np.random.default_rng(ord(key)); m = T.get_default_macro_info_dict()
    m.update(gender=P['g'], age=P['age'], muscle=P['mus'], weight=P['w'], height=P['h'], proportions=.62); m['race'] = dict(zip(('african', 'asian', 'caucasian'), P['race'])); b = H.create_human(macro_detail_dict=m)
    race = 'african' if P['race'][0] > .5 else 'caucasian'; ex = {f'expression/units/{race}/mouth-corner-puller': .32, f'expression/units/{race}/eye-left-slit': .30, f'expression/units/{race}/eye-right-slit': .24, f'expression/units/{race}/eyebrows-left-inner-up': .12}
    tr = os.path.join(L.get_mpfb_data('targets'))
    for k, w in {**P['shape'], **ex}.items():
        f = os.path.join(tr, k + '.target.gz')
        if os.path.exists(f): T.load_target(b, f, weight=w)
        else: print('NO TARGET', k)
    rig = H.add_builtin_rig(b, 'game_engine'); A = lambda p, t, s=1: H.add_mhclo_asset(f1(p), b, asset_type=t, subdiv_levels=s, material_type='MAKESKIN')
    eyes = A('eyes/high-poly/*.mhclo', 'Eyes'); brow = A('eyebrows/%s/*.mhclo' % P['brow'], 'Eyebrows'); lash = A('eyelashes/eyelashes02/*.mhclo', 'Eyelashes'); suit = A(f"clothes/{P['suit']}/*.mhclo", 'Clothes'); gl = A('clothes/toigo_gloves_short/*.mhclo', 'Clothes'); boot = A('clothes/toigo_ankle_boots_male/*.mhclo', 'Clothes'); cap = A('clothes/toigo_maga_hat/*.mhclo', 'Clothes')
    O = dict(body=b, eyes=eyes, brow=brow, lash=lash, suit=suit, gloves=gl, boots=boot, cap=cap); print({k: (o.name, len(o.data.vertices), [q.type + ':' + q.name for q in o.modifiers]) for k, o in O.items()})
    for k, o in O.items(): o.name = f'{key}_{k}'; [setattr(p, 'use_smooth', True) for p in o.data.polygons]
    rig.name = key + '_rig'
    # rest position on every mesh, so paint and weave stay on the cloth when it moves
    for o in list(O.values()):
        n = len(o.data.vertices); c = np.empty(n * 3, 'f')
        (o.data.shape_keys and bpy.context.view_layer.update())
        if o.data.shape_keys:
            K = o.data.shape_keys.key_blocks; B0 = np.empty(n * 3, 'f'); K[0].data.foreach_get('co', B0); c = B0.copy()
            for q in K[1:]: z = np.empty(n * 3, 'f'); q.data.foreach_get('co', z); c += (z - B0) * q.value
        else: o.data.vertices.foreach_get('co', c)
        O[o.name[2:] + '_v'] = c.reshape(-1, 3); attr(o, 'rest', c, 'FLOAT_VECTOR')
    V = O['body_v']; hb = rig.data.bones; head = np.array(hb['head'].head_local); eye = O['eyes_v'].mean(0); lw = group(b, 'lips'); mouth = (V * lw[:, None]).sum(0) / lw.sum(); front = V[:, 1] < eye[1] + .005; body = group(b, 'body') > 0
    hd = body & (V[:, 2] > mouth[2] - .10) & (np.abs(V[:, 0]) < .13); chin = V[hd & (np.abs(V[:, 0]) < .012) & (V[:, 1] < eye[1] + .016) & (V[:, 2] < mouth[2])]; cz = chin[:, 2].min(); print('eye', eye.round(3), 'mouth', mouth.round(3), 'chin', round(cz, 3)); ez, mz = eye[2], mouth[2]; nose = V[hd][V[hd][:, 1].argmin()]
    attr(b, 'lipsm', lw); r_ = np.exp(-((np.abs(V[:, 0]) - .043) / .022) ** 2 - ((V[:, 2] - (mz + ez) / 2 - .002) / .020) ** 2) + np.exp(-(V[:, 0] / .014) ** 2 - ((V[:, 2] - nose[2]) / .016) ** 2) + .8 * group(b, 'ears'); attr(b, 'ruddy', r_ * hd)
    coat(b, skin(P)); sub = b.modifiers.new('sub', 'SUBSURF'); sub.levels = 0; sub.render_levels = 1
    # the shoes that come with the suit are taken off, the shirt is told apart from the jeans
    # (they share one mesh, so this goes by where each face lies on the texture)
    me = suit.data; uv = np.empty(len(me.loops) * 2, 'f'); me.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); f = np.empty(len(me.polygons), 'i'); me.polygons.foreach_get('loop_start', f); fu, fv = uv[f, 0], 1 - uv[f, 1]
    jeans = (fu > .355) & (fu < .715); shf = (fu < .32) & (fv < .305) | (fu > .715) & (fu < .89) & (fv > .11) & (fv < .20); a_ = me.attributes.new('top', 'FLOAT', 'FACE'); a_.data.foreach_set('value', (~jeans & ~shf).astype('f')); shoe = np.ones(len(me.vertices), bool)
    for i in np.nonzero(~shf)[0]: shoe[list(me.polygons[i].vertices)] = False
    print('jeans', jeans.mean().round(2), 'shoe', shoe.mean().round(2))
    vg = suit.vertex_groups.new(name='keep'); vg.add(np.nonzero(~shoe)[0].tolist(), 1., 'REPLACE'); mk = suit.modifiers.new('noshoe', 'MASK'); mk.vertex_group = 'keep'
    chest = float(hb['spine_03'].tail_local.z) - .03; coat(suit, cloth(P, chest)); so = suit.modifiers.new('thick', 'SOLIDIFY'); so.thickness = .0025; so.offset = 1
    coat(gl, plain('gloves', (.30, .19, .085), .82, None, .5, 45, (.07, .05, .035, 1), .3, .6, 0)); coat(boot, plain('boots', (.115, .058, .026), .62, None, .5, 30, (.17, .125, .08, 1), .4, .7, 0, tex_of('clothes/toigo_ankle_boots_male', 'n')))
    cv = O['cap_v']; coat(cap, plain('cap', (.020, .105, .032), .9, None, .25, 40, (.10, .075, .05, 1), .2, .25, 900, None, (0., cv[:, 2].min() + (cv[:, 2].max() - cv[:, 2].min()) * .66, .085))); so = cap.modifiers.new('t', 'SOLIDIFY'); so.thickness = .002
    # eyes: keep the photo iris, add a clear wet layer
    for q in eyes.data.materials:
        p = next((n for n in q.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if p: p.inputs['Roughness'].default_value = .06; p.inputs['Coat Weight'].default_value = 1.; p.inputs['Coat Roughness'].default_value = .02; p.inputs['Specular IOR Level'].default_value = .5; bc = p.inputs['Base Color']; k = bc.links and bc.links[0].from_socket; mx = q.node_tree.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1.; mx.inputs[7].default_value = (.66, .62, .60, 1); k and (q.node_tree.links.new(k, mx.inputs[6]), q.node_tree.links.new(mx.outputs[2], bc))
    # ---- hair, brows, beard: real strands on the head bone
    x, y, z = V.T; v, nr, t = V, None, None; me = b.data; nr = np.empty(len(V) * 3, 'f'); q = me.copy(); q.shape_key_clear() if hasattr(q, 'shape_key_clear') else None; q.vertices.foreach_set('co', V.astype('f').ravel()); q.update(); q.vertex_normals.foreach_get('vector', nr); nr = nr.reshape(-1, 3).astype(float); q.calc_loop_triangles(); t = np.empty(len(q.loop_triangles) * 3, 'i'); q.loop_triangles.foreach_get('vertices', t); t = t.reshape(-1, 3); t = t[hd[t].all(1)]
    S = []; ears = group(b, 'ears'); sc = group(b, 'scalp'); print('scalp', sc.sum(), 'ears', ears.sum())
    if P['hair']:
        h = P['hair']; w = sc * (ears < .1); cb = np.array([cv[np.argsort(np.linalg.norm(cv[:, :2] - p[:2], axis=1))[:25], 2].min() for p in V[hd]]); lid = np.full(len(V), 9.); lid[hd] = cb; w = w * (z < lid + .012); M = hairmat(h['col'], h['grey'])
        if not h.get('tail'): bs, ns = sample(v, nr, t, w, h['n'], rng); S.append(curves('hair', bs, ns, h['l'], .00006, (0, .25, -.75) if h['l'] > .01 else (0, 0, -.1), .5, .18, M, rng))
        else:       # combed back into a ponytail that leaves the cap at the back
            bs, ns = sample(v, nr, t, w, h['n'], rng); C = np.array([0, y[hd].max() + .012, ez - .004]); s = np.linspace(0, 1, 9)[None, :, None]; cen = np.array([0, y[hd].mean() + .02, ez + .02]); e = C + rng.normal(0, .006, bs.shape); Q = bs[:, None] * (1 - s) + e[:, None] * s; r0 = np.linalg.norm(bs - cen, axis=1)[:, None, None]
            u = Q - cen; rr = np.linalg.norm(u, axis=2, keepdims=True); tgt = np.maximum(rr, r0 * (1 - s) + np.linalg.norm(e - cen, axis=1)[:, None, None] * s + .004 * np.sin(np.pi * s)); Q = cen + u / rr * tgt; S.append(strands('hair', Q, .00007, M)); n = 5000; a = rng.uniform(0, 6.283, n); rd = np.sqrt(rng.random(n)); s = np.linspace(0, 1, 12); L0 = rng.uniform(.15, .23, n)
            wd = .010 + .016 * np.sin(np.pi * np.clip(s * 1.05, 0, 1)) ** .8; X = (np.cos(a) * rd)[:, None] * wd + .006 * np.sin(s * 5 + a[:, None]); Y = C[1] + (np.sin(a) * rd)[:, None] * wd + .055 * np.sin(np.clip(s * 1.7, 0, 1) * np.pi / 2) - .02 * s; Z = C[2] + .012 * np.sin(np.pi * np.clip(s * 3, 0, 1)) - L0[:, None] * s ** 1.25; S.append(strands('tail', np.stack([X, Y, Z], -1), .00007, M))
    if P['beard']:
        h = P['beard']; ax = np.abs(x); ec = V[(ears > .5)]; ey = ec[:, 1].mean(); ex_ = np.abs(ec[:, 0]).mean(); line = mz + .010 + (ez - mz) * .55 * np.clip((ax - .035) / (ex_ - .035), 0, 1) ** 1.5
        lo = np.clip((z - (cz - .028)) / .02, 0, 1); w = np.clip((line - z) / .010, 0, 1) * lo * (y < ey - .010) * (nr[:, 2] < .75); w = np.maximum(w, np.clip((nose[2] - .009 - z) / .003, 0, 1) * np.clip((.036 - ax) / .010, 0, 1) * (z > mz) * (y < eye[1])); lipd = np.sqrt((x / .027) ** 2 + ((z - mz) / .0105) ** 2)
        w = w * np.clip((lipd - 1) / .25, 0, 1) * (1 - np.clip(lw * 3, 0, 1)) * hd; w *= 1 - .55 * np.exp(-((ax - .020) / .007) ** 2 - ((z - mz + .017) / .006) ** 2); bs, ns = sample(v, nr, t, w, h['n'], rng); S.append(curves('beard', bs, ns, h['l'], .000075, (0, -.05, -.55), .75, .25, hairmat(h['col'], h['grey']), rng))
    bv = O['brow_v']; sd = np.sign(bv[:, 0]); M = hairmat(P['brows'], .05 if P['beard'] and P['beard']['grey'] else 0.); BB = []
    for s_ in (-1, 1):
        q = bv[sd == s_]; n = 520; u = rng.random(n); xs = np.abs(q[:, 0]); o_ = np.argsort(xs); X = xs.min() + (xs.max() - xs.min()) * u; k = np.array([[np.mean(q[np.argsort(np.abs(xs - a))[:14], j]) for j in (1, 2)] for a in X]); zz = np.array([np.ptp(q[np.argsort(np.abs(xs - a))[:14], 2]) for a in X])
        p0 = np.c_[s_ * X, k[:, 0], k[:, 1] - rng.uniform(-.35, .5, n) * np.clip(zz, .004, .009)]; j = ((p0[:, None] - V[hd][None]) ** 2).sum(-1).argmin(1); p0[:, 1] = V[hd][j][:, 1] + .0005; g_ = np.c_[s_ * (.5 + .5 * u), -.30 * np.ones(n), .75 - 1.0 * u] + rng.normal(0, .15, (n, 3)); g_ /= np.linalg.norm(g_, axis=1)[:, None]; tt = np.linspace(0, 1, 4)[None, :, None]; BB.append(p0[:, None] + g_[:, None] * tt * rng.uniform(.005, .009, n)[:, None, None])
    S.append(strands('brows', np.concatenate(BB), .00005, M)); brow.hide_render = True
    hm = hb["head"].matrix_local.copy(); hm.translation = hb['head'].tail_local
    for o in S: o.name = f'{key}_{o.name}'; o.parent = rig; o.parent_type = 'BONE'; o.parent_bone = 'head'; o.matrix_parent_inverse = hm.inverted()
    # skin hidden under the clothes would poke through when he bends
    bm = b.vertex_groups.new(name='show'); cl = float(hb['clavicle_l'].head_local.z); sh = hd | (z > cl - .16) & (np.abs(x) < .115) & ((y < 0) | (z > cl + .02)); attr(b, 'tee', np.clip((cl + .030 - .10 * np.clip(y + .06, 0, .1) * -1 - z) / .004, 0, 1)); bm.add(np.nonzero(sh & body)[0].tolist(), 1., 'REPLACE')
    for q in b.modifiers:
        if q.type == 'MASK' and q.name.startswith('Hide'): q.vertex_group = 'show'
        elif q.type == 'MASK' and ('hat' in q.name.lower() or 'hat' in (q.vertex_group or '').lower()): q.show_render = q.show_viewport = False
    rig['eye'] = [float(a) for a in eye]; rig['ear'] = [float(np.abs(V[ears > .5][:, 0]).max()), float(V[ears > .5][:, 1].mean()), float(V[ears > .5][:, 2].mean())]; rig['captop'] = float(cv[:, 2].max()); rig['nose'] = [float(a) for a in nose]; return rig, O, eye
def world(res, spp):
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = spp; sc.cycles.use_denoising = True; sc.render.resolution_x, sc.render.resolution_y = res; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; B = w.node_tree.nodes['Background']; B.inputs[0].default_value = (.50, .60, .75, 1); B.inputs[1].default_value = .55; l = bpy.data.lights.new('s', 'SUN'); l.energy = 4.; l.angle = .03; l.color = (1, .84, .64); lo = bpy.data.objects.new('s', l); sc.collection.objects.link(lo); lo.rotation_euler = (math.radians(56), 0, math.radians(-38)); return sc
def shot(sc, at, d, az, el, lens, out):
    c = bpy.data.objects.get('cam') or bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); c.name not in sc.collection.objects and sc.collection.objects.link(c); a = Vector(at); p = a + Vector((math.sin(az) * d * math.cos(el), -math.cos(az) * d * math.cos(el), math.sin(el) * d)); c.location = p; c.rotation_euler = (a - p).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = lens; c.data.clip_start = .01; sc.camera = c; sc.render.filepath = out; bpy.ops.render.render(write_still=True)
if __name__ == '__main__':
    A_ = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]; test = len(A_) > 2
    if test: SCALE = 1.
    t0 = time.time(); rig, O, eye = build(A_[0]); print([(q.name, q.vertex_group) for q in O["body"].modifiers if q.type == "MASK"]); print('built', round(time.time() - t0, 1)); test or bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(A_[1]))
    if test:
        sc = world((480, 560), 32); shot(sc, eye + np.array([0, 0, -.02]), 1.25, .35, .02, 90, A_[2] + '_face.png'); sc.render.resolution_y = 800; shot(sc, (0, 0, .92), 4.6, .45, .05, 50, A_[2] + '_body.png'); shot(sc, (0, 0, .92), 4.6, 2.7, .05, 50, A_[2] + '_back.png'); print('done', round(time.time() - t0, 1))
