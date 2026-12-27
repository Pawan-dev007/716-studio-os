"""The fall yard after a big snowfall. 1 unit = 10 cm. H(x, y) is the snow surface; every shot changes ST and asks for a mesh."""
import os, sys, math, bpy, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); [sys.path.insert(0, os.path.join(HERE, '..', p)) for p in ('squirrel', 'fall-cleanup')]
import yard716 as Y, mats, geo, world, hero
from yard716 import TREE, RT, DRIVE, FRONT, box, poly
from geo import noise, fbm, norm, Soup, tube, basis, rot, grid_faces
from world import mesh, put, MAT, LIB, lay
from mathutils import Matrix
UP = np.array([0, 0, 1.]); SM = lambda a, b, t: (lambda q: q * q * (3 - 2 * q))(np.clip((np.asarray(t, float) - a) / (b - a), 0, 1)); D = 5.; LAMP = np.array([38., -80.])
ST = dict(clear=None, walk=None, holes=[], mound=0.)       # clear: (x0, x1, y0, y1) plowed; walk: how far along the shoveled walk is
def lumps(x, y): return .85 * np.abs(noise(x / 1.9, y / 1.9, 7.)) + .55 * noise(x / 4.3, y / 4.3, 2.) + .22 * np.abs(noise(x / .8, y / .8, 3.)) + .05 * noise(x / .3, y / .3, 9.)
def soft(x, y): return .75 * np.abs(noise(x / 3.4, y / 3.4, 7.)) + .45 * noise(x / 6.5, y / 6.5, 2.) + .16 * np.abs(noise(x / 1.3, y / 1.3, 3.)) + .04 * noise(x / .45, y / .45, 9.)
WALK = [((-1., 11.), (131., 146.)), ((10., 46.), (131., 141.))]                                  # from the steps, then across to the drive
def H(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float); r = np.hypot(x - TREE[0], y - TREE[1]); fine = .07 * noise(x / 1.5, y / 1.5, 4.) + .025 * noise(x / .45, y / .45, 1.); L = lumps(x, y); W_ = soft(x, y)
    d = D * (1 + .13 * noise(x / 34, y / 34, 1.) + .07 * noise(x / 11, y / 11, 4.)) + fine - 2.0 * np.exp(-np.maximum(r - RT, 0) / 1.6); d = d + 3.4 * np.exp(-((x - LAMP[0]) ** 2 + (y - LAMP[1]) ** 2) / 90.); h = Y.ground(x, y) + d
    st = SM(-124, -129, y); ruts = sum(np.exp(-((y - c + .8 * noise(x / 25, 3.)) / 2.2) ** 2) for c in (-153, -170, -205, -222)); h = h * (1 - st) + st * (-.9 + .55 + .22 * L - .5 * ruts + .05 * fine); h = h + (4.6 + 1.5 * W_) * np.exp(-((y + 119) / 5.) ** 2) * (1 - .35 * SM(43, 48, x) * SM(77, 72, x))
    if ST['clear']:
        x0, x1, y0, y1 = ST['clear']; e = .14 * noise(x / 1.4, y / 1.4, 5.) + .55 * noise(x / 6., y / 6., 8.); c = SM(x0 - 1.3 + e, x0 + .6 + e, x) * SM(x1 + 3.0 + e, x1 - 1.3 + e, x) * SM(y0 - 2, y0 + 1, y + e) * SM(y1 + 1.2, y1 - .6, y + e)
        film = .115 + .11 * noise(x / .55, y / 16., 2.) + .10 * noise(x / 2.4, y / 3.2, 6.) - .045 + .5 * np.exp(-((x - x0) / 1.1) ** 2) * np.abs(L) + .6 * np.exp(-((x - x1) / 1.5) ** 2) * np.abs(L); h = h * (1 - c) + c * film + 4 * c * (1 - c) * (.75 * L - .1)          # broken snow on the slopes, not folds
        k = SM(y0 - 6, y0 + 4, y) * SM(y1 + 6, y1 - 2, y); h = h + k * (1 - c) * ((ST.get('right', 5.5) + 1.9 * W_) * np.exp(-((x - x1 - 6.5) / 4.6) ** 2) + (.9 + .7 * W_) * np.exp(-((x - x0 + 1.6) / 1.5) ** 2)); h = h + (4.5 + 1.6 * W_) * np.exp(-((x - x1 - 8) / 6) ** 2 - ((y + 98) / 16) ** 2) * ST.get('corner', 1.)
    if ST['walk']:
        for (a, b), (p, q) in ST['walk']:
            e = .3 * noise(x / 1.1, y / 1.1, 5.); c = SM(a - .2, a + .3, x + e) * SM(b + .2, b - .3, x + e) * SM(p - .2, p + .3, y + e) * SM(q + .2, q - .3, y + e); h = h * (1 - c) + c * (Y.ground(x, y) + .16 + .22 * noise(x / 1.3, y / 1.3, 6.)); h = h + (1 - c) * (.7 + 1.1 * L) * SM(a - 4, a - 1, x) * SM(b + 4, b + 1, x) * SM(p - 4.5, p - 1.5, y) * SM(q + 4, q + 1, y)
    for cx, cy, rr, dep in ST['holes']:
        q = np.hypot(x - cx, y - cy) / rr * (1 + .16 * noise(x * 1.1, y * 1.1, cx)); low = np.minimum(h, Y.ground(x, y) + .16 + .10 * np.abs(L)); h = np.maximum(h - dep * np.exp(-q ** 5) * (1 + .12 * L), low) + .34 * np.exp(-((q - 1.35) / .28) ** 2) * (.5 + np.abs(L))
    return h
