"""Biscuit's street on a bright December morning: a dusting of snow, Christmas lights, back yard, Rose's house and the green and white truck.
Builds on squirrel-snow/snowyard.py. 1 unit = 10 cm."""
import os, sys, math, bpy, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); [sys.path.insert(0, os.path.join(HERE, '..', p)) for p in ('squirrel', 'fall-cleanup', 'squirrel-snow')]
import snowyard as N, snowfilm as F, tools716 as W7
from snowyard import Y, mats, geo, world, hero, TREE, RT, LAMP, UP, SM, noise, fbm, norm, tube, basis, rot, grid_faces, mesh, put, MAT, LIB, lay, box, poly, light, Soup, FRONT, DRIVE, cap, slab
from shots import keyed, M4, ss, lerp, wob
from mathutils import Matrix
FAR = -390.; ROSE = np.array([-36., FAR + 19.4]); PATHR = (-43.5, -28.5)            # front wall of the far houses; where Rose stands; her front path
ORIG = dict(H=N.H, slab=N.slab)
N.SKYS.update(day=dict(top=(.115, .225, .46), mid=(.30, .42, .60), low=(.62, .62, .63), glow=(1.9, 1.25, .75), g=.7, sun=(9., 5.6, 2.8)), eve=dict(top=(.010, .018, .050), mid=(.028, .042, .092), low=(.075, .080, .115), glow=(.14, .085, .075), g=.5))
LT = dict(d=1.15, night=False)
def H1(x, y):
    """A dusting: grass tips show, everything people walk on is swept, the street is wet with white edges."""
    x, y = np.asarray(x, float), np.asarray(y, float); r = np.hypot(x - TREE[0], y - TREE[1]); fine = .05 * noise(x / 1.5, y / 1.5, 4.) + .03 * noise(x / .45, y / .45, 1.); L = N.lumps(x, y)
    d = LT['d'] * np.maximum(.12, 1 + .55 * noise(x / 30, y / 30, 1.) + .45 * noise(x / 7.5, y / 7.5, 4.)) + fine - .9 * np.exp(-np.maximum(r - RT, 0) / 1.6); h = Y.ground(x, y) + d
    def bare(h, x0, x1, y0, y1, low=-.25, e=1.): w = .5 * noise(x / 2.1, y / 2.1, 5.) + .2 * noise(x / .7, y / .7, 2.); c = SM(x0 - .4 * e + w, x0 + .8 * e + w, x) * SM(x1 + .4 * e + w, x1 - .8 * e + w, x) * SM(y0 - .4 * e + w, y0 + .8 * e + w, y) * SM(y1 + .4 * e + w, y1 - .8 * e + w, y); return h * (1 - c) + c * low + 4 * c * (1 - c) * (.35 + .45 * np.abs(L))
    h = bare(h, DRIVE[0], DRIVE[1], -128, FRONT + 60); h = bare(h, -720, 820, -118, -103); h = bare(h, -720, 820, -286, -271)
    for (a, b), (p, q) in N.WALK: h = bare(h, a, b, p, q)
    h = bare(h, -46, 26, FRONT + 111, FRONT + 173, .20)
    h = bare(h, PATHR[0], PATHR[1], FAR + 30.5, -259)
    st = SM(-125, -129, y) * SM(-263, -259, y); ruts = sum(np.exp(-((y - c + .8 * noise(x / 25, 3.)) / 5.) ** 2) for c in (-153, -170, -218, -235)); edge = np.exp(-((y + 131) / 2.6) ** 2) + np.exp(-((y + 257) / 2.6) ** 2); s_ = -.80 + .30 * noise(x / 9, y / 5, 3.) + .16 * L - .45 * ruts + 1.5 * edge * (.6 + .5 * np.abs(L)); return h * (1 - st) + st * s_
def thin_slab(a, b, c, d, th=3.2, *k, **q): return ORIG['slab'](a, b, c, d, th * .30, *k, **q)
def setup():
    N.H = H1; N.slab = thin_slab; N.H = H1
hz = lambda x, y: float(H1(x, y))

# ------------------------------------------------------------------ materials
def bulbm(on):
    def f(g):
        s = g.bsdf((.80, .50, .22, 1), .08, .6, None, Transmission_Weight=.55, IOR=1.3); return g.mixs(.75, s, g.new('ShaderNodeEmission', ins={'Color': (1., .50, .16, 1), 'Strength': on}).outputs[0]) if on else s
    return f
def glowm(g):
    """An unlit bulb with a light behind it: bright in the middle, amber at the rim."""
    s = g.bsdf((.62, .33, .12, 1), .10, .7); lw = g.new('ShaderNodeLayerWeight', ins={'Blend': .5}).outputs['Facing']; c = g.ramp(lw, [(0., (1., .72, .34, 1)), (.35, (1., .50, .16, 1)), (.75, (.55, .17, .03, 1)), (1., (.25, .06, .01, 1))]); return g.mixs(.8, s, g.new('ShaderNodeEmission', ins={'Color': c, 'Strength': 1.}).outputs[0])
def cedar(g):
    co = g.coords(); n, m = g.noise(g.scale(co, 3., 3., .25), 1.4, 5, .65), g.noise(co, .11, 3); c = g.ramp(g.m('ADD', g.m('MULTIPLY', n, .65), g.m('MULTIPLY', m, .35)), [(.3, (.085, .055, .036, 1)), (.5, (.19, .125, .080, 1)), (.72, (.30, .22, .155, 1))]); return g.bsdf(c, .78, .25, g.bump(n, .6, .05))
def paver(g):
    co = g.coords(); b = g.new('ShaderNodeTexBrick', ins={'Vector': co, 'Scale': .22, 'Mortar Size': .018, 'Color1': (.21, .19, .175, 1), 'Color2': (.30, .27, .24, 1), 'Mortar': (.05, .045, .04, 1)}); n = g.noise(co, 2.6, 5, .7); return g.bsdf(g.mix(g.rng(n, .3, .75, 0., .4), b.outputs[0], (.12, .11, .10, 1)), .85, .25, g.bump(g.m('ADD', b.outputs[1], g.m('MULTIPLY', n, -.4)), .5, .06))
