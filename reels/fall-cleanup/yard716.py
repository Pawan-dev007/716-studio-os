"""The front yard: lawn, old oak, house, driveway, street and the green truck. 1 unit = 10 cm, like the squirrel film."""
import os, sys, math, bpy, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'squirrel'))
import config; config.FOG = 1 / 1500.
import mats; mats.FOG = 1 / 1500.
import geo, world, hero
from geo import noise, fbm, norm, Soup, tube, basis, rot, grid_faces
from world import mesh, put, MAT, LIB, lay
from mathutils import Matrix
hx = mats.hx
TREE = np.array([-5., 60.]); RT = 4.4            # the oak, 90 cm thick
DRIVE = (44., 76.); FRONT = 176.                 # driveway from x to x, front wall of the house
def ground(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float); r = np.hypot(x - TREE[0], y - TREE[1]); a = np.arctan2(y - TREE[1], x - TREE[0])
    h = .5 * noise(x / 40, y / 40, 2.2) + .12 * noise(x / 9, y / 9, 5.1); fl = 1 + .8 * np.maximum(0, np.cos(a * 5 + 1.)) ** 3
    h = h + 2.4 * np.exp(-np.maximum(r - RT, 0) / (1.5 * fl)); k = np.clip((x - DRIVE[0] + 3) / 3, 0, 1) * np.clip((DRIVE[1] + 3 - x) / 3, 0, 1)
    return h * (1 - k)
world.ground = ground; world.OAK = TREE

# ------------------------------------------------------------------ materials
def siding(col):
    def f(g):
        co = g.coords(); z = g.new('ShaderNodeSeparateXYZ', ins={0: co}).outputs[2]; q = g.m('FRACT', g.m('DIVIDE', z, 1.1)); n = g.noise(g.scale(co, .05, .05, 1.2), 3., 4, .6)
        c = g.mix(g.rng(q, .0, .09, .75, 0.), col, (.03, .03, .03, 1)); c = g.mix(g.rng(n, .4, .7, 0, .25), c, (.30, .28, .25, 1)); return g.bsdf(c, .6, .3, g.bump(q, .8, .25))
    return f
def shingle(g):
    co = g.coords('Object'); b = g.new('ShaderNodeTexBrick', ins={'Vector': g.scale(co, 1, 1, 1), 'Scale': .5, 'Mortar Size': .02, 'Color1': (.055, .05, .05, 1), 'Color2': (.12, .105, .10, 1), 'Mortar': (.015, .014, .014, 1)}); return g.bsdf(b.outputs[0], .9, .2)
def flat(col, rough=.6, spec=.4, nz=.15, **kw):
    def f(g):
        co = g.coords(); n = g.noise(co, .9, 5, .65); return g.bsdf(g.mix(g.rng(n, .3, .75, 0., nz * 3), col, tuple(x * .45 for x in col[:3]) + (1,)), rough, spec, g.bump(n, nz, .05), **kw)
    return f
def concrete(g):
    co = g.coords(); n, m = g.noise(co, .25, 6, .7), g.noise(co, 9., 4, .7); c = g.ramp(g.m('ADD', g.m('MULTIPLY', n, .6), g.m('MULTIPLY', m, .4)), [(.3, '#77716a'), (.5, '#98928a'), (.7, '#b4aea5')])
    y = g.new('ShaderNodeSeparateXYZ', ins={0: co}).outputs[1]; q = g.m('ABSOLUTE', g.m('SUBTRACT', g.m('FRACT', g.m('DIVIDE', y, 30.)), .5)); c = g.mix(g.rng(q, .485, .495), c, (.05, .045, .04, 1)); return g.bsdf(c, .85, .25, g.bump(m, .4, .05))
def asphalt(g): co = g.coords(); n = g.noise(co, 14., 4, .7); return g.bsdf(g.mix(g.rng(n, .35, .7), (.03, .03, .032, 1), (.13, .125, .12, 1)), .8, .3, g.bump(n, .6, .05))
def window(g):
    co = g.coords(); n = g.noise(co, .12, 3); e = g.new('ShaderNodeEmission', ins={'Color': (1., .66, .34, 1), 'Strength': g.rng(n, .35, .7, .12, 1.1)}).outputs[0]; return g.mixs(.45, g.bsdf((.02, .03, .04, 1), .03, .8), e)