def hz(x, y): return float(H(x, y))

# ------------------------------------------------------------------ materials
AIR = 'dawn'
SKYS = dict(dawn=dict(top=(.040, .075, .165), mid=(.105, .150, .245), low=(.190, .220, .290), glow=(.42, .30, .27), g=.55), late=dict(top=(.085, .140, .270), mid=(.210, .260, .360), low=(.36, .35, .37), glow=(.85, .52, .34), g=.8), sun=dict(top=(.12, .22, .44), mid=(.32, .40, .52), low=(.70, .54, .44), glow=(3.4, 1.55, .58), g=1., sun=(9., 4.6, 1.7)))
def air():
    if 'AirColor' in bpy.data.node_groups: return bpy.data.node_groups['AirColor']
    t = bpy.data.node_groups.new('AirColor', 'ShaderNodeTree'); g = mats.G(t); t.interface.new_socket('Dir', in_out='INPUT', socket_type='NodeSocketVector'); t.interface.new_socket('Color', in_out='OUTPUT', socket_type='NodeSocketColor'); i, o = g.new('NodeGroupInput'), g.new('NodeGroupOutput'); K = SKYS[AIR]
    d = g.m('MAXIMUM', g.new('ShaderNodeVectorMath', operation='DOT_PRODUCT', ins={0: i.outputs[0], 1: mats.SUN}).outputs['Value'], 0.); z = g.new('ShaderNodeSeparateXYZ', ins={0: i.outputs[0]}).outputs[2]
    c = g.ramp(g.m('MULTIPLY_ADD', z, .5, .5), [(.46, (*[v * .85 for v in K['low']], 1)), (.51, (*K['low'], 1)), (.60, (*K['mid'], 1)), (.86, (*K['top'], 1))]); n = g.noise(g.scale(i.outputs[0], 1.4, 1.4, 6.), 1.7, 5, .6); c = g.mix(g.m('MULTIPLY', g.rng(n, .42, .72), g.m('MULTIPLY', .55, g.rng(z, .02, .25))), c, (*[v * 1.25 for v in K['mid']], 1))
    low = g.rng(z, .42, -.02); c = g.mix(g.m('MULTIPLY', g.m('MULTIPLY', g.m('POWER', d, 5.), low), K['g']), c, (*K['glow'], 1)); c = g.mix(g.m('MULTIPLY', g.m('POWER', d, 160.), .9), c, (*K['sun'], 1)) if 'sun' in K else c; g.t.links.new(c, o.inputs[0]); return t
def sky(sc, strength=1.):
    w = bpy.data.worlds.new('sky'); sc.world = w; w.use_nodes = True; g = mats.G(w.node_tree); d = g.coords('Generated'); a = g.new('ShaderNodeGroup', node_tree=air()); g.put(a.inputs[0], d); b = g.new('ShaderNodeBackground', ins={'Color': a.outputs[0], 'Strength': 1.}); o = g.new('ShaderNodeOutputWorld'); g.t.links.new(b.outputs[0], o.inputs[0])
mats.haze_group = air; mats.sky = sky
def snow(g, glow=0.):
    co = g.coords(); a, b, c = g.noise(co, 1.1, 5, .62), g.noise(co, 7., 4, .7), g.noise(co, 34., 2, .5); far = g.rng(g.new('ShaderNodeLightPath').outputs['Ray Length'], 8., 60.); n = g.bump(a, .35, .10, g.bump(b, g.m('SUBTRACT', .55, g.m('MULTIPLY', far, .4)), .035, g.bump(c, g.m('SUBTRACT', .5, g.m('MULTIPLY', far, .5)), .010)))
    s = g.bsdf(g.mix(g.rng(a, .3, .7), (.80, .85, .92, 1), (.88, .91, .95, 1)), .55, .35, n); return s if not glow else g.mixs(.45, s, g.new('ShaderNodeEmission', ins={'Color': (.16, .36, .72, 1), 'Strength': glow}).outputs[0])