def stone(g):
    co = g.coords(); r = g.new('ShaderNodeObjectInfo').outputs['Random']; n = g.noise(co, .9, 6, .7); c = g.mix(r, (.16, .145, .13, 1), (.30, .275, .245, 1)); return g.bsdf(g.mix(g.rng(n, .3, .7, 0., .6), c, (.09, .085, .08, 1)), .88, .25, g.bump(n, .9, .12))
def nylon(col, glow=.0):
    def f(g):
        co = g.coords(); n = g.noise(co, .8, 5, .6); s = g.bsdf(g.mix(g.rng(n, .3, .7, 0., .25), (*col, 1), (*[v * .75 for v in col], 1)), .42, .45, g.bump(n, .35, .10), Sheen_Weight=.1); return g.mixs(.18, s, g.new('ShaderNodeEmission', ins={'Color': (*col, 1), 'Strength': glow}).outputs[0]) if glow else s
    return f
def clear(g): return g.mixs(.93, g.bsdf((.01, .012, .012, 1), .03, .8), g.new('ShaderNodeBsdfTransparent').outputs[0])
def materials():
    M = mats.mat; P = N.paint; MAT.update(bulb=M('bulb', bulbm(9.)), bulboff=M('bulboff', bulbm(0)), glow1=M('glow1', glowm), cord=M('cord', Y.flat((.010, .055, .018, 1), .5, .4, .0)), cedar=M('cedar', cedar), paver=M('paver', paver), stone=M('stone', stone), nywhite=M('nywhite', nylon((.80, .82, .86), .5)), nyred=M('nyred', nylon((.55, .02, .025), .3)), nyblack=M('nyblack', nylon((.012, .012, .014))), nyor=M('nyor', nylon((.80, .20, .02), .4)), clear=M('clear', clear, fog=False), seed=M('seed', Y.flat((.38, .25, .11, 1), .7, .3, .2)),
        alu=M('alu', P((.50, .51, .53), .32, .2, 1.)), rail7=M('rail7', P((.72, .19, .02), .45, .2)), bin7=M('bin7', Y.flat((.02, .16, .055, 1), .45, .4, .03)), binlid=M('binlid', Y.flat((.55, .55, .53, 1), .45, .4, .03)), porch=M('porchl', N.em((1., .62, .27), 14.)), rose=M('rosew', Y.siding((.62, .55, .42, 1))), peanut=M('peanut', shellm), needle=M('needle', Y.flat((.018, .085, .030, 1), .6, .3, .1)), warmin=M('warmin', N.em((1., .60, .28), .9)))
def shellm(g):
    co = g.coords(); n = g.noise(co, 9., 5, .65); w = g.new('ShaderNodeTexVoronoi', ins={'Vector': g.scale(co, 1., 1., .55), 'Scale': 16.}).outputs[0]; return g.bsdf(g.ramp(g.m('ADD', g.m('MULTIPLY', n, .5), g.m('MULTIPLY', w, .7)), [(.25, (.24, .125, .050, 1)), (.45, (.43, .255, .115, 1)), (.75, (.55, .36, .185, 1))]), .75, .25, g.bump(w, .9, .02))

# ------------------------------------------------------------------ Christmas lights
def bulbs(P, D, name='bulbs', m='bulb', s=1.):
    """One mesh of teardrop bulbs with green sockets. P: points on the wire, D: the way each bulb points."""
    k = 10; z = np.array([0, .10, .22, .23, .30, .42, .55, .66, .72, .74]); r = np.array([.075, .085, .085, .070, .125, .150, .125, .070, .025, .001]); a = np.linspace(0, 6.2832, k, endpoint=False); V = []; Fb, Fs = [], []; off = 0; g0 = grid_faces(len(z), k, True); hi = g0[:, 0] // k >= 3
    for p, d in zip(P, D): R = basis(norm(np.asarray(d, float))); q = np.stack([(r[:, None] * np.cos(a)).ravel(), (r[:, None] * np.sin(a)).ravel(), np.repeat(z, k)], -1) * s; V.append(np.asarray(p) + q @ (R @ TOZ).T); Fb.append(g0[hi] + off); Fs.append(g0[~hi] + off); off += len(z) * k
    V = np.concatenate(V); return [put(mesh(name, V, np.concatenate(Fb), m)), put(mesh(name + 's', V, np.concatenate(Fs), 'cord'))]