GRASS = [(0, '#2a4a14'), (.35, '#38601a'), (.7, '#4d7324'), (.90, '#6c8434'), (1, '#a09458')]
def lawn(g):
    """What is under and beyond the real blades."""
    co = g.coords(); n = g.noise(co, .35, 5, .7); f = g.noise(g.scale(co, 3, 1, 1), 5., 4, .75); far = g.rng(g.new('ShaderNodeLightPath').outputs['Ray Length'], 25., 90.)
    a = g.ramp(f, [(.3, '#1a1a0a'), (.55, '#2c3a10'), (.75, '#4a5c1c')]); b = g.ramp(g.m('ADD', g.m('MULTIPLY', n, .5), g.m('MULTIPLY', f, .5)), [(.3, '#2b4a15'), (.5, '#3c601d'), (.7, '#527428')])
    return g.bsdf(g.mix(far, a, b), .9, .15, g.bump(f, 1., .2))
def tarpm(g):
    uv = g.new('ShaderNodeAttribute', attribute_name='leafuv').outputs['Vector']; co = g.coords(); n = g.noise(co, 2.2, 5, .65); w = g.new('ShaderNodeTexChecker', ins={'Vector': g.scale(uv, 1, 1, 1), 'Scale': 420.}).outputs[1]; c = g.mix(g.rng(n, .35, .75, 0., .5), (.025, .11, .30, 1), (.10, .19, .32, 1))
    return g.bsdf(c, .48, .4, g.bump(g.m('ADD', g.m('MULTIPLY', n, 1.), g.m('MULTIPLY', w, .06)), .8, .16))
def extra():
    M = mats.mat; MAT.update(ply=M('ply', flat((.50, .33, .17, 1), .8, .2, .25)), lawn=M('lawn', lawn), blade=M('blade', mats.green(GRASS, .42, .5)), siding=M('siding', siding((.56, .55, .50, 1))), siding2=M('siding2', siding((.20, .27, .33, 1))), shingle=M('shingle', shingle),
        trim=M('trim', flat((.66, .65, .61, 1), .55, .35, .06)), door=M('door', flat((.30, .035, .025, 1), .35, .5, .03)), window=M('window', window), concrete=M('concrete', concrete), asphalt=M('asphalt', asphalt), brick=M('brick', flat((.24, .10, .07, 1), .85, .2, .4)),
        black=M('black', flat((.018, .018, .02, 1), .45, .45, .05)), oran7=M('oran7', flat((.85, .20, .015, 1), .38, .5, .03)), wood=M('wood', flat((.52, .36, .19, 1), .55, .35, .12)), green7=M('green7', flat((.03, .22, .06, 1), .45, .45, .05)), tarp=M('tarp', tarpm), hedge=M('hedge', lambda g: mats.leafy(g, [(0, '#24401a'), (.6, '#3c5c22'), (1, '#5c6a28')], .3, False, False, .5, 3.7)))

# ------------------------------------------------------------------ lawn
def tuft(size, n, h, w, seed):
    """A square patch of mown grass."""
    g = np.random.default_rng(seed); p = np.c_[g.uniform(-size / 2, size / 2, (n, 2)), np.zeros(n)]; a = g.uniform(0, 6.283, n); d = np.c_[np.cos(a), np.sin(a), 0 * a]; s = np.c_[-d[:, 1], d[:, 0], 0 * a]
    H = h * g.uniform(.65, 1.1, n); lean = np.abs(g.normal(.0, .45, n)); t = np.array([0, .4, .75, 1.]); V = p[:, None] + d[:, None] * (lean * H)[:, None, None] * (t ** 2)[None, :, None] + np.array([0, 0, 1.]) * (H[:, None] * (t - .12 * lean[:, None] * t ** 2))[..., None]
    W = w * g.uniform(.7, 1.2, n)[:, None] * np.array([.8, 1., .7, .10]); A, B = V - s[:, None] * W[..., None], V + s[:, None] * W[..., None]; v = np.stack([A, B], 2).reshape(-1, 3); q = (np.arange(n)[:, None] * 8 + np.arange(3) * 2).ravel()
    return mesh(f'tuft{size}{seed}', v, np.c_[q, q + 1, q + 3, q + 2], 'blade', np.c_[np.tile(np.repeat(t, 2), n), np.tile([0., 1.], 4 * n)], np.repeat(g.random(n) ** 1.0, 8))