def crumbs(g, glow=0.):
    s = g.bsdf((.86, .90, .95, 1), .6, .3, g.bump(g.noise(g.coords(), 5., 4, .7), .5, .004)); return s if not glow else g.mixs(.45, s, g.new('ShaderNodeEmission', ins={'Color': (.16, .36, .72, 1), 'Strength': glow}).outputs[0])
def wet(g):
    """Plowed asphalt: dark, damp, with a few frosty streaks."""
    co = g.coords(); n, m = g.noise(co, 9., 5, .75), g.noise(g.scale(co, 1., .12, 1.), .9, 5, .65); v = g.new('ShaderNodeTexVoronoi', ins={'Vector': co, 'Scale': 7.}).outputs[0]; c = g.mix(g.rng(n, .35, .7), (.012, .012, .014, 1), (.055, .054, .055, 1)); c = g.mix(g.rng(m, .56, .74, 0., .55), c, (.42, .46, .52, 1)); return g.bsdf(c, g.rng(m, .35, .62, .16, .62), .5, g.bump(g.m('ADD', n, g.m('MULTIPLY', v, .6)), .45, .045))
def lit(g):
    co = g.coords(); n = g.noise(co, .12, 3); e = g.new('ShaderNodeEmission', ins={'Color': (1., .62, .28, 1), 'Strength': g.rng(n, .35, .65, .25, 1.6)}).outputs[0]; return g.mixs(.6, g.bsdf((.02, .03, .04, 1), .05, .6), e)
def em(col, s): return lambda g: g.new('ShaderNodeEmission', ins={'Color': (*col, 1), 'Strength': s}).outputs[0]
def paint(col, rough=.25, coat=.8, metal=0.): return lambda g: g.bsdf((*col, 1), rough, .5, None, Coat_Weight=coat, Coat_Roughness=.05, Metallic=metal)
def materials():
    Y.extra(); M = mats.mat; MAT.update(bark=M('barkw', lambda g: mats.bark(g, -1., 1.)), snow=M('snow', snow), snowg=M('snowg', lambda g: snow(g, .20)), snowc=M('snowc', crumbs), snowcg=M('snowcg', lambda g: crumbs(g, .20)), wet=M('wet', wet), window=M('window2', lit), flake=M('flake', lambda g: g.mixs(.35, g.bsdf((.9, .93, 1., 1), .7, .2), g.new('ShaderNodeEmission', ins={'Color': (.55, .65, .85, 1), 'Strength': .5}).outputs[0])),
        lantern=M('lantern', em((1., .55, .20), 7.)), carp=M('carp', paint((.035, .055, .095))), cargl=M('cargl', paint((.01, .012, .015), .04, 1.)), tyre=M('tyre', Y.flat((.014, .014, .015, 1), .85, .2, .3)), rim=M('rim', paint((.45, .46, .48), .25, .2, 1.)), tail=M('tail', em((1., .03, .01), 2.4)), white7=M('white7', em((1., .92, .80), 3.)),
        eye=M('eye', paint((.006, .004, .003), .03, 1.)), nose=M('nose', Y.flat((.030, .018, .018, 1), .35, .5, .2)), scoop=M('scoop', Y.flat((.05, .13, .34, 1), .4, .45, .06)), whisk=M('whisk', Y.flat((.05, .045, .04, 1), .4, .4, 0.)), dirt=M('dirt', lambda g: (lambda n: g.bsdf(g.ramp(n, [(.3, (.035, .022, .014, 1)), (.55, (.11, .072, .045, 1)), (.72, (.20, .14, .095, 1)), (.80, (.62, .66, .72, 1))]), .85, .2, g.bump(n, .8, .05)))(g.noise(g.coords(), 3.2, 6, .72))))

# ------------------------------------------------------------------ snow on everything
def field(xs, ys, name='snow', m='snow', fn=None): X, Y_ = np.meshgrid(xs, ys, indexing='ij'); return put(mesh(name, np.stack([X, Y_, (fn or H)(X, Y_)], -1).reshape(-1, 3), grid_faces(len(xs), len(ys)), m))
def grow(c, half, fine, lo, hi, k=1.13, mx=12.):
    """Grid lines: even near c, wider and wider further out."""
    a = [c - half]; s = fine
    while a[-1] > lo: s = min(s * k, mx); a.append(a[-1] - s)
    b = [c + half]; s = fine
    while b[-1] < hi: s = min(s * k, mx); b.append(b[-1] + s)
    return np.r_[a[::-1], np.arange(c - half + fine, c + half - fine * .5, fine), b]