TOZ = np.array([[1., 0, 0], [0, 0, 1], [0, -1, 0]])                                      # basis() points its second axis along d; the bulb is modelled along z
def along(P, step, off=0.):
    """Points every step along a line."""
    P = np.asarray(P, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; q = np.arange(off, d[-1], step); return np.stack([np.interp(q, d, P[:, i]) for i in range(3)], 1)
def wire(P, r=.045, m='cord'): v, f, uv = tube(np.asarray(P, float), r, 6); return put(mesh('wire', v, f, m, uv))
CX, EXR, EZ, TOPZ = -11., 45.9, 49.8 + .9, 96.64 + .8
def roof_line(): y = FRONT - 5.0; return np.array([(CX - EXR, y, EZ), (CX, y, TOPZ), (CX + EXR, y, EZ)])
def porch_line(): y = FRONT - 25.3; return np.array([(-54.5, y, 32.2), (32.5, y, 32.2)])
def house_lights(m='bulb', part=(0, 1), porch=(0, 1), step=3.1):
    """part and porch: which share of each line still hangs."""
    out = []
    for L, (a, b), k in ((roof_line(), part, 1), (porch_line(), porch, 2)):
        P = along(L, step); n = len(P); P = P[int(a * n):int(b * n)]
        if len(P) < 2: continue
        P = P + np.c_[0 * P[:, 0], 0 * P[:, 0], .10 * noise(P[:, 0] * .7, k)]; Q = np.repeat(P, 2, 0)[:-1].copy(); Q[1::2] = (P[:-1] + P[1:]) / 2 - UP * .22; out += [wire(Q)] + bulbs(P, np.tile([0, -.55, .85], (len(P), 1)) + .18 * noise(P[:, 0] * 3, np.arange(len(P)) * .7)[:, None], 'hb', m, 1.25)
    return out
def spiral(z0, z1, pitch=3.3, extra=.42):
    z = np.arange(z0, z1, .06); th = z / pitch * 2 * math.pi + .8; R = RT * (1 - .0035 * z) + extra + .12 * np.sin(z * 1.7); gz = float(Y.ground(TREE[0] + RT + 4, TREE[1])) - .3; return np.c_[TREE[0] + .5 * np.sin(z / 19) + R * np.cos(th), TREE[1] + .4 * np.sin(z / 14 + 1) + R * np.sin(th), z + gz]
def tree_lights(z0=3., z1=46., m='bulb', step=2.2):
    P = spiral(z0, z1); h = F.C(RT * (1 - .0035 * F.HZ)); far = np.linalg.norm(P - h, axis=1) > 2.35; c = np.array([*TREE, 0]); cut = np.r_[0, np.nonzero(np.diff(far.astype(int)))[0] + 1, len(P)]; out = []
    for a, b in zip(cut[:-1], cut[1:]):
        if not far[a] or b - a < 20: continue
        Q = along(P[a:b], step); out += [wire(P[a:b:3])] + bulbs(Q, norm((Q - c) * [1, 1, 0]) + UP * .25, 'tb_', m, 1.05)
    return out
def limb_axis(y): X = np.array([F.L10[1], -F.L10[0], 0.]); y = np.asarray(y, float); return F.E10 - UP * 1.80 + F.L10 * y[..., None] - X * (.05 * np.clip(y, 0, 99) ** 2)[..., None] - UP * (.95 * np.log1p(np.exp((y - 1.7) * 2.2)) / 2.2)[..., None]
def limb_lights(y0=-8., y1=19., m='bulb', pitch=2.7, step=1.75):
    y = np.arange(y0, y1, .05); c = limb_axis(y); R = np.interp(y, [-12.6, 0, 20], [1.9, .80, .2]) + .16; X = np.array([F.L10[1], -F.L10[0], 0.]); th = y / pitch * 2 * math.pi; n = X * np.cos(th)[:, None] + UP * np.sin(th)[:, None]; P = c + n * R[:, None]; Q = along(P, step); k = np.array([np.argmin(((P - q) ** 2).sum(1)) for q in Q]); return [wire(P[::4])] + bulbs(Q, n[k] + F.L10 * .3, 'lb_', m, .95)
def hanging(L, m='bulboff', sway=.5, n=60, step=1.7, curl=0.):
    """A string hanging from a hand at the origin, L long."""
    s = np.linspace(0, 1, n); P = np.c_[sway * np.sin(s * 2.6) * s, .4 * sway * np.sin(s * 4.1 + 1) * s, -L * s + curl * s ** 3]; Q = along(P, step, .6); g = np.random.default_rng(5); O = [wire(P)] + bulbs(Q, np.c_[g.normal(0, 1, (len(Q), 2)), np.full(len(Q), -.6)], 'hang', m, 1.05); return W7.group('hang', O)
def coil(c, r=1.7, turns=7, m='bulboff', seed=1):
    """A loose coil of lights."""
    g = np.random.default_rng(seed); a = np.linspace(0, turns * 2 * math.pi, turns * 46); k = np.arange(len(a)) / 46; w = r * (1 + .12 * np.sin(k * 2.4)); P = np.c_[w * np.cos(a) + .10 * np.sin(k * 5), w * np.sin(a) * .8 + .12 * np.cos(k * 3), .18 + .11 * k + .12 * np.sin(a * 1.3)] + c; Q = along(P, 1.7); return [wire(P)] + bulbs(Q, g.normal(0, 1, (len(Q), 3)) + UP * .5, 'co', m, 1.)
def one_bulb(m='bulboff', s=1.): return W7.group('onebulb', bulbs([(0, 0, 0)], [(0, 0, 1)], 'one', m, s) + [wire([(-.16, 0, -.02), (0, .0, .03), (.15, .02, -.04), (.24, .03, -.13)], .030)])

# ------------------------------------------------------------------ back yard, fence, feeder
FX = -61.
def fence(x, y0, y1, h=17.5, alongx=False):
    """Cedar board fence with a flat cap rail that is wide enough to run on."""
    g = np.random.default_rng(9); V, Fc = [], []; u = y0
    while u < y1: w = 1.34; dz = g.normal(0, .06); b = [(x + d, a, z) for d in (-.12, .12) for a in (u, u + w) for z in (.3, h + dz)]; Fc += [tuple(i + len(V) for i in q) for q in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))]; V += b; u += w + g.uniform(.05, .11)
    V = np.array(V, float); V = V if not alongx else V[:, [1, 0, 2]]; put(mesh('boards', V, np.array(Fc), 'cedar', smooth=False)); B = lambda a, b, z, bev=.05: box(a, b, z, 'cedar', bev) if not alongx else box(b, a, z, 'cedar', bev)
    B((x - .62, x + .62), (y0, y1), (h + .1, h + .55)); [B((x + .12, x + .55), (y0, y1), (z, z + .9)) for z in (4., 13.5)]; [B((x + .1, x + 1.05), (p, p + .95), (0, h)) for p in np.arange(y0, y1, 24.)]
    n = int((y1 - y0) / .25); u, v = np.meshgrid(np.linspace(y0, y1, n), np.linspace(-1, 1, 9), indexing='ij'); t = np.maximum(0, .16 + .16 * noise(u / 5, v * .6, 2.) + .07 * noise(u, v * 2, 5.)); Z = h + .53 + t * (1 - np.abs(v) ** 4); Q = np.stack([x + v * .60, u, Z], -1).reshape(-1, 3); put(mesh('fsnow', Q if not alongx else Q[:, [1, 0, 2]], grid_faces(n, 9), 'snow'))
