"""Materials, all from math. Haze is worked out in the material, so it has no noise and costs nothing."""
import bpy, math
from config import SUN_AZ, SUN_EL, FOG
FOGK = 1.
A, E_ = math.radians(SUN_AZ), math.radians(SUN_EL)
SUN = (math.sin(A) * math.cos(E_), math.cos(A) * math.cos(E_), math.sin(E_))
def hx(h, a=1): 
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c) + (a,)

class G:
    """Short way to write node graphs."""
    def __init__(s, tree): s.t = tree; s.n = tree.nodes; s.n.clear()
    def new(s, kind, **kw):
        n = s.n.new(kind); ins = kw.pop('ins', {})
        for k, v in kw.items(): setattr(n, k, v)
        for k, v in ins.items(): s.put(n.inputs[k], v)
        return n
    def put(s, sock, v):
        if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, sock)
        else: sock.default_value = v
    def m(s, op, a, b=0., c=0., clamp=False):
        n = s.new('ShaderNodeMath', operation=op, use_clamp=clamp)
        for i, v in enumerate((a, b, c)): s.put(n.inputs[i], v)
        return n.outputs[0]
    def rng(s, v, a, b, c=0., d=1.):
        return s.new('ShaderNodeMapRange', interpolation_type='SMOOTHSTEP', ins={0: v, 1: a, 2: b, 3: c, 4: d}).outputs[0]
    def mix(s, f, a, b, mode='MIX'):
        n = s.new('ShaderNodeMix', data_type='RGBA', blend_type=mode); s.put(n.inputs[0], f); s.put(n.inputs[6], a); s.put(n.inputs[7], b)
        return n.outputs[2]
    def ramp(s, f, stops, interp='LINEAR'):
        n = s.new('ShaderNodeValToRGB'); r = n.color_ramp; r.interpolation = interp
        while len(r.elements) < len(stops): r.elements.new(.5)
        for e, (p, c) in zip(r.elements, stops): e.position = p; e.color = hx(c) if isinstance(c, str) else c
        s.put(n.inputs[0], f); return n.outputs[0]
    def noise(s, vec, scale, detail=3, rough=.55, dist=0.):
        return s.new('ShaderNodeTexNoise', ins={'Vector': vec, 'Scale': scale, 'Detail': detail, 'Roughness': rough, 'Distortion': dist}).outputs[0]
    def scale(s, vec, x, y, z):
        return s.new('ShaderNodeVectorMath', operation='MULTIPLY', ins={0: vec, 1: (x, y, z)}).outputs[0]
    def bump(s, h, st, dist=.02, n=None):
        ins = {'Height': h, 'Strength': st, 'Distance': dist}
        if n is not None: ins['Normal'] = n
        return s.new('ShaderNodeBump', ins=ins).outputs[0]
    def bsdf(s, col, rough=.6, spec=.4, normal=None, **kw):
        ins = {'Base Color': col, 'Roughness': rough, 'Specular IOR Level': spec, **{k.replace('_', ' '): v for k, v in kw.items()}}
        if normal is not None: ins['Normal'] = normal
        return s.new('ShaderNodeBsdfPrincipled', ins=ins).outputs[0]
    def mixs(s, f, a, b): 
        n = s.new('ShaderNodeMixShader'); s.put(n.inputs[0], f); s.t.links.new(a, n.inputs[1]); s.t.links.new(b, n.inputs[2]); return n.outputs[0]
    def coords(s, k='Object'): return s.new('ShaderNodeTexCoord').outputs[k]

