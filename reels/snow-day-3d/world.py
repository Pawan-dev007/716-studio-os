"""The street: snow that can be plowed, houses, pines, lamps, falling flakes. Driveway runs along Y, street is at y < -13, garage door at y = 1."""
from truck import *
import numpy as np
def fbm(X, Y, s, seed, o=4):
    """fast value noise on numpy grids"""
    r = np.random.RandomState(seed); T = r.rand(256, 256); out = 0; a = 1; tot = 0
    for k in range(o):
        x, y = X * s * 2 ** k + 31.7 * k, Y * s * 2 ** k + 17.3 * k; i, j = np.floor(x).astype(int), np.floor(y).astype(int); u, v = x - i, y - j; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v); g = lambda p, q: T[p & 255, q & 255]
        out = out + a * ((g(i, j) * (1 - u) + g(i + 1, j) * u) * (1 - v) + (g(i, j + 1) * (1 - u) + g(i + 1, j + 1) * u) * v); tot += a; a *= .5
    return out / tot * 2 - 1
sm = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
class Snow:
    HALF = 1.42
    def __init__(s):
        xs = np.concatenate([np.arange(-22, -3.4, .2), np.arange(-3.4, 4.6, .042), np.arange(4.6, 22, .2)]); ys = np.concatenate([np.arange(-40, -15.5, .3), np.arange(-15.5, 1.6, .055), np.arange(1.6, 9, .3)])
        s.X, s.Y = X, Y = np.meshgrid(xs, ys, indexing='ij'); nx, ny = X.shape; s.n1 = fbm(X, Y, .33, 1); s.n2 = fbm(X, Y, 1.7, 2); s.n3 = fbm(X, Y, 7, 3, 3); s.st = fbm(X * 6, Y * .7, 1, 4, 3); s.chunk = np.abs(fbm(X, Y, 3.4, 5, 3))
        i = np.arange(nx * ny).reshape(nx, ny); F = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
        me = bpy.data.meshes.new('snow'); me.from_pydata(np.zeros((nx * ny, 3)).tolist(), [], F.tolist()); me.shade_smooth(); s.me = me; s.o = ob('snowfield', me, m_snow()); s.holes = []; s.set(-99)
        asp = mat('asphalt', '#23262a', .5, coat=.35, bump=(70, .5)); box('drive', (4.2, 16, .1), asp, bev=0, loc=(0, -6.4, -.055)); box('road', (60, 6, .1), asp, bev=0, loc=(0, -17, -.06))
    def set(s, py, extra=None):
        """py = y of the blade; everything behind it (smaller y) on the driveway is cleared"""
        X, Y = s.X, s.Y; h = .50 + .13 * s.n1 + .035 * s.n2 + .006 * s.n3; ax = np.abs(X); h = h * (1 - .42 * sm(1.75 - ax, 0, .5) * (py > -90)); w = s.HALF + .05 * s.n2
        road = sm(-Y, 13.4, 14.0) * (1 - sm(-Y, 19.6, 20.2)); h = h * (1 - road) + road * (.03 + .035 * s.st); h += .42 * (np.exp(-((Y + 13.1) / .42) ** 2) + np.exp(-((Y + 20.6) / .45) ** 2)) * (.7 + s.chunk * .9) * (1 - .8 * (ax < 2) * (py > -13))
        near = np.exp(-np.clip(Y, -99, 1) ** 2 * 0) ; clr = sm(w - ax, -.05, .10) * sm(py - Y, -.03, .05) * sm(Y, -14.2, -13.4); res = -.022 + .034 * s.st + .018 * s.n3
        done = sm(py - Y, -.25, .5) * sm(Y, -13.8, -13.2); bank = done * (.34 * np.exp(-((ax - w - .34) / .30) ** 2) * (.75 + s.chunk * .75 + .25 * s.n2))
        ahead = np.exp(-np.clip(Y - py - .05, 0, 9) / .42) * (Y > py - .1) * sm(1.62 - ax, 0, .3) * (.14 + .26 * s.chunk) * (py > -13.5) * (1 - sm(np.full_like(Y, py), .1, .8) * .3)
        h = (h + ahead + bank) * (1 - clr) + res * clr; h = np.where(Y > .95, np.minimum(h, .5), h)
        for x, y, r, d, rim in s.holes: q = np.hypot(X - x, Y - y); h = h - d * (1 - sm(q, r * .55, r)) * (1 - clr) + rim * np.exp(-((q - r * 1.12) / (r * .22)) ** 2) * (1 - clr)
        if extra is not None: h = extra(X, Y, h)
        s.h = h; s.me.vertices.foreach_set('co', np.stack([X, Y, h], -1).astype('f').ravel()); s.me.update(); s.me.shade_smooth()
    def z(s, x, y): i = np.abs(s.X[:, 0] - x).argmin(); j = np.abs(s.Y[0] - y).argmin(); return float(s.h[i, j])