def chair(p, yaw):
    """An Adirondack chair, cedar, a little snow on the seat."""
    A = [box((-2.6 + i * .95, -1.75 + i * .95), (2.0, 2.3), (3., 11. - .35 * (i - 2.6) ** 2), 'cedar', .05) for i in range(6)]
    for o in A: o.rotation_euler = (-.38, 0, 0); o.location = (0, .8, .2)
    A += [box((-2.6, 2.9), (-2.8 + i * .95, -2.0 + i * .95), (3.55 - .16 * i, 3.85 - .16 * i), 'cedar', .04) for i in range(6)] + [box((s * 3.1 - .8, s * 3.1 + .8), (-3.2, 3.), (5.6, 5.9), 'cedar', .05) for s in (-1, 1)] + [box((s * 2.9 - .2, s * 2.9 + .2), (y, y + .9), (0, 5.6), 'cedar', .04) for s in (-1, 1) for y in (-2.8, 2.)]; cap((-2.4, 2.7), (-2.6, 2.4), 3.5, 1.6, 16, 16, yaw); [cap((s * 3.1 - .7, s * 3.1 + .7), (-3.1, 2.9), 5.9, .8, 8, 20, s + 2.) for s in (-1, 1)]; return p, yaw, A
def placed(fn, p, yaw, *a):
    old = set(bpy.data.objects); fn(*a); M = Matrix(M4(np.asarray(p, float), rot(UP, yaw)).tolist())
    for o in set(bpy.data.objects) - old:
        if o.parent is None: bpy.context.view_layer.update(); o.matrix_world = M @ o.matrix_world
def blocks(P, z0, rows, bh=1.5, bl=3.2, seed=1, th=2.2, closed=False):
    """Stacked wall stones along a line of points."""
    import bmesh; g = np.random.default_rng(seed); P = np.asarray(P, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[:, :2], axis=0), axis=1))]
    for r in range(rows):
        q = -(r % 2) * bl / 2
        while q < d[-1] - .3:
            l = bl * g.uniform(.85, 1.15); a, b = max(q, 0), min(q + l, d[-1]); q += l
            if b - a < .4: continue
            c = [np.interp((a + b) / 2, d, P[:, i]) for i in (0, 1)]; e = [np.interp(b, d, P[:, i]) - np.interp(a, d, P[:, i]) for i in (0, 1)]; o = box((-(b - a) / 2 + .05, (b - a) / 2 - .05), (-th / 2, th / 2), (0, bh - .06), 'stone', .16); o.location = (c[0] + g.normal(0, .05), c[1] + g.normal(0, .05), z0 + r * bh); o.rotation_euler = (0, 0, math.atan2(e[1], e[0]) + g.normal(0, .012))
def backyard():
    """What 716 builds in summer, resting under a little snow: patio, fire pit, retaining wall, pergola, fence."""
    y0 = FRONT + 111; box((-46, 26), (y0, y0 + 62), (-1, .35), 'paver'); c = np.array([-24., y0 + 38.]); a = np.linspace(0, 2 * math.pi, 50); blocks(np.c_[c[0] + 6.2 * np.cos(a), c[1] + 6.2 * np.sin(a)], .35, 3, 1.35, 3., 3, 2.0); v, f, uv = tube([(c[0], c[1], .4), (c[0], c[1], 1.6)], [5.2, 5.2], 30); put(mesh('ash', v, f, 'black', uv)); v, f, uv = tube([(c[0], c[1], 1.55), (c[0], c[1], 1.8), (c[0], c[1], 1.95)], [5.2, 4.2, .01], 30); put(mesh('ashs', v, f, 'snow', uv)); t = np.linspace(0, 2 * math.pi, 80); r = np.linspace(-1, 1, 7); T, R = np.meshgrid(t, r, indexing='ij'); q = np.stack([c[0] + (6.2 + R * 1.0) * np.cos(T), c[1] + (6.2 + R * 1.0) * np.sin(T), 4.35 + .45 * (1 - np.abs(R) ** 3) * (1 + .3 * noise(T * 3, R, 1.))], -1); put(mesh('rims', q.reshape(-1, 3), grid_faces(80, 7), 'snow'))
    for k in (.35, 1.5, 2.6, 5.4): d = np.array([math.cos(k), math.sin(k)]); placed(chair, (*(c + d * 15), .35), math.atan2(d[1], d[0]) - math.pi / 2, None, k)
    blocks(np.array([(-58, y0 + 92), (-30, y0 + 96), (0, y0 + 90), (30, y0 + 93)]), -.5, 4, 1.5, 3.4, 5, 2.4); u, v = np.meshgrid(np.linspace(-58, 30, 120), np.linspace(0, 1, 30), indexing='ij'); yy = np.interp(u, [-58, -30, 0, 30], [y0 + 92, y0 + 96, y0 + 90, y0 + 93]) - 1.3 + v * 34; put(mesh('bed', np.stack([u, yy, 5.7 + .5 * noise(u / 3, yy / 3, 2.) + 1.6 * v], -1).reshape(-1, 3), grid_faces(120, 30), 'snow')); g = np.random.default_rng(3)
    for x in np.arange(-52, 28, 11.): shrub((x + g.normal(0, 1.5), y0 + 104 + g.normal(0, 2), 6.), g.uniform(3.2, 4.8), int(g.integers(99)))
    for x in (4, 24):
        for y in (y0 + 6, y0 + 34): box((x, x + 1.5), (y, y + 1.5), (0, 25), 'cedar', .08)
    [box((1, 28.5), (y + .2, y + 1.3), (25, 27), 'cedar', .06) for y in (y0 + 6, y0 + 34)]; [box((x, x + .5), (y0 + 1, y0 + 41), (27, 28.6), 'cedar', .05) for x in np.arange(2, 28, 3.1)]; [cap((x - .05, x + .55), (y0 + 1, y0 + 41), 28.5, .9, 6, 30, x) for x in np.arange(2, 28, 3.1)]
    fence(FX, FRONT - 6, FRONT + 236); fence(FRONT + 236, FX, 260., alongx=True)