def haze_group():
    """Color of the air in a direction: cool away from the sun, warm and bright towards it."""
    if 'AirColor' in bpy.data.node_groups: return bpy.data.node_groups['AirColor']
    t = bpy.data.node_groups.new('AirColor', 'ShaderNodeTree'); g = G(t)
    t.interface.new_socket('Dir', in_out='INPUT', socket_type='NodeSocketVector'); t.interface.new_socket('Color', in_out='OUTPUT', socket_type='NodeSocketColor')
    i, o = g.new('NodeGroupInput'), g.new('NodeGroupOutput')
    d = g.new('ShaderNodeVectorMath', operation='DOT_PRODUCT', ins={0: i.outputs[0], 1: SUN}).outputs['Value']
    d = g.m('MAXIMUM', d, 0.); wide, tight = g.m('POWER', d, 3.), g.m('POWER', d, 40.)
    z = g.new('ShaderNodeSeparateXYZ', ins={0: i.outputs[0]}).outputs[2]                       # dark cool mist low down, pale light above
    low = g.ramp(g.m('MULTIPLY_ADD', z, .5, .5), [(.30, (.040, .031, .024, 1)), (.44, (.075, .068, .062, 1)), (.51, (.15, .18, .18, 1)), (.60, (.46, .53, .54, 1)), (.75, (.95, 1.05, 1.1, 1))])
    c = g.mix(1., low, g.mix(wide, (.80, .86, .92, 1), (1.9, 1.75, 1.5, 1)), 'MULTIPLY'); c = g.mix(g.m('MULTIPLY', tight, .7), c, (4., 3.7, 3.1, 1))
    g.t.links.new(c, o.inputs[0]); return t

def mat(name, fn, fog=True, disp=False):
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; g = G(m.node_tree); sh = fn(g); out = g.new('ShaderNodeOutputMaterial')
    if fog:
        lp = g.new('ShaderNodeLightPath'); inc = g.new('ShaderNodeNewGeometry').outputs['Incoming']
        view = g.new('ShaderNodeVectorMath', operation='SCALE', ins={0: inc, 'Scale': -1.}).outputs[0]
        a = g.new('ShaderNodeGroup', node_tree=haze_group()); g.put(a.inputs[0], view)
        dist = g.m('MAXIMUM', g.m('SUBTRACT', lp.outputs['Ray Length'], 14.), 0.)
        f = g.m('SUBTRACT', 1., g.m('EXPONENT', g.m('MULTIPLY', dist, -FOG * FOGK)))
        f = g.m('MULTIPLY', f, lp.outputs['Is Camera Ray'])
        em = g.new('ShaderNodeEmission', ins={'Color': a.outputs[0], 'Strength': 1.}).outputs[0]
        sh = g.mixs(f, sh, em)
    g.t.links.new(sh, out.inputs[0]); return m

def rnd(g, k=1.):
    a = g.new('ShaderNodeAttribute', attribute_name='rnd').outputs['Fac']; o = g.new('ShaderNodeObjectInfo').outputs['Random']
    return g.m('FRACT', g.m('ADD', g.m('MULTIPLY', a, k), o))
def uvs(g):
    n = g.new('ShaderNodeSeparateXYZ', ins={0: g.new('ShaderNodeAttribute', attribute_name='leafuv').outputs['Vector']}); return n.outputs[0], n.outputs[1]

def leafy(g, stops, tr=.4, veins=True, spots=True, rough=.5, k=1., spec=.35):
    r = rnd(g, k); c = g.ramp(r, stops); u, v = uvs(g); nrm = None; co = g.coords()
    if veins:
        w = g.m('ABSOLUTE', g.m('SUBTRACT', v, .5)); mid = g.rng(w, .008, .03, 1., 0.)
        q = g.m('ABSOLUTE', g.m('SUBTRACT', g.m('FRACT', g.m('MULTIPLY', g.m('SUBTRACT', u, g.m('MULTIPLY', w, .55)), 8.5)), .5))
        side = g.m('MULTIPLY', g.rng(q, .02, .10, 1., 0.), .6); vein = g.m('MAXIMUM', mid, side)
        c = g.mix(g.m('MULTIPLY', vein, .45), c, g.mix(.5, c, (.75, .55, .28, 1)))
        fine = g.new('ShaderNodeTexVoronoi', feature='DISTANCE_TO_EDGE', ins={'Vector': co, 'Scale': 34.}).outputs[0]
        h = g.m('ADD', g.m('MULTIPLY', vein, 1.), g.m('MULTIPLY', g.rng(fine, 0, .10), -.16)); nrm = g.bump(h, .45, .015)
    if spots:
        n = g.noise(co, 2.2, 4, .65); c = g.mix(g.rng(n, .5, .72, 0., .75), c, (.055, .028, .012, 1))
        n2 = g.noise(co, 15., 2); c = g.mix(g.rng(n2, .64, .7, 0., .8), c, (.02, .012, .008, 1))
    back = g.new('ShaderNodeNewGeometry').outputs['Backfacing']; c2 = g.mix(g.m('MULTIPLY', back, .5), c, (.27, .22, .16, 1))
    kw = {} if nrm is None else {'Normal': nrm}
    t = g.new('ShaderNodeBsdfTranslucent', ins={'Color': g.mix(1., c, (1.5, 1.25, .8, 1), 'MULTIPLY'), **kw}).outputs[0]
    return g.mixs(tr, g.bsdf(c2, rough, spec, nrm), t)