def slab(name, size, m, parent=None, lump=.04, seed=0, **k):
    """thick lumpy snow slab"""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts: v.co = V((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=size[2] * .42, segments=5, profile=.5, affect='EDGES'); long = [e for e in bm.edges if e.calc_length() > .5]
    for _ in range(4): long = [e for e in bm.edges if e.calc_length() > .32]; bmesh.ops.subdivide_edges(bm, edges=long, cuts=1, use_grid_fill=True) if long else None
    for v in bm.verts: v.co += V((.4, .4, 1)) * lump * noise.fractal(v.co * 1.6 + V((seed, 0, 0)), 1, 2, 3)
    return ob(name, from_bm(bm, name), m, parent, **k)

def house(o, w, d, h, col, wins=(), rise=.62, gsnow=.28, detail=True, trim='#F4F1E8', seed=0):
    """gable faces -Y in local space, front wall at y = 0. wins = [(x, z, w, h)]"""
    root = empty('house', **o); side = mat('side' + col, col, .7); tr = mat('trim', trim, .5); H2 = h + w / 2 * rise; bm = bmesh.new(); p = .19
    def plank(y, x0, x1, z, sgn=1, axis=0):
        a = [(x0, y, z), (x1, y, z), (x1, y - sgn * .035, z), (x0, y - sgn * .035, z), (x0, y, z + p), (x1, y, z + p), (x1, y - sgn * .008, z + p), (x0, y - sgn * .008, z + p)]
        vs = [bm.verts.new(q if axis == 0 else (q[1], q[0], q[2])) for q in a]
        for f in ((0, 1, 2, 3), (4, 5, 6, 7), (3, 2, 6, 7), (0, 1, 5, 4), (0, 3, 7, 4), (1, 2, 6, 5)): bm.faces.new([vs[i] for i in f])
    z = 0
    while z < H2 - .1:
        k = w / 2 if z < h - p else max(0, (H2 - z - p) / rise); plank(0, -k, k, z); z += p
        if z < h: plank(-w / 2, 0, d, z - p, 1, 1); plank(w / 2, 0, d, z - p, -1, 1)
    ob('siding', from_bm(bm, 'siding', False), side, root); box('core', (w - .02, d, h), side, root, 0, loc=(0, d / 2 + .02, h / 2))
    bm = bmesh.new(); vs = [bm.verts.new(q) for q in ((-w / 2, .02, h), (w / 2, .02, h), (0, .02, H2), (-w / 2, d, h), (w / 2, d, h), (0, d, H2))]; bm.faces.new(vs[:3]); bm.faces.new(vs[3:]); ob('gable', from_bm(bm, 'g', False), side, root)
    L = math.hypot(w / 2, w / 2 * rise) + .38; an = math.atan(rise)
    for k in (-1, 1):
        box('corner', (.14, .14, h), tr, root, .015, loc=(k * w / 2, 0, h / 2)); c = V((k * math.cos(an) * L / 2, d / 2 - .1, H2 + .05 - math.sin(an) * L / 2)); r = (0, k * an, 0)
        box('roof', (L, d + .7, .12), mat('shingle', '#2b2f36', .8), root, .02, loc=c, rot=r); box('fascia', (L, .07, .2), tr, root, .015, loc=c + V((0, -d / 2 - .36, -.02)), rot=r); slab('roofsnow', (L + .1, d + .82, gsnow), m_snow(), root, .07, seed + k, loc=c + V((k * math.sin(an), 0, math.cos(an))) * (gsnow * .5 + .03), rot=r)
        if detail:
            ice = mat('ice', '#DCEEFF', .08, coat=1, alpha=.75); rn = random.Random(seed + k)
            for i in range(26): u = rn.uniform(.0, 1); q = c + V((k * math.cos(an) * L * (u - .5), -d / 2 - .38, -k * 0 - math.sin(an) * L * (u - .5) - .10)); l = rn.uniform(.08, .34); lathe('icicle', [(0, -l), (.007, -l * .8), (.02, -l * .3), (.03, 0), (0, .02)], ice, root, 10, 0, loc=q)
    for x, z, a, b in wins: window(root, x, z, a, b)
    return root

def window(root, x, z, a, b, y=-.05, power=4.2):
    tr = mat('trim', '#F4F1E8', .5); g = mat('warm', '#ffffff', .3)
    if not g.get('done'):
        n = N(g); g['done'] = 1; co = n('ShaderNodeSeparateXYZ', [n.obj()]).outputs; f = n.ss(n.math('ADD', co[2], n.math('MULTIPLY', n.noise(2.2, 2, n('ShaderNodeNewGeometry').outputs['Position']), .5)), -.4, .9); n.link(n.mix(f, srgb('#FF7A18'), srgb('#FFC468')), 'Emission Color'); n.b.inputs['Emission Strength'].default_value = power; n.b.inputs['Base Color'].default_value = (.1, .05, .02, 1)
    box('pane', (a, .02, b), g, root, 0, loc=(x, y, z)); cur = mat('curtain', '#E9C48C', .9, emit='#FFB45C', power=1.6)
    for k in (-1, 1): box('curt', (a * .2, .02, b), cur, root, 0, loc=(x + k * a * .39, y - .014, z))
    for q in ((a + .2, .09, .1, 0, b / 2 + .05), (a + .26, .13, .09, 0, -b / 2 - .045), (.1, .09, b, a / 2 + .05, 0), (.1, .09, b, -a / 2 - .05, 0), (a, .05, .035, 0, .0), (.035, .05, b, 0, 0)): box('fr', q[:3], tr, root, .012, 2, loc=(x + q[3], y - .02, z + q[4]))
    blob('sill', [(x + a * u, y - .07, z - b / 2 + .035 + .02 * math.sin(u * 9 + x), .075) for u in (-.5, -.36, -.2, -.05, .1, .25, .4, .5)], m_snow(), root, .025, 4)

def pine_mesh():
    if 'pineM' in bpy.data.meshes: return bpy.data.meshes['pineM']
    rn = random.Random(4); bm = bmesh.new(); T = 11
    for t in range(T):
        u = t / (T - 1); z = .55 + u * 3.5; R = 1.35 * (1 - u) ** .85 + .12; c = int(18 - 10 * u)
        for i in range(c):
            a = i * 2 * PI / c + t * 1.3 + rn.uniform(-.15, .15); L = R * rn.uniform(.85, 1.12); wd = .55 * R / c * 6 * .6 + .05; dr = .34 + rn.uniform(-.06, .1); M = Matrix.Translation((0, 0, z)) @ Matrix.Rotation(a, 4, 'Z'); m = 7; prev = None
            for j in range(m + 1):
                q = j / m; W = wd * math.sin(min(1, q * 1.25 + .12) * PI * .93) * (1 + .28 * (j % 2)) + .004; zz = -dr * L * q ** 1.4 + .10 * L * math.sin(q * PI); row = [bm.verts.new(M @ V((L * q, s * W, zz - .22 * W * abs(s)))) for s in (-1, 0, 1)]
                if prev:
                    for s in (0, 1): bm.faces.new((prev[s], prev[s + 1], row[s + 1], row[s]))
                prev = row
    me = from_bm(bm, 'pineM'); m = snow_top(mat('pineG', '#15402F', .8, sheen=.3), .30, 5); me.materials.append(m); return me
def pine(x, y, s=1, r=0, z=.35):
    o = ob('pine', pine_mesh(), None, None, loc=(x, y, z), rot=(0, 0, r), scale=(s, s, s * 1.08)); 
    if not o.modifiers: so = o.modifiers.new('so', 'SOLIDIFY'); so.thickness = .07; so.offset = -1
    cyl('trunk', .12 * s, 1 * s, mat('bark', '#3a2618', .9), None, loc=(x, y, z + .3 * s)); return o

def lamp(x, y, z=.3, power=260):
    blk = mat('iron', '#14171a', .5, coat=.2); lathe('post', [(.16, 0), (.17, .05), (.1, .12), (.07, .3), (.05, .6), (.045, 2.7), (.07, 2.78), (.11, 2.82), (.0, 2.84)], blk, None, 24, 1, loc=(x, y, z)); lathe('globe', [(.09, 0), (.17, .12), (.2, .28), (.13, .42), (0, .46)], mat('globe', '#ffffff', .4, emit='#FFC67A', power=9), None, 28, 1, loc=(x, y, z + 2.84)); blob('cap', [(0, 0, 0, .15, .15, .09), (.05, 0, .03, .1, .1, .07)], m_snow(), None, .03, 4, loc=(x, y, z + 3.36))
    l = bpy.data.lights.new('lamp', 'POINT'); l.energy = power; l.color = srgb('#FFC67A')[:3]; l.shadow_soft_size = .2; ob('lampL', l, None, loc=(x, y, z + 3.1))

def bulbs(pts, every=.32, power=22):
    cols = ['#FFD27A']; me = {}; d = 0; w = mat('wire', '#0c1a10', .7)
    for a, b in zip(pts, pts[1:]):
        a, b = V(a), V(b); n = max(1, int((b - a).length / every)); 
        for i in range(n): p = a.lerp(b, i / n) + V((0, 0, -.05 - .03 * (i % 2))); ball('bulb', .034, mat('bulb', '#FFD27A', .3, emit='#FFC25E', power=power), None, 12, loc=p, scale=(1, 1, 1.35))

def flakes(c, size, n, sec, seed=0, r=(.008, .02), vel=(.25, -.15, -1.15), fps=24, groups=5):
    """rigid sheets of snow, each drifting its own way, so motion blur works and the cost stays low"""
    m = mat('flake', '#FFFFFF', .7, emit='#C9DBFF', power=.35); rn = random.Random(seed); b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=1, radius=1); bmesh.ops.smooth_vert(b, verts=b.verts[:], factor=0); ico = [V(v.co) for v in b.verts]; b.verts.index_update(); F = [[v.index for v in f.verts] for f in b.faces]; b.free()
    for g in range(groups):
        k = rn.uniform(.75, 1.3); ve = V((vel[0] * rn.uniform(.2, 1.8), vel[1] * rn.uniform(.3, 1.6), vel[2] * k)); Hh = size[2] + abs(ve.z) * sec; vs = []; fs = []
        for i in range(n // groups):
            p = V((rn.uniform(-.5, .5) * (size[0] + 1.5), rn.uniform(-.5, .5) * (size[1] + 1.5), rn.uniform(0, Hh) - size[2] / 2)); q = rn.uniform(*r); o = len(vs); vs += [p + v * q for v in ico]; fs += [[o + j for j in f] for f in F]
        me = bpy.data.meshes.new('flk'); me.from_pydata(vs, [], fs); me.shade_smooth(); o = ob('flakes', me, m, None, loc=c); 
        for f in (0, int(sec * fps) + 2): o.location = V(c) + ve * (f / fps); o.keyframe_insert('location', frame=f)
        linear(o)

def linear(o):
    for fc in curves(o):
        for k in fc.keyframe_points: k.interpolation = 'LINEAR'
def curves(o):
    a = o.animation_data and o.animation_data.action
    if not a: return []
    if hasattr(a, 'fcurves'): return a.fcurves
    return [c for l in a.layers for st in l.strips for b in st.channelbags for c in b.fcurves]

def sky(top='#0E2347', mid='#3E68A8', low='#E39A8C', power=.75):
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; t = w.node_tree; bg = t.nodes['Background']; n = N.__new__(N); n.t = t; n.b = bg
    z = n('ShaderNodeSeparateXYZ', [n('ShaderNodeTexCoord').outputs['Generated']]).outputs[2]; c = n.mix(n.ss(z, -.02, .16), srgb(low), srgb(mid)); c = n.mix(n.ss(z, .10, .62), c, srgb(top)); n.link(c, 'Color'); bg.inputs[1].default_value = power
    l = bpy.data.lights.new('moon', 'SUN'); l.energy = 1.1; l.angle = rad(9); l.color = srgb('#8FB6FF')[:3]; ob('moon', l, None, rot=(rad(48), 0, rad(-52)))

def street(neigh=True):
    sky(); s = Snow()
    g = house(dict(loc=(0, 1, 0)), 5.6, 6, 2.75, '#5C7F92', [(0, 3.45, .9, .62)], .58, seed=1); m = house(dict(loc=(6.6, 2.6, 0)), 7.6, 6.5, 4.7, '#5C7F92', [(-1.9, 4.0, 1.1, 1.35), (1.9, 4.0, 1.1, 1.35), (1.9, 1.75, 1.7, 1.5), (0, 5.75, .75, .75)], .72, .34, seed=5)
    # garage door
    wh = mat('gdoor', '#EDEAE0', .45, coat=.15); tr = mat('trim'); box('gd', (4.1, .08, 2.3), wh, g, .02, loc=(0, -.05, 1.2))
    for i in range(4):
        for j in range(4):
            if j == 3: box('gw', (.78, .03, .36), mat('warm'), g, .01, loc=(-1.5 + i, -.10, 2.0))
            else: box('gp', (.8, .05, .40), wh, g, .022, loc=(-1.5 + i, -.095, .33 + j * .545))
    for q in ((4.5, .12, .2, 0, 2.45), (.2, .12, 2.4, 2.15, 1.2), (.2, .12, 2.4, -2.15, 1.2)): box('gt', q[:3], tr, g, .02, loc=(q[3], -.09, q[4]))
    # porch
    P = empty('porch', loc=(4.75, 2.6, 0)); wd = mat('deck', '#8b8f92', .7); box('deck', (2.9, 1.7, .5), wd, P, .03, loc=(0, -.85, .28)); box('step', (1.5, .5, .28), wd, P, .03, loc=(-.2, -1.95, .16)); box('door', (.95, .08, 2.0), mat('door', '#A9271F', .35, coat=.5), P, .02, loc=(0, -.08, 1.55)); ball('knob', .045, mat('brass', '#E0B050', .2, 1), P, loc=(.36, -.15, 1.5)); window(P, 0, 2.05, .5, .55, -.13, 5)
    for q in ((1.2, .1, .13, 0, 2.62), (.13, .1, 2.1, .54, 1.55), (.13, .1, 2.1, -.54, 1.55)): box('dt', q[:3], tr, P, .02, loc=(q[3], -.09, q[4]))
    for k in (-1, 1): box('post', (.15, .15, 2.35), tr, P, .02, loc=(k * 1.3, -1.6, 1.65))
    box('beam', (3.0, .18, .2), tr, P, .02, loc=(0, -1.6, 2.9)); box('proof', (3.3, 2.0, .1), mat('shingle'), P, .02, loc=(0, -.92, 3.08), rot=(rad(12), 0, 0)); slab('psnow', (3.45, 2.1, .32), m_snow(), P, .06, 3, loc=(0, -.95, 3.30), rot=(rad(12), 0, 0)); slab('dsnow', (2.6, .5, .2), m_snow(), P, .04, 8, loc=(0, -1.5, .6))
    l = bpy.data.lights.new('porch', 'POINT'); l.energy = 70; l.color = srgb('#FFB765')[:3]; l.shadow_soft_size = .12; ob('porchL', l, None, P, loc=(.75, -.4, 2.45)); ball('pl', .09, mat('globe', '#ffffff', .4, emit='#FFC67A', power=9), P, 20, loc=(.75, -.16, 2.35))
    H2 = 2.75 + 2.8 * .58; bulbs([(-3.05, .55, 2.55), (0, .55, H2 - .12), (3.05, .55, 2.55)]); bulbs([(3.35, .90, 2.86), (6.15, .90, 2.86)])
    for x, y, q in ((-4.6, .2, 1.05), (-6.4, 2.6, 1.5), (-8.6, -1.4, 1.2), (-5.6, -7.5, .8), (11.6, -.4, 1.25), (9.2, -3.2, .62), (-10.5, 4, 1.7), (13.6, 3, 1.6), (6.9, -8.6, .95)): pine(x, y, q, x)
    for x, y, r in ((7.2, 1.5, .5), (8.2, 1.6, .55), (9.2, 1.5, .5)): blob('bush', [(0, 0, 0, r), (r * .5, .1, .05, r * .7), (-r * .5, 0, 0, r * .7)], snow_top(mat('bushG', '#1c4a2c', .9), .4), None, .06, 3, .06, 5, loc=(x, y, .65))
    lamp(-3.6, -11.8); lamp(9.5, -12, power=200)
    if neigh:
        q = dict(detail=False, gsnow=.3); wn = [(-1.6, 1.6, 1.2, 1.2), (1.6, 1.6, 1.2, 1.2), (0, 4.1, 1.3, 1.3)]; up = PI
        for x, w, c in ((-13.5, 7, '#8A4B3C'), (-4.6, 7.4, '#C9B48A'), (4.8, 6.8, '#7C8C6A'), (13.6, 7.4, '#51657D')): house(dict(loc=(x, -25.5, 0), rot=(0, 0, up)), w, 6, 3.4, c, wn, .8, seed=int(x), **q)
        house(dict(loc=(-14.5, 3, 0)), 7, 6, 3.6, '#B9A98C', wn, .8, seed=9, **q); house(dict(loc=(17.5, 3.5, 0)), 7, 6, 3.6, '#8A4B3C', wn, .8, seed=19, **q)
        for x, y, r in ((-9, -23, 1.3), (.2, -23.4, 1.0), (9.3, -23, 1.4), (18.6, -23, 1.5), (-18, -22, 1.4)): pine(x, y, r, x)
        lamp(1.5, -21.2, power=220); lamp(-10, -21.2, power=220)
    return s