def shrub(p, r, seed):
    g = np.random.default_rng(seed); n = 900; S = Soup(); vs = [geo.small_leaf(.95, .30, i, 4) for i in range(4)]; d = norm(g.normal(size=(n, 3))); d[:, 2] = np.abs(d[:, 2])
    for q in d: v, f, uv = vs[g.integers(4)]; k = r * g.uniform(.72, 1.05) * (1 + .15 * noise(q[0] * 3, q[1] * 3, seed)); S.add(v @ basis(norm(q + g.normal(0, .5, 3)), g.uniform(0, 6)).T * g.uniform(.9, 1.5) + q * k * [1, 1, .85], f, uv, g.random())
    a, b, c, h = S.get(); put(mesh('shrub', a, b, 'hedge', c, h), p); u, v = np.meshgrid(np.linspace(0, 2 * math.pi, 30, endpoint=False), np.linspace(.05, 1.05, 10), indexing='ij'); k = r * (1.0 + .10 * noise(np.cos(u) * 2, np.sin(u) * 2, v * 2 + seed)); put(mesh('shsnow', np.stack([k * np.sin(v) * np.cos(u), k * np.sin(v) * np.sin(u), k * .88 * np.cos(v) + .1], -1).transpose(1, 0, 2).reshape(-1, 3), grid_faces(10, 30, True), 'snow'), p)
def feeder():
    """Hopper feeder: cedar tray and roof, clear sides, seed inside. Origin at the hook. Gary sits in it (added by the shot)."""
    A = [box((-1.35, 1.35), (-1.05, 1.05), (-3.95, -3.78), 'cedar', .03), box((-1.35, 1.35), (-1.05, -.95), (-3.78, -3.5), 'cedar', .03), box((-1.35, 1.35), (.95, 1.05), (-3.78, -3.5), 'cedar', .03)] + [box((s * .92 - .05, s * .92 + .05), (-.72, .72), (-3.8, -1.75), 'cedar', .02) for s in (-1, 1)] + [box((-.88, .88), (s * .70 - .015, s * .70 + .015), (-3.55, -1.80), 'clear') for s in (-1, 1)]
    for s in (-1, 1): o = box((-1.45, 1.45), (0, 1.32), (-.06, .06), 'cedar', .02); o.scale = (1, s, 1); o.location = (0, 0, -1.02); o.rotation_euler = (-s * .66, 0, 0); A.append(o); u, v = np.meshgrid(np.linspace(-1, 1, 30), np.linspace(0, 1, 14), indexing='ij'); q = np.stack([u * 1.42, s * v * 1.02, -.94 - v * .80 + .13 * (1 - np.abs(u) ** 6) * (1 - v ** 6) * (1 + .3 * noise(u * 3, v * 3, s))], -1); A.append(put(mesh('fs', q.reshape(-1, 3), grid_faces(30, 14), 'snow')))
    A.append(wire([(0, 0, 0), (0, 0, -.9)], .02, 'black')); g = np.random.default_rng(1); u, v = np.meshgrid(np.linspace(-.86, .86, 30), np.linspace(-.68, .68, 24), indexing='ij'); z = -3.05 + .10 * noise(u * 3, v * 3, 2.) - .45 * np.exp(-(u ** 2 + v ** 2) / .16); A.append(put(mesh('seedh', np.stack([u, v, z], -1).reshape(-1, 3), grid_faces(30, 24), 'seed'))); a = np.linspace(0, 1, 7); v0, f0, uv0 = tube(np.c_[0 * a, 0 * a, a * .13], .036 * np.sin(np.pi * np.clip(a, .02, .98)) ** .7, 7); P = []; [A.append(box((-.84, .84), (s * .60 - .02, s * .60 + .02), (-3.77, -3.08), 'seed')) for s in (-1, 1)]
    for i in range(6500):
        if i < 1150: x, y = g.uniform(-.86, .86), g.uniform(-.68, .68); q = (x, y, -3.05 + .10 * noise(x * 3, y * 3, 2.) - .45 * math.exp(-(x * x + y * y) / .16) + g.uniform(-.02, .05))
        elif i >= 1700: sd = g.choice([-1, 1]); q = (g.uniform(-.86, .86), sd * g.uniform(.60, .67), g.uniform(-3.76, -3.02)) if g.random() < .6 else (sd * g.uniform(.78, .86), g.uniform(-.66, .66), g.uniform(-3.76, -3.02))
        else: x, y = g.uniform(-1.25, 1.25), g.choice([-1, 1]) * g.uniform(.74, .93); q = (x, y, -3.75 + g.uniform(0, .10))
        P.append(v0 @ basis(norm(g.normal(size=3) * [1, 1, .4])).T + q)
    for m, k in (('seed', 0), ('black', 1)): sel = P[k::2]; A.append(put(mesh('seeds' + m, np.concatenate(sel), (np.arange(len(sel))[:, None, None] * len(v0) + f0[None]).reshape(-1, f0.shape[1]), m)))
    return W7.group('feeder', A)
def peanut():
    z = np.linspace(-1, 1, 60); th = np.linspace(0, 6.2832, 60, endpoint=False); Z, Tt = np.meshgrid(z, th, indexing='ij'); r = np.sqrt(np.clip(1 - np.abs(Z) ** 2.6, 0, 1)) * (.155 - .045 * np.exp(-((Z - .05) / .28) ** 2) + .012 * Z); r = r * (1 + .022 * np.cos(Tt * 10 + .8 * np.sin(Z * 5)) + .020 * np.cos(Z * 26 + 1.4 * np.cos(Tt * 5)) + .05 * noise(np.cos(Tt) * 1.5, np.sin(Tt) * 1.5, Z * 2)); return W7.group('peanut', [put(mesh('pn', np.stack([r * np.cos(Tt) + .03 * Z ** 2, r * np.sin(Tt), Z * .36], -1).reshape(-1, 3), grid_faces(60, 60, True), 'peanut'))])