def grass(cx, cy, near, far, g, skip=None, h=.62):
    """Real blades close to the camera, coarser patches further off."""
    N = [tuft(2.5, 1100, h, .022, 100 + i) for i in range(5)]; F = [tuft(8., 2600, h * 1.05, .05, 200 + i) for i in range(4)]
    def ok(x, y): return not (DRIVE[0] - 2 < x < DRIVE[1] + 2) and y < FRONT - 26 and y > -92 and np.hypot(x - TREE[0], y - TREE[1]) > RT + .6 and not (skip and skip(x, y))
    def cell(L, s, r0, r1):
        for x in np.arange(cx - r1, cx + r1, s):
            for y in np.arange(cy - r1, cy + r1, s):
                r = np.hypot(x - cx, y - cy)
                if r0 <= r < r1 and ok(x, y): put(L[g.integers(len(L))], (x + g.normal(0, .1), y + g.normal(0, .1), ground(x, y) - .02), lay(world.tangent(ground, x, y), g.integers(4) * math.pi / 2), (1, 1, g.uniform(.85, 1.15)))
    cell(N, 2.3, 0, near); cell(F, 6.4, near - 3, far)
def floor():
    def sheet(xs, ys, nm, drop=0.):
        X, Y = np.meshgrid(xs, ys, indexing='ij'); put(mesh(nm, np.stack([X, Y, ground(X, Y) + .05 * noise(X * 1.3, Y * 1.3) - drop], -1).reshape(-1, 3), grid_faces(len(xs), len(ys)), 'lawn'))
    sheet(np.arange(-34, 34.1, .5), np.arange(-20, 100.1, .5), 'near'); sheet(np.arange(-700, 701, 10.), np.arange(-90, 900, 10.), 'far', .35)
    box((DRIVE[0], DRIVE[1]), (-120, FRONT + 60), (-3, .12), 'concrete'); box((-700, 700), (-118, -103), (-3, .15), 'concrete'); box((-700, 700), (-260, -128), (-3, -.9), 'asphalt'); box((-700, 700), (-128, -126), (-3, .1), 'concrete')

# ------------------------------------------------------------------ houses
def box(x, y, z, m, bev=0.):
    v = [(a, b, c) for a in x for b in y for c in z]; me = mesh('box', v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m, smooth=False); o = put(me)
    if bev: q = o.modifiers.new('b', 'BEVEL'); q.width = bev; q.segments = 2
    return o
def poly(P, m): return put(mesh('poly', P, [tuple(range(len(P)))] if len(P) != 3 else [(0, 1, 2)], m, smooth=False))
def house(x0, y0, w, dep, sid, door=True, H=54.):
    """Two floors, clapboard, gable to the street, open porch: a normal Buffalo house."""
    x1, cx, top = x0 + w, x0 + w / 2, H + w * .52; box((x0, x1), (y0, y0 + dep), (4, H), sid); box((x0 - .4, x1 + .4), (y0 - .4, y0 + dep), (-2, 4.2), 'brick'); poly([(x0, y0, H), (x1, y0, H), (cx, y0, top)], sid); poly([(x0, y0 + dep, H), (x1, y0 + dep, H), (cx, y0 + dep, top)], sid)
    for s in (-1, 1):
        ex, ez = cx + s * (w / 2 + 4.5), H - 4.2; a, b = y0 - 4.5, y0 + dep + 4; poly([(cx, a, top + .8), (ex, a, ez + .8), (ex, b, ez + .8), (cx, b, top + .8)], 'shingle'); poly([(cx, a, top + .8), (ex, a, ez + .8), (ex, a, ez - 1.6), (cx, a, top - 1.8)], 'trim'); poly([(cx, a, top - .5), (ex, a, ez - .5), (ex, y0, ez - .5), (cx, y0, top - .5)], 'trim'); box((ex - .4, ex + .6) if s > 0 else (ex - .6, ex + .4), (a, b), (ez - 1., ez + .9), 'trim')
    def win(x, z, ww, hh):
        box((x - 1.1, x + ww + 1.1), (y0 - .7, y0 + .2), (z - 1.2, z + hh + 1.4), 'trim', .1); box((x, x + ww), (y0 - .85, y0 - .6), (z, z + hh), 'window'); box((x, x + ww), (y0 - 1.05, y0 - .6), (z + hh / 2 - .3, z + hh / 2 + .3), 'trim'); box((x - 1.5, x + ww + 1.5), (y0 - 1.6, y0), (z - 1.7, z - .9), 'trim')
    for u in (.16, .62): win(x0 + w * u, 35, w * .19, 14)
    win(cx - 3.5, H + 6, 7, 10); win(x0 + w * .10, 14, w * .28, 15)
    dx = x0 + w * .64; box((dx - 1.3, dx + 11.3), (y0 - .7, y0 + .2), (6, 28.5), 'trim', .1); box((dx, dx + 10), (y0 - .9, y0 - .5), (6, 27), 'door'); box((dx + 2, dx + 8), (y0 - 1.1, y0 - .8), (17, 24.5), 'window')
    py = y0 - 22; box((x0, x1), (py, y0), (4.4, 6), 'trim', .1); box((x0, x1), (py + .8, py + 1.2), (0, 4.4), 'brick'); box((x0 - 1, x1 + 1), (py, py + 2), (29.5, 32), 'trim', .1); P = [(x0 - 3, py - 3, 32), (x1 + 3, py - 3, 32), (x1 + 3, y0, 36), (x0 - 3, y0, 36)]; poly(P, 'shingle'); poly([(a, b, c - .6) for a, b, c in P], 'trim')
    X = [x0 + 1 + (w - 2) * u for u in (0, .31, .60, 1)]
    for x in X: box((x - .8, x + .8), (py + .3, py + 1.9), (6, 29.5), 'trim', .15); box((x - 1.2, x + 1.2), (py, py + 2.2), (6, 7.2), 'trim', .1); box((x - 1.2, x + 1.2), (py, py + 2.2), (28.3, 29.5), 'trim', .1)
    for a, b in ((X[0], X[1]), (X[1], X[2])):
        box((a, b), (py + .7, py + 1.5), (14, 14.8), 'trim'); box((a, b), (py + .7, py + 1.5), (7.4, 8), 'trim')
        for q in np.arange(a + 1.6, b - .8, 1.4): box((q - .2, q + .2), (py + .9, py + 1.3), (8, 14), 'trim')
    for i in range(3): box((dx - 2, dx + 12), (py - 3 * (i + 1), py - 3 * i), (-1, 4.5 - 1.5 * i), 'concrete', .1)