def ground(cx, cy, half=9., fine=.16, extra_x=(), hy=None): return field(np.unique(np.r_[grow(cx, half, fine, -760, 800), np.asarray(extra_x, float)].round(3)), grow(cy, hy or half, fine, -420, 520))
def slab(p00, p10, p11, p01, th=3.2, n=34, m=34, seed=1.):
    """A blanket of snow on a sloping roof."""
    u, v = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, m), indexing='ij'); P = [np.asarray(p, float) for p in (p00, p10, p11, p01)]; Q = (P[0][None, None] * ((1 - u) * (1 - v))[..., None] + P[1] * (u * (1 - v))[..., None] + P[2] * (u * v)[..., None] + P[3] * ((1 - u) * v)[..., None]); e = (1 - np.abs(2 * u - 1) ** 14) * (1 - np.abs(2 * v - 1) ** 14); Q[..., 2] += e ** .5 * th * (1 + .22 * noise(u * 5, v * 5, seed)) - .25; put(mesh('slab', Q.reshape(-1, 3), grid_faces(n, m), 'snow'))
def cap(x, y, z, th, n=16, m=16, seed=3.): slab((x[0], y[0], z), (x[1], y[0], z), (x[1], y[1], z), (x[0], y[1], z), th, n, m, seed)
def dust(v, f, up=.30, lift=.22, name='dust'):
    """Snow lying along the top of branches."""
    v = np.asarray(v, float); f = np.asarray(f); n = np.cross(v[f[:, 2]] - v[f[:, 0]], v[f[:, -1]] - v[f[:, 1]]); n = n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-9); k = np.nonzero(n[:, 2] > up)[0]; q = f[k]; use, inv = np.unique(q, return_inverse=True); vn = np.zeros((len(use), 3)); inv = inv.reshape(q.shape); [np.add.at(vn, inv[:, j], n[k]) for j in range(q.shape[1])]; vn = norm(vn); return mesh(name, v[use] + vn * lift * .5 + UP * lift, inv, 'snow')
def house(x0, w, dep, sid, yf=FRONT, Hh=54., lights=True):
    Y.house(x0, yf, w, dep, sid, True, Hh); x1, cx, top = x0 + w, x0 + w / 2, Hh + w * .52
    for s in (-1, 1): ex, ez = cx + s * (w / 2 + 4.9), Hh - 4.2; a, b = yf - 4.9, yf + dep + 4; slab((cx, a, top + 1.), (ex, a, ez + 1.), (ex, b, ez + 1.), (cx, b, top + 1.), 3.6, seed=x0 + s)
    py = yf - 22; slab((x0 - 3.3, py - 3.3, 32), (x1 + 3.3, py - 3.3, 32), (x1 + 3.3, yf, 36), (x0 - 3.3, yf, 36), 3.8, 60, 20, x0); X = [x0 + 1 + (w - 2) * u for u in (0, .31, .60)]; [cap((a, b), (py + .5, py + 1.7), 14.8, 1.3, 30, 6, a) for a, b in zip(X[:-1], X[1:])]
def step_snow(k=1.):
    dx = -52 + 82 * .64; py = FRONT - 22
    for i in range(3): cap((dx - 2, dx + 12), (py - 3 * (i + 1), py - 3 * i), 4.5 - 1.5 * i, 4.2 * k, 24, 10, i + 5.)
    cap((dx - 5, dx + 14), (py - .2, py + 5), 5.9, 2.4 * k, 24, 12, 9.)
def oak(trunk=True, limb=False, view=None):
    z = np.r_[np.arange(-1.5, 14, .12), np.arange(14, 60, .3)]; gz = float(Y.ground(TREE[0] + RT + 4, TREE[1])); P = np.c_[TREE[0] + .5 * np.sin(z / 19), TREE[1] + .4 * np.sin(z / 14 + 1), z + gz - .3]; R0 = RT * (1 - .0035 * np.maximum(z, 0)); base = gz - .3
    def bk(th, s_, r): h = s_ - 1.5; fl = (.16 + .30 * np.maximum(0, np.cos(th * 5 + 1.)) ** 2.4) * np.exp(-np.maximum(h, 0) / 2.4); c, d = np.cos(th) * 3.1, np.sin(th) * 3.1; w = .5 * fbm(c * .8, d * .8, s_ * .10, 3); q = np.abs(noise(c * 2.7 + w, d * 2.7, s_ * .20)) ** .8; return r * fl + .42 * q + .10 * fbm(c * 6, d * 6, s_ * 1.6, 3)
    if trunk: v, f, uv = tube(P, R0, 300, bk); put(mesh('oak', v, f, 'bark', uv)); g = np.random.default_rng(4); th = np.arctan2(v[:, 1] - TREE[1], v[:, 0] - TREE[0]); k = (np.cos(th - 2.6) > .55 + .25 * noise(v[:, 0], v[:, 1], v[:, 2] * .5)); q = np.nonzero(k[f].all(1))[0]; n = norm(np.c_[np.cos(th), np.sin(th), 0 * th]); put(mesh('wind', v + n * (.10 + .10 * noise(v[:, 0] * 2, v[:, 1] * 2, v[:, 2])[:, None]), f[q], 'snow'))
    wood, tips = geo.tree(77, 150, 6., .30, 900); a, b, c, r = wood.get(); a = a * .62; k = a[b][:, :, 2].min(1) > 26; mid = a[b].mean(1); low = (mid[:, 2] < 62) & (mid[:, 0] * .294 - mid[:, 1] * .956 > 3.) if not trunk else np.zeros(len(b), bool); low = low | ((mid[:, 2] < 44) & (mid[:, 1] > 2)); low = low | ((mid[:, 2] < 62) & (np.hypot(mid[:, 0], mid[:, 1]) < 7) & (not trunk)); b = b[~low]; k = k[~low]; o = [TREE[0], TREE[1], base]; put(mesh('crown', a, b[k] if not trunk else b, 'bark', c), o); put(dust(a, b[a[b][:, :, 2].min(1) > 24], .35, .16), o)