# ------------------------------------------------------------------ the blow-up snowman
def snowman():
    """2.7 m of lit nylon. Shape keys: lean (bows over towards +x), sag (the air is going), flat (a heap of cloth)."""
    A = []
    def ball(c, r, m, sq=1., n=64, gore=8, ax=(1, 1)): u, v = np.meshgrid(np.linspace(0, 2 * math.pi, n, endpoint=False), np.linspace(.02, math.pi - .02, 40), indexing='ij'); k = r * (1 - .045 * np.abs(np.cos(u * gore / 2)) ** 8); A.append(mesh('sm', (np.stack([k * ax[0] * np.sin(v) * np.cos(u), k * ax[1] * np.sin(v) * np.sin(u), r * sq * np.cos(v)], -1) + c).transpose(1, 0, 2).reshape(-1, 3), grid_faces(40, n, True), m))
    ball((0, 0, 6.0), 7.0, 'nywhite', .88); ball((0, 0, 14.2), 5.3, 'nywhite', .9); ball((0, 0, 20.6), 3.9, 'nywhite', .95); v, f, uv = tube([(0, 0, 23.2), (0, 0, 23.3), (0, 0, 24.), (0, 0, 24.1), (0, 0, 27.2), (0, 0, 28.), (0, 0, 28.2)], [.5, 4.4, 4.4, 3.1, 3.0, 2.6, .1], 40); A.append(mesh('sm', v, f, 'nyblack', uv)); v, f, uv = tube([(0, 0, 24.2), (0, 0, 25.2)], [3.2, 3.18], 40); A.append(mesh('sm', v, f, 'nyred', uv)); a = np.linspace(0, 2 * math.pi, 50); v, f, uv = tube(np.c_[3.6 * np.cos(a), 3.6 * np.sin(a), 17.6 + .3 * np.sin(a * 3)], 1.0, 16); A.append(mesh('sm', v, f, 'nyred', uv)); v, f, uv = tube([(2., -3.4, 17.4), (2.6, -4.9, 15.4), (2.9, -5.3, 12.4)], [1., 1.1, 1.2], 16); A.append(mesh('sm', v, f, 'nyred', uv)); v, f, uv = tube([(0, -3.4, 20.6), (0, -4.6, 20.5), (0, -6.6, 20.1)], [.8, .55, .05], 14); A.append(mesh('sm', v, f, 'nyor', uv))
    for p, r in [((s * 1.35, -3.45, 21.9), .52) for s in (-1, 1)] + [((q * .62, -3.62 + .10 * abs(q), 18.95 + .16 * q * q), .30) for q in (-2, -1, 0, 1, 2)] + [((0, -5.15, z), .60) for z in (12., 14.4, 16.2)]: ball(p, r, 'nyblack', 1., 16, 0)
    for s in (-1, 1): v, f, uv = tube([(s * 4.6, 0, 15.4), (s * 7.4, -.6, 16.6), (s * 9.6, -1.0, 19.2)], [1.5, 1.25, 1.0], 18); A.append(mesh('sm', v, f, 'nywhite', uv)); ball((s * 10.1, -1.1, 20.2), 1.5, 'nyred', 1., 24, 0)
    import bmesh; ms = []; b = bmesh.new(); off = []
    V, Fc, MI = [], [], []; n = 0
    for me in A:
        k = len(me.vertices); q = np.empty(k * 3); me.vertices.foreach_get('co', q); V.append(q.reshape(-1, 3)); m = me.materials[0]; m not in ms and ms.append(m); i = ms.index(m)
        for p in me.polygons: Fc.append(tuple(v + n for v in p.vertices)); MI.append(i)
        n += k
    b.free(); V = np.concatenate(V); me = bpy.data.meshes.new('snowman'); me.from_pydata(V.tolist(), [], Fc); [me.materials.append(m) for m in ms]; me.polygons.foreach_set('material_index', MI); me.shade_smooth(); o = bpy.data.objects.new('snowman', me); bpy.context.scene.collection.objects.link(o); o.shape_key_add(name='Basis')
    def key(name, W): k = o.shape_key_add(name=name, from_mix=False); k.data.foreach_set('co', W.astype('f').ravel()); k.slider_max = 1.5; k.value = 0.; return k
    z = V[:, 2]; W = bend(V, 1.25); key('lean', W); q = V * [1.12, 1.12, .60]; q = bend(q, 1.5, 17.); w = np.clip(z / 12, 0, 1)[:, None]; q = q + w * np.c_[.8 * noise(V[:, 0] / 2.2, z / 2.4, 1.), .8 * noise(V[:, 1] / 2.2, z / 2.4, 5.), .7 * noise(V[:, 0] / 2., V[:, 1] / 2., 9.)]; q[:, 2] = np.maximum(q[:, 2], .3); key('sag', q)
    r = V * [1.15, 1.15, 1.]; x = r[:, 0] * .95 + np.clip(z - 6, 0, 30) * .62; y = r[:, 1] * 1.05 + 1.6 * noise(z / 4, 3.); fz = .55 + 1.25 * np.abs(noise(x / 2.3, y / 2.3, 2.)) + .75 * np.abs(noise(x / 1.0, y / 1.0, 7.)) + .055 * np.clip(z, 0, 28) * (V[:, 1] < 0) + .5 * (V[:, 1] < 0); key('flat', np.c_[x, y, fz * np.clip(1.25 - np.hypot(x - 5, y) / 16, .25, 1)]); return o
def bend(V, a, H=24.):
    """Bow over towards +x, more the higher up."""
    z = np.clip(V[:, 2], 0, None); k = a / H; t = k * z; R = 1 / k; return np.c_[R * (1 - np.cos(t)) + V[:, 0] * np.cos(t), V[:, 1], np.where(V[:, 2] < 0, V[:, 2], R * np.sin(t) - V[:, 0] * np.sin(t))]