LITTER = [(0, '#8a6c50'), (.2, '#4f3725'), (.38, '#a08260'), (.54, '#6e4f35'), (.7, '#8a6440'), (.84, '#3d2a1c'), (.95, '#8f4c22'), (1, '#c8641e')]
ORANGES = [(0, '#96561a'), (.4, '#b8701e'), (.7, '#c8641e'), (1, '#7a4a24')]
BIGLEAF = [(0, '#7c6850'), (.22, '#564533'), (.4, '#917c62'), (.52, '#6b4e38'), (.62, '#7a4a24'), (.7, '#b86a1e'), (1, '#a85c1a')]
TREELEAF = [(0, '#3a5414'), (.5, '#56721e'), (.85, '#7c8c2a'), (1, '#b09a2a')]
CANOPY = [(0, '#2f4a10'), (.3, '#3f6016'), (.6, '#58781c'), (.8, '#7d8c22'), (.9, '#b8961f'), (1, '#c8801e')]
def dead_leaf(g, holes=False, orange=False):
    """Old oak leaves: most are grey-brown and dull, a few still glow orange. Dark specks and eaten holes."""
    r = rnd(g); c = g.ramp(r, ORANGES if orange else BIGLEAF if holes else LITTER); u, v = uvs(g); co = g.coords(); w = g.m('ABSOLUTE', g.m('SUBTRACT', v, .5)); mid = g.rng(w, .005, .028, 1., 0.)
    q = g.m('ABSOLUTE', g.m('SUBTRACT', g.m('FRACT', g.m('MULTIPLY', g.m('SUBTRACT', u, g.m('MULTIPLY', w, .6)), 7.)), .5)); vein = g.m('MAXIMUM', mid, g.m('MULTIPLY', g.rng(q, .01, .07, 1., 0.), .7)); net = g.new('ShaderNodeTexVoronoi', feature='DISTANCE_TO_EDGE', ins={'Vector': co, 'Scale': 22.}).outputs[0]
    c = g.mix(g.m('MULTIPLY', vein, .35), c, g.mix(.6, c, (.62, .50, .36, 1))); blot = g.noise(co, 2.6, 6, .7); c = g.mix(g.rng(blot, .42, .7, 0., .6), c, g.mix(1., c, (.38, .30, .25, 1), 'MULTIPLY')); c = g.mix(g.rng(g.noise(co, 7., 3), .4, .7, 0., .35), c, (.36, .31, .26, 1))
    spots = g.new('ShaderNodeTexVoronoi', ins={'Vector': co, 'Scale': 4.6}).outputs[0]; c = g.mix(g.rng(spots, .05, .10, .9, 0.), c, (.012, .008, .006, 1))
    h = g.m('ADD', g.m('MULTIPLY', vein, 1.), g.m('ADD', g.m('MULTIPLY', g.rng(net, 0, .12), -.25), g.m('MULTIPLY', blot, 1.2))); nrm = g.bump(h, .7, .03)
    glow = .42 if orange else g.rng(r, .64, .72, .13, .45) if holes else g.rng(r, .84, .92, .15, .5); t = g.new('ShaderNodeBsdfTranslucent', ins={'Color': g.mix(1., c, (1.25, 1.2, .7, 1), 'MULTIPLY'), 'Normal': nrm}).outputs[0]; sh = g.mixs(glow, g.bsdf(c, g.rng(blot, .3, .7, .55, .8), .3, nrm), t)
    if holes: k = g.new('ShaderNodeTexVoronoi', ins={'Vector': co, 'Scale': 2.1, 'Randomness': 1.}).outputs[0]; e = g.m('ADD', k, g.m('MULTIPLY', g.noise(co, 9., 2), .10)); sh = g.mixs(g.m('LESS_THAN', e, .118), sh, g.new('ShaderNodeBsdfTransparent').outputs[0])
    return sh