def maples():
    out = []
    for i in range(3): wood, _ = geo.tree(90 + i, 105 + 12 * i, 2.7, .24, 620); a, b, c, r = wood.get(); out.append((mesh(f'maple{i}', a, b, 'bark', c), dust(a, b, .35, .16)))
    return out
def lamp(on=True):
    x, y = LAMP; z = 18.; b = lambda a, c, z0, z1, m, bev=.05: box((x - a, x + a), (y - c, y + c), (z0, z1), m, bev); v, f, uv = tube([(x, y, -1), (x, y, 1), (x, y, 1.01), (x, y, z)], [.75, .75, .42, .36], 20); put(mesh('pole', v, f, 'black', uv)); b(1.0, 1.0, z, z + .3, 'black'); b(.62, .62, z + .3, z + 2.9, 'lantern'); [box((x + sx * .95 - .10, x + sx * .95 + .10), (y + sy * .95 - .10, y + sy * .95 + .10), (z + .3, z + 3.), 'black') for sx in (-1, 1) for sy in (-1, 1)]; b(1.35, 1.35, z + 3., z + 3.35, 'black'); b(.8, .8, z + 3.35, z + 3.9, 'black'); cap((x - 1.4, x + 1.4), (y - 1.4, y + 1.4), z + 3.35, 1.7, 16, 16, 4.)
    if on: light('POINT', (x, y, z + 1.7), (1., .58, .25), 5200 * on, 1.2)
def light(kind, p, col, en, size=.5, to=None, spot=None):
    l = bpy.data.lights.new('l', kind); l.color = col; l.energy = en; o = bpy.data.objects.new('l', l); bpy.context.scene.collection.objects.link(o); o.location = p
    if kind in ('POINT', 'SPOT'): l.shadow_soft_size = size
    o.visible_camera = False
    if spot: l.spot_size = math.radians(spot)
    if to is not None: o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (Matrix.Identity(3) @ __import__('mathutils').Vector(np.asarray(to, float) - np.asarray(p, float))).to_track_quat('-Z', 'Y')
    return o
def flats():
    """What is under the snow: drive, street, walk, lawn earth."""
    box((DRIVE[0] - 1, DRIVE[1] + 1), (-127, FRONT + 60), (-3, .12), 'wet'); box((-700, 700), (-260, -128), (-3, -.62), 'wet'); [box(a, b, (-3, .22), 'concrete') for a, b in WALK]