# ------------------------------------------------------------------ ladder, bins, truck
def ladder(L=46., w=2.1):
    """Leans along +z from the origin, rungs along x, climbed from the -y side."""
    A = [box((s * w - .16, s * w + .16), (-.38, .38), (0, L), 'rail7', .05) for s in (-1, 1)] + [W7.tb([(-w, 0, z), (w, 0, z)], .17, 'alu', 10) for z in np.arange(3., L - .5, 3.)] + [box((s * w - .30, s * w + .30), (-.55, .55), (-.05, .55), 'black', .05) for s in (-1, 1)] + [box((s * (w - .1) - .2, s * (w - .1) + .2), (-.45, .45), (z, z + .5), 'alu', .03) for s in (-1, 1) for z in (L * .5, L * .97)]; return W7.group('ladder', A)
def lean(o, base, d, tilt=.26): d = norm(np.array([d[0], d[1], 0.])); u = norm(d * math.sin(tilt) + UP * math.cos(tilt)); x = np.cross(d, UP); o.matrix_world = Matrix(M4(base, np.stack([x, np.cross(u, x), u], 1)).tolist()); return u
def tote(p, yaw=0., lid=True, lights=False, seed=1):
    A = [box((-3., 3.), (-2., 2.), (0, 3.4), 'bin7', .25), box((-3.2, 3.2), (-2.2, 2.2), (3.1, 3.6), 'bin7', .12)] + ([box((-3.25, 3.25), (-2.25, 2.25), (3.6, 4.05), 'binlid', .14)] if lid else [box((-2.8, 2.8), (-1.8, 1.8), (3.61, 3.63), 'black')]); lights and A.extend(coil(np.array([0, 0, 3.0]), 1.4, 6, seed=seed)); g = W7.group('tote', A); g.matrix_world = Matrix(M4(np.asarray(p, float), rot(UP, yaw)).tolist()); return g
def truck(g=None):
    """The 716 truck in its real colours: green hood, fenders and roof, white doors with a big logo, work lamps on the rack."""
    root, W = Y.truck(g); pal = next((m for m in bpy.data.materials if m.name.startswith('paint716')), None); t = pal.node_tree; G = mats.G.__new__(mats.G); G.t = t; G.n = t.nodes; b = t.nodes['Principled BSDF'].inputs['Base Color']; src = b.links[0].from_socket if b.links else None; co = t.nodes.new('ShaderNodeTexCoord').outputs['Object']; q = t.nodes.new('ShaderNodeSeparateXYZ'); t.links.new(co, q.inputs[0]); x, z = q.outputs[0], q.outputs[2]
    k = G.m('MULTIPLY', G.m('MULTIPLY', G.m('GREATER_THAN', x, G.m('MULTIPLY_ADD', G.m('POWER', G.m('MAXIMUM', G.m('SUBTRACT', z, .5), 0.), 2.), .22, -1.03)), G.m('LESS_THAN', x, .79)), G.m('LESS_THAN', z, 1.262)); m = t.nodes.new('ShaderNodeMix'); m.data_type = 'RGBA'; t.links.new(k, m.inputs[0])
    if src: h = t.nodes.new('ShaderNodeHueSaturation'); h.inputs['Value'].default_value = 1.9; h.inputs['Saturation'].default_value = .95; t.links.new(src, h.inputs['Color']); t.links.new(h.outputs[0], m.inputs[6])
    else: m.inputs[6].default_value = (.02, .24, .05, 1)
    m.inputs[7].default_value = (.80, .81, .79, 1); t.links.new(m.outputs[2], b)
    for o in list(bpy.data.objects):
        if o.name.startswith('doorsign'):
            for v in o.data.vertices: v.co.x = -.29 + (v.co.x + .30) * 1.72; v.co.z = .915 + (v.co.z - .985) * 1.34
        if o.name.split('.')[0] in ('lbl', 'lbm', 'lbb'): o.hide_render = True
    A = []
    for i, (px, py) in enumerate(((1.25, -.42), (1.25, .40), (1.95, -.42), (1.95, .40))): q = tote((0, 0, 0), .06 * i); q.matrix_world = Matrix.Translation((px, py, .82)) @ Matrix.Scale(.1, 4) @ Matrix.Rotation(.06 * i + math.pi / 2, 4, 'Z'); q.parent = root; A.append(q)
    return root, W
def drive(T, fr, at, g):
    root, W = truck(g); m = []; d = 0.; P = None
    for i, t in enumerate(T):
        p, h = at(max(0., t)); m.append(M4(p + UP * .1, rot(UP, h - math.pi)) @ np.diag([10., 10., 10., 1])); d += 0 if P is None else np.linalg.norm(p - P); P = p
        for w in W: w.rotation_mode = 'XYZ'; w.rotation_euler = (0, -d / 4.1, 0); w.keyframe_insert('rotation_euler', frame=fr[i])
    keyed(root, fr, m); return root, m
PARK = np.array([6., -143., -.55])
def parked(p=PARK, h=math.pi, g=None): root, W = truck(g); root.matrix_world = Matrix((M4(np.asarray(p, float) + UP * .1, rot(UP, h - math.pi)) @ np.diag([10., 10., 10., 1])).tolist()); return root

# ------------------------------------------------------------------ the whole street
def wreath(p, r=2.4):
    g = np.random.default_rng(8); S = Soup(); vs = [geo.small_leaf(.8, .12, i, 4) for i in range(4)]
    for i in range(6500): a, b = g.uniform(0, 6.28), g.uniform(0, 6.28); e = np.array([math.cos(a), 0, math.sin(a)]); n = e * math.cos(b) + np.array([0, -1, 0]) * math.sin(b); v, f, uv = vs[g.integers(4)]; S.add(v @ basis(norm(n + g.normal(0, .5, 3)), g.uniform(0, 6)).T + e * r + n * .45, f, uv, g.random())
    a, b, c, q = S.get(); put(mesh('wreath', a, b, 'needle', c, q), p); [put(mesh('bow', *W_(s)), np.asarray(p) + [0, -1.0, -r]) for s in (-1, 1)]