def hedge(x0, x1, y, h, dep, g, n=2600):
    S = Soup(); vs = [geo.small_leaf(.9, .34, i, 5) for i in range(5)]
    for _ in range(n):
        q = np.array([g.uniform(x0, x1), g.uniform(0, 1), g.uniform(0, 1)]); f = g.integers(3); q[1 + (f > 0)] = 1. if f else 0.; p = np.array([q[0], y + q[1] * dep, q[2] * h]) + g.normal(0, .35, 3); p[2] += .8 * noise(p[0] * .2, p[1] * .2); v, F, uv = vs[g.integers(5)]
        S.add(v @ basis(norm(g.normal(size=3) + [0, -.7, .8]), g.uniform(0, 6)).T * g.uniform(.8, 1.4) + p, F, uv, g.random())
    a, b, c, r = S.get(); put(mesh('hedge', a, b, 'hedge', c, r)); box((x0 + .5, x1 - .5), (y + .5, y + dep - .5), (0, h - .8), 'hedge')

# ------------------------------------------------------------------ the oak
def oak(g, leaves=.06):
    """Same bark as the forest oak, half as thick, nearly bare. leaves is the share of twigs that still hold on."""
    z = np.r_[np.arange(-1.5, 14, .12), np.arange(14, 60, .3)]; gz = float(ground(TREE[0] + RT + 4, TREE[1])); P = np.c_[TREE[0] + .5 * np.sin(z / 19), TREE[1] + .4 * np.sin(z / 14 + 1), z + gz - .3]; R0 = RT * (1 - .0035 * np.maximum(z, 0))
    def bk(th, s_, r):
        h = s_ - 1.5; fl = (.16 + .30 * np.maximum(0, np.cos(th * 5 + 1.)) ** 2.4) * np.exp(-np.maximum(h, 0) / 2.4); c, d = np.cos(th) * 3.1, np.sin(th) * 3.1; w = .5 * geo.fbm(c * .8, d * .8, s_ * .10, 3); q = np.abs(geo.noise(c * 2.7 + w, d * 2.7, s_ * .20)) ** .8; return r * fl + .42 * q + .10 * geo.fbm(c * 6, d * 6, s_ * 1.6, 3)
    v, f, uv = tube(P, R0, 300, bk); put(mesh('oak', v, f, 'bark', uv)); base = gz - .3
    wood, tips = geo.tree(77, 150, 6., .30, 900); a, b, c, r = wood.get(); s = .62; o = [TREE[0], TREE[1], base]; put(mesh('crown', a * s, b, 'bark', c), o)
    lv = Soup(); tw = [geo.twig(700 + i, 13, 5) for i in range(6)]
    for p, d in tips:
        if g.random() > leaves: continue
        q = tw[g.integers(6)][1].get(); lv.add(q[0] @ basis(d, g.uniform(0, 6.28)).T * .8 + p * s, q[1], q[2], np.modf(q[3] + g.random() * .3)[0])
    a, b, c, r = lv.get(); put(mesh('crownl', a, b, 'canopy', c, r), o); return v