def garage(): box((36, 84), (FRONT + 62, FRONT + 110), (0, 26), 'siding'); box((44, 76), (FRONT + 61.4, FRONT + 62.2), (0, 20), 'trim'); [box((45, 75), (FRONT + 61.0, FRONT + 61.6), (1 + 4.7 * i, 5.3 + 4.7 * i), 'trim', .15) for i in range(4)]; slab((60, FRONT + 58, 40), (33, FRONT + 58, 25), (33, FRONT + 112, 25), (60, FRONT + 112, 40), 3.5); slab((60, FRONT + 58, 40), (87, FRONT + 58, 25), (87, FRONT + 112, 25), (60, FRONT + 112, 40), 3.5); poly([(36, FRONT + 62, 26), (84, FRONT + 62, 26), (60, FRONT + 62, 39)], 'siding')
def suv(snowed=0.):
    """A plain family SUV, nose towards -y, 4.6 m. Returns a parent; snowed > 0 buries it."""
    e = bpy.data.objects.new('suv', None); bpy.context.scene.collection.objects.link(e); L, W = 23., 9.2; P = []; a = np.linspace(0, 2 * math.pi, 120, endpoint=False)
    def shell(prof, m, w=1., nm='suv'):
        """prof: list of (z, front y, back y, half width); every ring is a rounded box outline."""
        V = []
        for z, y0, y1, hw in prof: c, s = np.cos(a), np.sin(a); k = 5.; V.append(np.c_[hw * w * np.sign(c) * np.abs(c) ** (2 / k), (y0 + y1) / 2 + (y1 - y0) / 2 * np.sign(s) * np.abs(s) ** (2 / k), np.full(len(a), z)])
        V = np.concatenate(V); return put(mesh(nm, V, grid_faces(len(prof), len(a), True), m))
    P.append(shell([(2.6, -21.2, 21.6, 8.6), (3.4, -22.4, 22.6, 9.1), (6., -22.9, 22.9, 9.35), (8.2, -22.4, 22.8, 9.35), (9.4, -20.8, 22.5, 9.1), (10.0, -18.2, 22.2, 8.85), (10.3, -13., 21.9, 8.6), (10.5, 0, 21., 8.), (10.5, 5, 10, 1.)], 'carp')); P.append(shell([(10., -8.2, 21.8, 8.45), (12.2, -5.0, 21.0, 8.05), (14.6, -1.4, 19.8, 7.45), (15.1, -.4, 19.2, 7.2)], 'cargl')); P.append(shell([(15.0, -1.4, 20.0, 7.5), (15.7, -.4, 19.6, 7.3), (16.3, 1.4, 18.2, 6.6), (16.5, 4., 15., 4.), (16.5, 8, 10, .5)], 'carp'))
    for s in (-1, 1):
        for y0, y1, z0, z1 in ((-5.4, -1.0, 10., 15.2), (5.4, 6.4, 10., 15.2), (14.0, 15.4, 10., 15.2), (19.6, 21.6, 10., 15.2)): v = [(s * 8.55, y0, z0), (s * 8.55, y1, z0), (s * 7.55, y1 + (2. if y0 < 0 else -.4), z1), (s * 7.55, y0 + (3.6 if y0 < 0 else 0), z1)]; P.append(poly(v, 'carp'))
        P += [box((s * 5.2, s * 8.3) if s > 0 else (s * 8.3, s * 5.2), (-22.9, -21.6), (7.0, 8.4), 'white7', .3), box((s * 6.6, s * 8.6) if s > 0 else (s * 8.6, s * 6.6), (21.9, 23.1), (7.6, 9.4), 'tail', .2), box((s * 9.4, s * 10.9) if s > 0 else (s * 10.9, s * 9.4), (-5.2, -4.0), (10., 11.5), 'black', .25)]
        for y in (-14., 14.2): v, f, uv = tube([(s * (5.6 + d), y, 3.4) for d in (0, .05, .4, 3.4, 3.75, 3.8)], [.1, 3.1, 3.4, 3.4, 3.1, 2.2], 40); P.append(put(mesh('ty', v, f, 'tyre', uv))); v, f, uv = tube([(s * (9.05 + d), y, 3.4) for d in (0, .3, .32)], [2.25, 2.15, .1], 30); P.append(put(mesh('rm', v, f, 'rim', uv))); v, f, uv = tube([(s * 6., y, 4.0), (s * 9.38, y, 4.0), (s * 9.40, y, 4.0)], [4.25, 4.25, .1], 40); P.append(put(mesh('arch', v, f, 'black', uv)))
    P += [box((-6., 6.), (-23.2, -22.), (4.2, 6.4), 'black', .3), box((-2.6, 2.6), (22.7, 23.3), (5.4, 6.8), 'trim', .1)]
    if snowed: X, Y_ = np.meshgrid(np.linspace(-10.5, 10.5, 60), np.linspace(-25, 25, 110), indexing='ij'); prof = np.interp(Y_, [-25, -23.4, -21, -9, -3.5, 1, 18, 22, 24, 25], [2, 8.6, 11.4, 12.6, 16.5, 19.6, 19.7, 18.4, 7, 2]); sidew = 1 - np.clip((np.abs(X) - 7.) / 3.4, 0, 1) ** 2.4; z = prof * sidew + .5 * noise(X / 4, Y_ / 4, 2.) + .12 * noise(X, Y_, 3.); P.append(put(mesh('buried', np.stack([X, Y_, z], -1).reshape(-1, 3), grid_faces(60, 110), 'snow')))
    for o in P: o.parent = e
    return e