def bark(g, mossy=.5, scale=1.):
    """Long cracked plates in #5a4632 and #7a6045, moss where it faces up."""
    co = g.coords(); p = g.scale(co, 1.5 * scale, 1.5 * scale, .17 * scale)
    warp = g.new('ShaderNodeVectorMath', operation='ADD', ins={0: p, 1: g.scale(g.new('ShaderNodeTexNoise', ins={'Vector': p, 'Scale': 1.3, 'Detail': 5., 'Roughness': .7}).outputs['Color'], 1.5, 1.5, 1.1)}).outputs[0]
    cr = g.new('ShaderNodeTexVoronoi', feature='DISTANCE_TO_EDGE', ins={'Vector': warp, 'Scale': 1.5}).outputs[0]
    crack = g.rng(cr, -.03, .22); fine = g.noise(g.scale(co, 1, 1, .3), 7. * scale, 5, .65)
    c = g.mix(g.rng(fine, .3, .7), hx('#5a4632'), hx('#7a6045')); c = g.mix(g.rng(g.noise(co, .8, 3), .5, .75, 0., .7), c, (.27, .26, .235, 1))
    c = g.mix(g.m('SUBTRACT', 1., crack), c, (.045, .032, .022, 1))
    nz = g.new('ShaderNodeSeparateXYZ', ins={0: g.new('ShaderNodeNewGeometry').outputs['Normal']}).outputs[2]
    mo = g.rng(g.m('ADD', g.noise(co, .55, 4, .6), g.m('MULTIPLY', nz, .22)), .78 - mossy * .4, .9 - mossy * .35)
    c = g.mix(mo, c, g.mix(g.noise(co, 6., 2), (.045, .075, .008, 1), (.15, .21, .025, 1)))
    h = g.m('ADD', g.m('MULTIPLY', crack, .8), g.m('MULTIPLY', fine, .5))
    return g.bsdf(c, .85, .25, g.bump(h, .9, .16 / scale))

def soil(g):
    co = g.coords(); n = g.noise(co, 1.4, 6, .7); f = g.noise(co, 9., 4, .7)
    c = g.ramp(g.m('ADD', g.m('MULTIPLY', n, .6), g.m('MULTIPLY', f, .4)), [(.25, '#0d0906'), (.5, '#1f1610'), (.62, '#382a1f'), (.8, '#5a4636')])
    far = g.new('ShaderNodeLightPath').outputs['Ray Length']         # far ground reads as a carpet of leaves
    v = g.new('ShaderNodeTexVoronoi', ins={'Vector': co, 'Scale': 1.3}).outputs['Color']
    c = g.mix(g.rng(far, 30., 60.), c, g.ramp(g.new('ShaderNodeSeparateColor', ins={0: v}).outputs[0], [(0, '#2b1f17'), (.4, '#5d4433'), (.7, '#7c5a42'), (1, '#43321f')]))
    return g.bsdf(c, .9, .2, g.bump(g.m('ADD', n, f), 1., .12))

def green(stops, tr=.45, rough=.55):
    def f(g):
        r = rnd(g); u, v = uvs(g); c = g.ramp(r, stops); c = g.mix(g.rng(u, 0, .9), g.mix(1., c, (.35, .35, .3, 1), 'MULTIPLY'), c)
        return g.mixs(tr, g.bsdf(c, rough + .15, .12), g.new('ShaderNodeBsdfTranslucent', ins={'Color': g.mix(1., c, (1.7, 1.6, .8, 1), 'MULTIPLY')}).outputs[0])
    return f