def maples():
    """Full round street trees in late October colours: 3 shapes, 3 colours."""
    out = []; M = mats.mat; MAT.update(gold=M('gold', lambda g: mats.leafy(g, [(0, '#8a6a18'), (.5, '#b8862a'), (1, '#c9a240')], .5, False, False, .5, 3.7)), rust=M('rust', lambda g: mats.leafy(g, [(0, '#7a3414'), (.5, '#a4501c'), (1, '#b8742c')], .5, False, False, .5, 3.7)), olive=M('olive', lambda g: mats.leafy(g, [(0, '#4a5a1e'), (.5, '#6a7228'), (1, '#94842e')], .5, False, False, .5, 3.7)))
    for i in range(3):
        g = np.random.default_rng(900 + i); wood, tips = geo.tree(90 + i, 105 + 12 * i, 2.7, .24, 620); S = Soup(); vs = [geo.small_leaf(2.3, .42, k, 4) for k in range(4)]
        for p, d in tips:
            for _ in range(16): v, f, uv = vs[g.integers(4)]; S.add(v @ basis(norm(np.asarray(d) * .3 + g.normal(size=3) + [0, 0, -.3]), g.uniform(0, 6.28)).T * g.uniform(.7, 1.3) + p + g.normal(0, 3.4, 3), f, uv, g.random())
        l = S
        for m in ('gold', 'rust', 'olive'): out.append(world.pair(f'maple{i}{m}', wood, l, 'bark', m))
    return out
def far_trees(g, bare=False):
    for i, (x, y, s) in enumerate(((-120, 250, .75), (-70, 330, .8), (130, 280, .7), (20, 380, .8), (-210, 200, .7), (190, 190, .7), (-160, 420, .8), (90, 440, .8), (-190, 60, .6))): put(LIB['tree'][i % 4], (x, y, -1), rot((0, 0, 1), i * 1.7), s)

# ------------------------------------------------------------------ the truck, set up for fall
TB = '/tmp/claude-0/s/371896340450/scratchpad/tsg/truck716.blend'
def truck(g):
    """The series truck without plow, spreader and snow. Returns the root (it drives towards -x) and the wheels."""
    with bpy.data.libraries.load(TB) as (a, b): b.objects = list(a.objects)
    new = [o for o in b.objects if o]; sc = bpy.context.scene; root = next(o for o in new if o.name.startswith('Truck716')); blade = next(o for o in new if o.name.startswith('blade7')); lose = {blade} | set(blade.children_recursive)
    for o in new:
        n = o.name.split('.')[0]
        if n in ('hopper', 'hopsnow', 'hopf', 'chute', 'stalk', 'plamp', 'plens') or o.type == 'LIGHT': lose.add(o)
        if n == 'Cylinder' and o.parent == root and abs(o.location.x - 2.98) < .02: lose.add(o)
    keep = [o for o in new if o not in lose]; [bpy.data.objects.remove(o) for o in lose]; [sc.collection.objects.link(o) for o in keep if o.name not in sc.collection.objects]
    for m in {s.material for o in keep for s in o.material_slots if s.material}:
        for n in m.node_tree.nodes:
            if n.type == 'MATH' and n.operation == 'MULTIPLY_ADD' and abs(n.inputs[2].default_value + .62) < .01: n.inputs[2].default_value = -5.; n.inputs[1].default_value = 0.
    W = [o for o in keep if o.name.startswith('wheel7')]
    # plywood sides on the bed and a heap of leaves behind
    for x, y, z in (((.92, 2.70), (-.80, -.77), (1.30, 1.78)), ((.92, 2.70), (.77, .80), (1.30, 1.78)), ((.90, .93), (-.80, .80), (1.30, 1.78)), ((2.69, 2.72), (-.80, .80), (1.30, 1.78))): box(x, y, z, 'ply').parent = root
    return root, W