def yard(cx, cy, half=9., fine=.16, trunk=True, on=1., hy=None, neigh=True, stepsn=1., extra_x=()):
    materials(); flats(); ground(cx, cy, half, fine, extra_x, hy); oak(trunk); house(-52, 82, 110, 'siding'); garage(); house(-160, 78, 100, 'brick', FRONT + 4, 50.); lamp(on); stepsn and step_snow(stepsn)
    if neigh: house(118, 78, 100, 'siding2', FRONT + 2, 52.)
    M_ = maples()
    for i, (x, y, s) in enumerate([(128, 60, .8), (104, -92, .8), (-60, -88, .9), (150, -330, 1.2), (96, -300, 1.1), (40, -305, 1.), (-30, -290, 1.1), (-100, -300, 1.), (210, -290, 1.1), (-120, 330, 1.2), (-40, 380, 1.3), (60, 360, 1.2), (130, 330, 1.2), (210, 330, 1.2), (-190, 260, 1.1), (-150, 40, 1.), (-190, -80, 1.), (230, 60, 1.)]):
        for me in M_[(i * 5 + 2) % 3]: put(me, (x, y, -1), rot(UP, i * 2.1), s)
    for x, y, sd in ((-20, -300, 'siding2'), (92, -330, 'siding'), (-130, -320, 'brick'), (190, -320, 'siding2')):   # over the road, facing us
        old = set(bpy.data.objects); house(-40, 80, 90, sd, 0.); M = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.pi, 4, 'Z')
        for o in set(bpy.data.objects) - old: o.matrix_world = M @ o.matrix_world
    dx = -52 + 82 * .64 + 5; on and light('POINT', (dx, FRONT - 8, 27), (1., .66, .36), 2600 * on, 1.5)

# ------------------------------------------------------------------ loose snow
def chunk(seed, rough=.35, n=3, m='snowc'):
    """Even numbers are crumbly lumps, odd numbers are a puff of loose grains."""
    import bmesh; b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=n if seed % 2 == 0 else 1, radius=1.); v = np.array([q.co for q in b.verts]); f = np.array([[q.index for q in p.verts] for p in b.faces]); b.free(); g = np.random.default_rng(900 + seed)
    if seed % 2 == 0: r = 1 + rough * fbm(v[:, 0] * 1.1 + seed * 3.1, v[:, 1] * 1.1, v[:, 2] * 1.1, 2) + .20 * np.abs(noise(v[:, 0] * 3.7, v[:, 1] * 3.7, v[:, 2] * 3.7 + seed)) + .16 * noise(v[:, 0] * 8, v[:, 1] * 8, v[:, 2] * 8); return mesh(f'chunk{seed}', v * r[:, None] * [1, .85, .72], f, m)
    k = 46; c = g.normal(0, .55, (k, 3)); s_ = .05 + .30 * g.random(k) ** 2.4; q = np.stack([v @ basis(norm(g.normal(size=3))).T * a * g.uniform(.7, 1.2, (len(v), 1)) for a in s_]); return mesh(f'chunk{seed}', (q + c[:, None]).reshape(-1, 3), (np.arange(k)[:, None, None] * len(v) + f[None]).reshape(-1, 3), m)
def chunks(k=8, m='snowc'): return [chunk(i, m=m) for i in range(k)]
def flakes(c, T, fr, keyed, M4, n=8000, size=70., layers=4, r=(.04, .09), wind=(3.2, -2.4), seed=5, clear=None):
    """Falling snow: a few big blocks of flakes, each drifting at its own speed."""
    g = np.random.default_rng(seed); v0 = np.array([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, .7), (0, 0, -.7)]); f0 = np.array([(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)]); dur = T[-1] - T[0]
    for k in range(layers):
        vel = np.array([wind[0] * g.uniform(.5, 1.5) + g.normal(0, .8), wind[1] * g.uniform(.5, 1.5) + g.normal(0, .8), -g.uniform(7.5, 12.)]); p = np.c_[g.uniform(-size, size, (n, 2)), g.uniform(-14, 60 + dur * 12., n)] + np.asarray(c, float); p = p - vel * [1, 1, 0] * dur / 2; s = r[0] + (r[1] - r[0]) * g.random(n) ** 1.6
        me = mesh(f'fl{k}', (p[:, None] + v0[None] * s[:, None, None]).reshape(-1, 3), (np.arange(n)[:, None, None] * 6 + f0[None]).reshape(-1, 3), 'flake'); o = put(me); keyed(o, fr, [M4(vel * t, np.eye(3)) for t in T])