def W_(s): v, f, uv = tube([(0, 0, 0), (s * .7, -.2, .35), (s * 1.2, -.1, .0), (s * .7, 0, -.35), (0, 0, 0)], [.15, .30, .32, .30, .15], 10); return v, f, 'nyred', uv
def rose_house(open_=0., on=0.):
    """Rose's house: small, cream, one porch light by the door. Built facing -y at the origin, then turned to face us."""
    old = set(bpy.data.objects); N.house(-40, 80, 90, 'rose', 0.); dx = -40 + 80 * .64; box((-60, 60), (-22 - 9.2, 0), (-1.4, .0), 'concrete'); wreath((dx + 5, -1.7, 21.), 2.1); box((-39.5, 39.5), (-2.2, 0), (28.6, 35.6), 'trim', .05); box((dx - 3.4, dx - 2.0), (-1.6, -.6), (21.4, 22.), 'black', .05); box((dx - 3.3, dx - 2.1), (-2.2, -.9), (18.6, 21.4), 'porch' if on else 'clear', .15); box((dx - 3.5, dx - 1.9), (-2.4, -.7), (21.3, 21.7), 'black', .05); box((dx - .5, dx + 10.5), (-6.2, -1.4), (6., 6.18), 'nyred', .05)
    M = Matrix.Translation((-20., FAR, 0)) @ Matrix.Rotation(math.pi, 4, 'Z')
    for o in set(bpy.data.objects) - old:
        if o.parent is None: o.matrix_world = M @ o.matrix_world
    p = M @ __import__('mathutils').Vector((dx - 2.7, -3.4, 20.)); return np.array(p)
def tufts(c, r, g, n=60, h=1.25):
    """Grass that sticks out of the snow."""
    L = [Y.tuft(2.5, 150, h, .028, 300 + i) for i in range(4)]
    for _ in range(n):
        a, q = g.uniform(0, 6.283), r * math.sqrt(g.random()); x, y = c[0] + q * math.cos(a), c[1] + q * math.sin(a)
        if DRIVE[0] - 2 < x < DRIVE[1] + 2 or -262 < y < -101 or -288 < y < -262 or np.hypot(x - TREE[0], y - TREE[1]) < RT + 1 or any(p0 - 2 < x < p1 + 2 and q0 - 2 < y < q1 + 2 for (p0, p1), (q0, q1) in N.WALK) or (PATHR[0] - 2 < x < PATHR[1] + 2 and y < -259) or (y > FRONT - 30 and -56 < x < 34 and y < FRONT + 175): continue
        put(L[g.integers(4)], (x, y, float(Y.ground(x, y))), rot(UP, g.uniform(0, 6.28)), (1, 1, g.uniform(.8, 1.3)))
def street(cx, cy, half=9., fine=.16, trunk=True, on=0., hy=None, stepsn=.35, extra_x=(), back=False, far=True, rose=0., lights='bulb', hl=dict(), tl=(3., 46.), ll=(-8., 19.), limb=True, porch=0.):
    """Everything: Dave's house and oak on this side, Rose and her neighbors on the other."""
    setup(); N.materials(); materials(); N.flats(); box((-700, 700), (-118, -103), (-3, .22), 'concrete'); box((-700, 700), (-286, -271), (-3, .22), 'concrete'); box(PATHR, (FAR + 30.8, -262), (-3, .22), 'concrete'); N.ground(cx, cy, half, fine, extra_x, hy); N.oak(trunk); N.house(-52, 82, 110, 'siding'); N.garage(); N.house(-160, 78, 100, 'brick', FRONT + 4, 50.); N.lamp(on); N.step_snow(stepsn); N.house(118, 78, 100, 'siding2', FRONT + 2, 52.); M_ = N.maples(); box((-51.5, 29.5), (FRONT - 2.2, FRONT), (28.6, 35.6), 'trim', .05)
    for i, (x, y, s) in enumerate([(128, 60, .8), (104, -92, .8), (-78, -88, .9), (150, -330, 1.2), (110, -330, 1.0), (52, -345, .9), (-104, -350, 1.0), (-160, -310, 1.), (210, -310, 1.1), (-120, 330, 1.2), (-20, 470, 1.3), (60, 450, 1.2), (130, 330, 1.2), (210, 330, 1.2), (-190, 260, 1.1), (-150, 40, 1.), (-190, -80, 1.), (230, 60, 1.)]):
        for me in M_[(i * 5 + 2) % 3]: put(me, (x, y, -1), rot(UP, i * 2.1), s)
    p = None
    if far:
        for x, sd in ((92, 'siding'), (-130, 'brick'), (190, 'siding2')):
            old = set(bpy.data.objects); N.house(-40, 80, 90, sd, 0.); M = Matrix.Translation((x, FAR, 0)) @ Matrix.Rotation(math.pi, 4, 'Z')
            for o in set(bpy.data.objects) - old: o.matrix_world = M @ o.matrix_world
        p = rose_house(on=rose)
        if rose: light('POINT', p, (1., .60, .28), rose, 1.2).name = 'roselamp'
    if porch: light('POINT', (-52 + 82 * .64 + 5, FRONT - 8, 27), (1., .66, .36), 2600 * porch, 1.5)
    if lights: house_lights(lights, **hl); tl and tree_lights(*tl, lights); limb and ll and limb_lights(*ll, lights)
    back and backyard(); g = np.random.default_rng(12); [shrub((x, FRONT - 27.5, .6), r, 40 + i) for i, (x, r) in enumerate(((-47, 4.2), (-37, 3.4), (-27, 4.4), (-17, 3.5)))]; blocks([(-54, FRONT - 33), (-9, FRONT - 33)], -.3, 2, 1.4, 3.2, 6, 2.0); cap((-54, -9), (FRONT - 34, FRONT - 32), 2.45, 1.6, 60, 8, 5.); return p