def fresh(stops, tr=.45, gloss=.35):
    """Living leaves with veins, lit from behind."""
    def f(g):
        r = rnd(g); u, v = uvs(g); co = g.coords(); w = g.m('ABSOLUTE', g.m('SUBTRACT', v, .5)); mid = g.rng(w, .01, .05, 1., 0.); q = g.m('ABSOLUTE', g.m('SUBTRACT', g.m('FRACT', g.m('MULTIPLY', g.m('SUBTRACT', u, g.m('MULTIPLY', w, .5)), 8.)), .5)); vein = g.m('MAXIMUM', mid, g.m('MULTIPLY', g.rng(q, .02, .12, 1., 0.), .5))
        c = g.ramp(r, stops); c = g.mix(g.m('MULTIPLY', vein, .35), c, g.mix(1., c, (1.8, 1.7, 1.4, 1), 'MULTIPLY')); c = g.mix(g.rng(g.noise(co, 3., 4, .7), .5, .75, 0., .5), c, g.mix(1., c, (.7, .5, .3, 1), 'MULTIPLY')); n = g.bump(g.m('ADD', vein, g.noise(co, 9., 3)), .45, .02)
        return g.mixs(tr, g.bsdf(g.mix(1., c, (.75, .8, .9, 1), 'MULTIPLY'), gloss, .45, n), g.new('ShaderNodeBsdfTranslucent', ins={'Color': g.mix(1., c, (1.15, 1.05, .6, 1), 'MULTIPLY'), 'Normal': n}).outputs[0])
    return f
def pale_bark(g):
    """Smooth beige trunk, camouflaged with cream, green and brown patches of lichen."""
    co = g.coords(); p = g.scale(co, 1., 1., .42); wp = g.new('ShaderNodeVectorMath', operation='ADD', ins={0: p, 1: g.scale(g.new('ShaderNodeTexNoise', ins={'Vector': p, 'Scale': 1.1, 'Detail': 5., 'Roughness': .65}).outputs['Color'], 1.6, 1.6, 1.2)}).outputs[0]
    a, b, f = g.noise(wp, .62, 5, .6), g.noise(g.scale(wp, 1, 1, .8), 2.1, 5, .62), g.noise(g.scale(co, 1, 1, .5), 9., 5, .7); c = g.mix(g.rng(f, .3, .7), hx('#93806f'), hx('#c4b3a1'))
    c = g.mix(g.rng(a, .53, .57), c, g.mix(f, hx('#9c9a6e'), hx('#c9c4a0'))); c = g.mix(g.rng(b, .475, .505), c, g.mix(f, hx('#2e221a'), hx('#64503f'))); c = g.mix(g.rng(g.noise(wp, 2.6, 4), .62, .68, 0., .8), c, hx('#e2dccb'))
    return g.bsdf(c, .85, .2, g.bump(g.m('ADD', g.m('MULTIPLY', b, 1.2), g.m('MULTIPLY', f, .35)), .8, .12))
def nut(g):
    co = g.coords(); st = g.noise(g.scale(co, 1, 1, .05), 55., 3); n = g.noise(co, 7., 3); z = g.new('ShaderNodeSeparateXYZ', ins={0: co}).outputs[2]
    c = g.mix(g.rng(st, .3, .7), hx('#6e3d1a'), hx('#8a5122')); c = g.mix(g.rng(n, .45, .75, 0, .5), c, hx('#5a300f')); c = g.mix(g.rng(z, .05, .21, 0., .72), c, hx('#4a3326')); c = g.mix(g.rng(z, .222, .24), c, hx('#7d5f42'))
    return g.bsdf(c, .26, .25, g.bump(st, .10, .004), Coat_Weight=.16, Coat_Roughness=.10)
def cap(g):
    co = g.coords(); n = g.noise(co, 40., 4); u, v = uvs(g); c = g.mix(n, hx('#9c7c54'), hx('#cdb084')); c = g.mix(g.rng(u, 0., .5, .55, 0.), c, hx('#5b4632')); return g.bsdf(c, .9, .15, g.bump(n, .5, .01))