# ------------------------------------------------------------------ Gary
def gary():
    """The neighbor: a squirrel's head, shoulders and front paws, looking towards -y. Head centre at the origin, about 0.6 long."""
    P = [([[0, -.335, -.100], [0, -.26, -.070], [0, -.14, -.010], [0, .02, .045], [0, .17, .05], [0, .27, .0]], [.062, .102, .158, .208, .218, .20]), ([[0, .22, -.05], [0, .33, -.32], [0, .40, -.62], [0, .44, -1.1]], [.18, .21, .29, .36]), ([[-.115, -.07, -.085], [.115, -.07, -.085]], [.128, .128]), ([[0, -.285, -.135], [0, -.14, -.13]], [.055, .11])]
    me = hero.fused('garyb', P, 'furbase', .018, 5); e = bpy.data.objects.new('gary', None); bpy.context.scene.collection.objects.link(e); O = [put(me)]; EY = np.array([.146, -.110, .066])
    def belly(p, n):
        ring = np.exp(-(((np.abs(p[:, 0]) - EY[0]) / .05) ** 2 + ((p[:, 1] - EY[1]) / .085) ** 2 + ((p[:, 2] - EY[2]) / .066) ** 2)); chin = np.clip((-.075 - p[:, 2] + .25 * np.clip(-p[:, 1] - .1, 0, 1)) / .05, 0, 1) * (p[:, 1] < .24); return np.clip(ring * 1.5 + chin + .15 * (p[:, 1] < -.3), 0, 1)
    O.append(put(hero.fur('garyfur', me, 110000, lambda p: np.interp(p[:, 1], [-.40, -.30, -.12, .10, .30], [.014, .024, .044, .070, .10]), lambda p: norm(np.c_[p[:, 0] * .8, .9 + 0 * p[:, 1], -.15 - .7 * np.clip(-p[:, 2] - .1, 0, 1)]), belly, 6, .0021, .20, .12)))
    for s in (-1, 1):
        u, v = np.meshgrid(np.linspace(0, 1, 16), np.linspace(-1, 1, 13), indexing='ij'); w = .070 * np.sin(np.pi * np.clip(u * .80 + .20, 0, 1)) ** .62 * (1 - .28 * u); E = np.stack([s * (.125 + .050 * u) + s * .30 * w * v, .10 + .02 * u + w * v * -.55 * 0 + .055 * (1 - v ** 2) * (1 - .4 * u) - .03, .195 + .165 * u], -1); E[..., 0] += w * v * .85; em_ = mesh(f'ear{s}', E.reshape(-1, 3), grid_faces(16, 13), 'skin'); o = put(em_); q = o.modifiers.new('s', 'SOLIDIFY'); q.thickness = .012; O.append(o); O.append(put(hero.fur(f'earf{s}', em_, 26000, lambda p: np.full(len(p), .040), lambda p: np.tile([0, .25, 1.], (len(p), 1)), lambda p, n: np.clip(.25 - n[:, 1] * .3, 0, 1), 9, .0017, .22, .1)))
        ax = norm(np.array([s * .93, -.34, .16])); c = np.array([s * EY[0], EY[1], EY[2]]); a = np.linspace(-.3, math.pi / 2, 12); v, f, uv = tube([c + ax * (.050 * math.sin(q)) for q in a], np.maximum(.050 * np.cos(a), .0008), 30); O.append(put(mesh('eyeb', v, f, 'eye', uv))); v, f, uv = tube([c + ax * d for d in (-.006, .002, .009, .012)], [.055, .058, .055, .048], 30); O.append(put(mesh('lid', v, f, 'nose', uv)))
        for k in range(8): a = -.38 + .13 * k; t = np.linspace(0, 1, 9); L = .36 - .02 * abs(k - 4); v, f, uv = tube(np.c_[s * (.045 + L * t * .9), -.285 + .05 * (k % 3) + .16 * t ** 1.6, -.105 + L * t * math.sin(a) - .10 * t ** 2], np.linspace(.0026, .0006, 9), 5); O.append(put(mesh('wh', v, f, 'whisk', uv)))
        arm = hero.group(hero.paw(s, False), 'gp'); arm.matrix_world = Matrix.Translation((s * .17, -.13, -.50)) @ Matrix.Scale(.62, 4) @ Matrix((basis(norm(np.array([0, -1., -.45])))).tolist()).to_4x4(); O.append(arm)
    v, f, uv = tube([(0, -.375, -.082), (0, -.396, -.082), (0, -.408, -.086), (0, -.413, -.088)], [.030, .028, .018, .002], 20); O.append(put(mesh('nose', v, f, 'nose', uv))); [O.append(put(mesh('mouth', *tube([(0, -.399, -.108), (s * .010, -.397, -.124), (s * .036, -.372, -.136), (s * .056, -.330, -.134)], .0030, 6)[:2], 'nose'))) for s in (-1, 1)]; g = np.random.default_rng(2)
    for i in range(26): a, r = g.uniform(0, 6.28), .105 * math.sqrt(g.random()); O.append(put(chunk(40 + i % 6), (r * math.cos(a), .04 + 1.3 * r * math.sin(a), .262 + .05 * (1 - (r / .11) ** 2)), None, g.uniform(.022, .055)))
    for o in O: o.parent = e
    return e