def mushroom(g):
    co = g.coords(); n = g.noise(co, 8., 3); c = g.mix(n, hx('#6a5f55'), hx('#9c9082')); return g.bsdf(c, .5, .35, None, Subsurface_Weight=.25, Subsurface_Scale=.05)
def skin(g):
    co = g.coords(); n = g.noise(co, 26., 4); c = g.mix(n, hx('#7d5238'), hx('#c08f6c')); return g.bsdf(c, .5, .4, g.bump(n, .6, .008), Subsurface_Weight=.2, Subsurface_Scale=.03, Subsurface_Radius=(1, .4, .25))
def earth(g):
    """Crumbled brown wood and soil inside the tree."""
    co = g.coords(); a, b = g.noise(g.scale(co, 1, 1, .16), 2.6, 7, .7, .8), g.noise(co, 11., 6, .75); c = g.ramp(g.m('ADD', g.m('MULTIPLY', a, .6), g.m('MULTIPLY', b, .4)), [(.3, '#33221a'), (.44, '#6b4d38'), (.56, '#97745a'), (.7, '#c4a386')]); return g.bsdf(c, .92, .15, g.bump(g.m('ADD', a, g.m('MULTIPLY', b, .7)), 1., .16))
def duff(g):
    """Forest floor seen from high up: red-brown leaves with green patches."""
    co = g.coords(); a, b = g.noise(co, .9, 6, .75), g.noise(co, .05, 3); c = g.ramp(a, [(.3, '#150d08'), (.46, '#3a2416'), (.58, '#6a472c'), (.72, '#a07a52')]); return g.bsdf(g.mix(g.rng(b, .55, .65, 0., .6), c, hx('#46561c')), .9, .1)
def crumb(g): r = rnd(g); return g.bsdf(g.ramp(r, [(0, '#0e0906'), (.6, '#2a1c12'), (.9, '#4a3422'), (1, '#6d5238')]), .95, .1)
def claw(g): return g.bsdf(hx('#b08d6c'), .3, .5)
FURK = 1.   # shot 2 is in full sun, so its fur is toned down
def fur(g):
    i = g.new('ShaderNodeHairInfo'); belly = g.new('ShaderNodeAttribute', attribute_name='belly').outputs['Fac']; s = i.outputs['Intercept']
    c = g.mix(s, hx('#6b3510'), hx('#b5651d')); c = g.mix(g.rng(s, .8, 1., 0., .5), c, hx('#c98246')); c = g.mix(1., c, (FURK, FURK * .97, FURK * 1.1, 1), 'MULTIPLY')
    c = g.mix(belly, c, hx('#e8c9a0')); c = g.mix(g.m('MULTIPLY', i.outputs['Random'], .45), c, g.mix(1., c, (.35, .3, .28, 1), 'MULTIPLY'))
    return g.mixs(.38, g.bsdf(c, .5, .3), g.new('ShaderNodeBsdfTranslucent', ins={'Color': c}).outputs[0])
def rotwood(g):
    co = g.coords(); p = g.scale(co, 1, 1, .12); a, b = g.noise(p, 3.2, 6, .65, .6), g.noise(p, 14., 4, .6)
    c = g.ramp(g.m('ADD', g.m('MULTIPLY', a, .6), g.m('MULTIPLY', b, .4)), [(.3, '#24150b'), (.48, '#5d3d22'), (.6, '#8d6238'), (.75, '#b98a56')])
    return g.bsdf(c, .85, .2, g.bump(g.m('ADD', a, g.m('MULTIPLY', b, .5)), 1., .14))
def shaft(g):
    u, v = uvs(g); a = g.m('MULTIPLY', g.rng(g.m('ABSOLUTE', g.m('SUBTRACT', v, .5)), .0, .5, 1., 0.), g.m('MULTIPLY', g.rng(u, 0, .3), g.rng(u, .55, 1., 1., 0.)))
    cam = g.new('ShaderNodeLightPath').outputs['Is Camera Ray']
    e = g.new('ShaderNodeEmission', ins={'Color': (1., .84, .62, 1), 'Strength': g.m('MULTIPLY', g.m('MULTIPLY', a, cam), .020)}).outputs[0]
    n = g.new('ShaderNodeAddShader'); g.t.links.new(e, n.inputs[0]); g.t.links.new(g.new('ShaderNodeBsdfTransparent').outputs[0], n.inputs[1]); return n.outputs[0]

def all_mats():
    return dict(
        litter=mat('litter', dead_leaf), orange=mat('orange', lambda g: dead_leaf(g, True, True)), litterh=mat('litterh', lambda g: dead_leaf(g, True)), shoot=mat('shoot', fresh(CANOPY, .5)), broad=mat('broad', fresh([(0, '#2c5a14'), (.6, '#4a8420'), (1, '#83a83a')], .42, .3)), pale=mat('pale', pale_bark), earth=mat('earth', earth), duff=mat('duff', duff), crumb=mat('crumb', crumb), bird=mat('bird', lambda g: g.bsdf((.012, .013, .016, 1), .8, .1)), red=mat('red', lambda g: leafy(g, [(0, '#a8301a'), (1, '#c24a1c')], .5)), canopy=mat('canopy', lambda g: leafy(g, TREELEAF, .5, False, False, .45, 3.7)),
        hero=mat('hero', lambda g: leafy(g, CANOPY, .5, True, True, .4)),
        bark=mat('bark', bark), oak=mat('oak', lambda g: bark(g, .35, .8)), log=mat('log', lambda g: bark(g, .85, 1.1)), soil=mat('soil', soil),
        moss=mat('moss', green([(0, '#40560f'), (.4, '#5f721a'), (.8, '#7f8c2c'), (1, '#5e5424')], .5)),
        fern=mat('fern', green([(0, '#2f6a18'), (.6, '#4f8f26'), (1, '#7ba832')], .5)),
        clover=mat('clover', green([(0, '#3f7a1c'), (.7, '#6fa52e'), (1, '#9cc044')], .4)),
        nut=mat('nut', nut), cap=mat('cap', cap), mushroom=mat('mushroom', mushroom), skin=mat('skin', skin), claw=mat('claw', claw), furbase=mat('furbase', lambda g: g.bsdf(hx('#7a3f1a'), .9, .1)), fur=mat('fur', fur),
        rotwood=mat('rotwood', rotwood), shaft=mat('shaft', shaft, fog=False),
        straw=mat('straw', green([(0, '#7d6248'), (.5, '#b59a78'), (1, '#dcc6a4')], .2, .7)))

def sky(scene, strength=1.):
    w = bpy.data.worlds.new('sky'); scene.world = w; w.use_nodes = True; g = G(w.node_tree)
    d = g.coords('Generated'); a = g.new('ShaderNodeGroup', node_tree=haze_group()); g.put(a.inputs[0], d)
    z = g.new('ShaderNodeSeparateXYZ', ins={0: d}).outputs[2]
    sd = g.m('MAXIMUM', g.new('ShaderNodeVectorMath', operation='DOT_PRODUCT', ins={0: d, 1: SUN}).outputs['Value'], 0.); blue = g.mix(g.rng(z, .1, .9), (.50, .68, .90, 1), (.16, .36, .74, 1)); blue = g.mix(g.m('POWER', sd, 7.), blue, (1.5, 1.45, 1.35, 1)); blue = g.mix(g.m('POWER', sd, 30.), blue, (3., 2.9, 2.6, 1)); c = g.mix(g.rng(z, .12, .5, 0., .92), a.outputs[0], blue)
    lp = g.new('ShaderNodeLightPath').outputs['Is Camera Ray']
    b = g.new('ShaderNodeBackground', ins={'Color': c, 'Strength': g.m('ADD', g.m('MULTIPLY', lp, -1.5), strength + 1.5)})
    o = g.new('ShaderNodeOutputWorld'); g.t.links.new(b.outputs[0], o.inputs[0])
