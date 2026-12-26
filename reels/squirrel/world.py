"""The forest. Every object is made here once and shared by all six shots."""
import bpy, math, numpy as np
from mathutils import Matrix, Vector
import geo, mats
from geo import noise, fbm, norm, Soup, tube, basis, rot
from config import *
MAT = {}
OAK = np.array([0., 162.]); OAK_R = 7.2; HOLE_Z = 40.; HOLE_R = (2.0, 2.7)
ACORN = np.array([3.0, 25.0])

def ground(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    h = 2.0 * noise(x / 48, y / 48, 2.2) + .4 * noise(x / 10, y / 10, 5.1)
    root = 3.4 * np.exp(-np.maximum(np.hypot(x - OAK[0], y - OAK[1]) - OAK_R, 0) / 3.2)
    return h + root
def path_x(y): return 2.2 * np.sin(np.asarray(y) / 17.) * np.clip((150 - np.asarray(y)) / 40, 0, 1)
LOG_Y = (-84., 9.); LOG_R = 2.3
def log_x(y): return 1.5 * np.sin(np.asarray(y) / 24.) + 2.
def log_z(y): return 3.6 + .5 * np.sin(np.asarray(y) / 19. + 1)
def log_top(y): return log_z(y) + LOG_R * 1.04

def mesh(name, v, f, m, uv=None, r=None, smooth=True, mi=None):
    me = bpy.data.meshes.new(name); v = np.asarray(v, np.float32); f = np.asarray(f, np.int64)
    if f.shape[1] == 4 and (f[:, 2] == f[:, 3]).any():
        tri = f[:, 2] == f[:, 3]; cnt = np.where(tri, 3, 4); keep = np.ones(f.shape, bool); keep[tri, 3] = False; flat = f[keep]
    else: cnt = np.full(len(f), f.shape[1]); flat = f.ravel()
    me.vertices.add(len(v)); me.vertices.foreach_set('co', v.ravel()); me.loops.add(len(flat)); me.loops.foreach_set('vertex_index', flat.astype(np.int32))
    me.polygons.add(len(f)); me.polygons.foreach_set('loop_start', np.r_[0, np.cumsum(cnt)[:-1]].astype(np.int32))
    if uv is not None: a = me.attributes.new('uv', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', np.c_[uv, np.zeros(len(uv))].astype(np.float32).ravel())
    if r is not None: a = me.attributes.new('rnd', 'FLOAT', 'POINT'); a.data.foreach_set('value', np.asarray(r, np.float32))
    for q in (m if isinstance(m, list) else [m]): me.materials.append(MAT[q])
    if mi is not None: me.polygons.foreach_set('material_index', np.asarray(mi, np.int32))
    me.update(calc_edges=True); me.polygons.foreach_set('use_smooth', np.full(len(f), smooth)); return me

def put(me, loc=(0, 0, 0), R=None, s=1., name=None):
    o = bpy.data.objects.new(name or me.name, me)
    M = np.eye(4); M[:3, :3] = (np.eye(3) if R is None else R) * (s if np.isscalar(s) else np.asarray(s)); M[:3, 3] = loc
    o.matrix_world = Matrix(M.tolist()); bpy.context.scene.collection.objects.link(o); return o

LIB = {}
def library():
    L = LIB
    L['leaf'] = [mesh(f'leaf{i}', *(lambda q: (q[0], q[1], 'litter', q[2]))(geo.oak_leaf(1.25, .36 + .09 * (i % 3), 3 + .5 * (i % 3), seed=i, curl=.3 + .25 * (i % 5), bend=(-.1, .35, .7, .2)[i % 4], wrinkle=.03 + .02 * (i % 4)))) for i in range(14)]
    L['hero'] = [mesh(f'hero{i}', *(lambda q: (q[0], q[1], 'hero', q[2]))(geo.oak_leaf(1.4, .46, 3.4, seed=40 + i, curl=.25, bend=.15, wrinkle=.02))) for i in range(5)]
    L['fern'] = [mesh(f'fern{i}', *(lambda q: (q[0], q[1], 'fern', q[2], q[3]))(geo.fern(i).get())) for i in range(4)]
    L['moss'] = [mesh(f'moss{i}', *(lambda q: (q[0], q[1], 'moss', q[2], q[3]))(geo.moss(i).get())) for i in range(8)]
    L['tree'] = []
    for i, (H, r0, first, tw) in enumerate([(150, 3.0, .26, 260), (170, 3.6, .34, 260), (130, 2.2, .22, 230), (160, 2.7, .4, 240), (42, .5, .16, 75), (34, .38, .1, 60), (50, .6, .2, 85), (150, 3.0, .3, 60), (165, 2.6, .36, 60)]):
        wood, tips = geo.tree(20 + i, H, r0, first, tw); tws = [geo.twig(100 * i + k, 13 if i < 4 else 9 if i < 7 else 6, 5 if i < 4 else 3.2 if i < 7 else 7) for k in range(5)]
        lv = Soup(); g = np.random.default_rng(i)
        for p, d in tips:
            w, l = tws[g.integers(5)]; B = basis(d, g.uniform(0, 6.28)).T; k = g.uniform(.8, 1.3)
            a, b, c, r = w.get(); wood.add(a @ B * k + p, b, c, .5)
            a, b, c, r = l.get(); lv.add(a @ B * k + p, b, c, np.modf(r + g.random() * .25)[0])
        a, b, c, r = wood.get(); a2, b2, c2, r2 = lv.get()
        L['tree'].append(mesh(f'tree{i}', np.r_[a, a2], np.r_[b, b2 + len(a)], ['bark', 'canopy'], np.r_[c, c2], np.r_[r, r2], mi=np.r_[np.zeros(len(b)), np.ones(len(b2))]))
    # spray of leaves near the lens, clover, mushrooms, sticks
    L['spray'] = []
    for i in range(3):
        w, l = geo.twig(900 + i, 14, 6.5, 1.5); lv = Soup(); g = np.random.default_rng(i); a, b, c, r = w.get()
        for k in range(26):
            t = g.uniform(.25, 1); p = np.array([0, 6.5 * t, 0]) + g.normal(0, .9 * t, 3) * [1, .4, .6]; v, f, uv = geo.oak_leaf(1.5, .5, 3.4, 22, 7, seed=int(g.integers(500)), curl=.3, bend=.2)
            lv.add(v @ basis(norm(np.array([g.normal(0, .7), 1, g.normal(-.3, .5)])), g.normal(0, .7)).T + p, f, uv, g.random())
        a2, b2, c2, r2 = lv.get(); L['spray'].append(mesh(f'spray{i}', np.r_[a, a2], np.r_[b, b2 + len(a)], ['bark', 'hero'], np.r_[c, c2], np.r_[r, r2], mi=np.r_[np.zeros(len(b)), np.ones(len(b2))]))
    L['clover'] = []
    for i in range(4):
        S = Soup(); g = np.random.default_rng(60 + i)
        for k in range(16):
            b = np.r_[g.normal(0, .55, 2), 0]; h = g.uniform(.35, .8); top = b + np.r_[g.normal(0, .15, 2), h]; S.add(*tube([b, (b + top) / 2 + g.normal(0, .03, 3), top], .012, 4), .3); a0 = g.uniform(0, 6.28); rr = g.random()
            for j in range(3):
                a = a0 + j * 2.094; s = np.linspace(0, 1, 7); w = .17 * np.sin(np.pi * s ** .6 * .93 + .05) ** .7; d = np.array([np.cos(a), np.sin(a), 0]); n = np.array([-d[1], d[0], 0]); L_ = .3 * g.uniform(.8, 1.2)
                c = top + d * (s * L_)[:, None] - np.array([0, 0, 1]) * (.07 * s ** 2)[:, None]; V = np.r_[c - n * w[:, None] + [0, 0, -.03], c + [0, 0, .015], c + n * w[:, None] + [0, 0, -.03]]; q = np.arange(6)
                S.add(V, np.r_[np.c_[q, q + 7, q + 8, q + 1], np.c_[q + 7, q + 14, q + 15, q + 8]], np.c_[np.full(21, 1.), np.zeros(21)], rr)
        a, b, c, r = S.get(); L['clover'].append(mesh(f'clover{i}', a, b, 'clover', c, r))
    L['shroom'] = []
    for i in range(3):
        g = np.random.default_rng(80 + i); s = np.linspace(0, 1, 16); hh = .9 + .4 * i; R0 = .5 + .12 * i
        prof = [(.075 + .03 * (1 - t), t * hh) for t in np.linspace(0, 1, 6)] + [(R0 * .5, hh - .02), (R0 * .97, hh - .08)] + [(R0 * math.cos(a) , hh - .06 + R0 * .62 * math.sin(a)) for a in np.linspace(0, 1.55, 12)]
        P = np.array([[.05 * math.sin(z * 2), 0, z] for _, z in prof]); th = np.linspace(0, 6.283, 28, endpoint=False)
        V = np.array([[p[0] + r * np.cos(t) * (1 + .03 * np.sin(3 * t)), p[1] + r * np.sin(t), p[2]] for (r, z), p in zip(prof, P) for t in th]); L['shroom'].append(mesh(f'shroom{i}', V, geo.grid_faces(len(prof), 28, True), 'mushroom'))
    L['stick'] = []
    for i in range(6):
        g = np.random.default_rng(70 + i); d = np.array([0, 1., 0]); P = [np.zeros(3)]
        for k in range(9): d = norm(d + g.normal(0, .2, 3) * [1, 1, .35]); P.append(P[-1] + d * .42)
        S = Soup(); S.add(*tube(P, np.linspace(.07, .03, 10), 7)); S.add(*tube([P[5], P[5] + norm(d + g.normal(0, .8, 3)) * .6, P[5] + d * 1.2], [.04, .03, .015], 5)); a, b, c, r = S.get(); L['stick'].append(mesh(f'stick{i}', a, b, 'bark', c, r))

def tangent(fn, x, y, e=.25):
    n = np.array([fn(x - e, y) - fn(x + e, y), fn(x, y - e) - fn(x, y + e), 2 * e]); return norm(n)
def lay(nrm, yaw):
    """Rotation that lays local z along nrm, turned by yaw."""
    n = norm(nrm); t = norm(np.cross([0, 1, 0], n)) if abs(n[1]) < .9 else norm(np.cross([1, 0, 0], n)); b = np.cross(n, t); return np.stack([t, b, n], 1) @ rot((0, 0, 1), yaw)

def build_ground(y0, y1):
    def sheet(xs, ys, nm, extra=0.):
        X, Y = np.meshgrid(xs, ys, indexing='ij'); Z = ground(X, Y) + .09 * fbm(X / 1.3, Y / 1.3, 0, 3) - extra
        put(mesh(nm, np.stack([X, Y, Z], -1).reshape(-1, 3), geo.grid_faces(len(xs), len(ys)), 'soil'))
    sheet(np.arange(-16, 16.01, .2), np.arange(y0 - 6, y1 + 10, .2), 'near'); sheet(np.arange(-420, 421, 6.), np.arange(-260, 700, 6.), 'far', .7)

def litter(cx, y0, y1, w, dens, g, avoid=None, big=1.):
    """Oak leaves on the ground, the lower ones flat, the top ones curled up."""
    n = int((y1 - y0) * 2 * w * dens); ys = g.uniform(y0, y1, n); xs = cx(ys) + g.normal(0, w * .62, n)
    for x, y in zip(xs, ys):
        if avoid is not None and avoid(x, y): continue
        up = g.random(); N = norm(tangent(ground, x, y) + g.normal(0, .16 + .3 * up ** 3, 3)); R = lay(N, g.uniform(0, 6.28))
        if g.random() < .35: R = R @ np.diag([1, -1, -1])
        put(LIB['leaf'][g.integers(14)], (x, y, ground(x, y) + .1 + .16 * up), R, big * g.uniform(.6, 1.12))

def scatter(kind, n, box, g, s=(.7, 1.2), lift=0., keep=None, tilt=.1):
    for _ in range(n):
        x, y = g.uniform(box[0], box[1]), g.uniform(box[2], box[3])
        if keep is not None and not keep(x, y): continue
        put(LIB[kind][g.integers(len(LIB[kind]))], (x, y, ground(x, y) + lift), lay(norm(tangent(ground, x, y) * .5 + [0, 0, .5] + g.normal(0, tilt, 3)), g.uniform(0, 6.28)), g.uniform(*s))

def build_log():
    ys = np.arange(LOG_Y[0], LOG_Y[1], .12); P = np.c_[log_x(ys), ys, log_z(ys)]
    def d(th, s, r):
        X = np.cos(th) * r; Z = np.sin(th) * r
        return .16 * fbm(X * .9, s * .16, Z * .9, 4, True) - .1 + .34 * noise(X * .35, s * .13, Z * .35) - .5 * np.exp(-((LOG_Y[1] - LOG_Y[0]) - s) * 2.2)
    v, f, uv = tube(P, np.full(len(ys), LOG_R), 120, d); put(mesh('log', v, f, 'log', uv)); V = v.reshape(len(ys), 120, 3); return ys, V
def log_moss(V, ys, y0, y1, dens, g):
    """Real moss cushions on the upper side of the log."""
    a, b = np.searchsorted(ys, (y0, y1)); C = np.c_[log_x(ys), ys, log_z(ys)]; n = int((y1 - y0) * dens)
    i = g.integers(a, max(a + 1, b), n); j = g.integers(0, 120, n)
    for q, w in zip(i, j):
        p = V[q, w]; N = norm(p - C[q])
        if N[2] < -.05 or noise(p[0] * .33, p[1] * .22, p[2] * .3) + .75 * N[2] < .18: continue
        p = p + g.normal(0, .05, 3); put(LIB['moss'][g.integers(8)], p - N * .03, lay(N * .7 + [0, 0, .3], g.uniform(0, 6.28)), g.uniform(.7, 1.35))

def forest(g, corridor, eyes):
    """30 near trees and many far ones, plus thin young trees with yellow leaves."""
    k = 0
    for x in np.arange(-260, 261, 31.):
        for y in np.arange(-120, 520, 31.):
            p = np.array([x, y]) + g.uniform(-13, 13, 2)
            if corridor(*p, 9.) or np.hypot(*(p - OAK)) < 30: continue
            d, seen = eyes(p); a = g.integers(4)
            if not seen: g.random(12); continue                      # never in view and casts no shadow we see
            put(LIB['tree'][a if d < 130 else 7 + a % 2], (*p, ground(*p) - 1), rot((g.normal(), g.normal(), 0), g.normal(0, .04)) @ rot((0, 0, 1), g.uniform(0, 6.28)), g.uniform(.75, 1.15)); k += 1
            for _ in range(2):
                q = p + g.uniform(-18, 18, 2)
                if g.random() < .55 and not corridor(*q, 6.) and np.hypot(*(q - OAK)) > 26: put(LIB['tree'][g.integers(4, 7)], (*q, ground(*q) - .3), rot((g.normal(), g.normal(), 0), g.normal(0, .1)) @ rot((0, 0, 1), g.uniform(0, 6.28)), g.uniform(.6, 1.1))
    return k

def build_oak():
    """The big oak with the hole. Dense mesh on the side we climb."""
    zs = np.r_[np.arange(-2, 52, .11), np.arange(52, 150, 1.)]; P = np.c_[OAK[0] + .9 * np.sin(zs / 40), np.full(len(zs), OAK[1]), zs + ground(0, 146)]
    rad = OAK_R * (1 - .0032 * zs) * (1 + .5 * np.exp(-np.maximum(zs, 0) / 5.))
    th = np.linspace(0, 2 * np.pi, 420, endpoint=False)
    def d(t, s, r):
        X, Y = np.cos(t) * 7, np.sin(t) * 7; wob = .7 * fbm(X * .25, Y * .25, s * .07, 2)
        rid = np.abs(noise(X * .62 + wob, Y * .62, s * .085)); pl = np.clip(rid * 3.2, 0, 1) ** .6
        cross = np.clip(np.abs(noise(X * .5, Y * .5, s * .42 + 7)) * 5, 0, 1) ** .5
        return .62 * pl * (.72 + .28 * cross) + .1 * fbm(X * 1.6, Y * 1.6, s * .55, 3) - .45 + .5 * noise(X * .16, Y * .16, s * .05)
    v, f, uv = tube(P, rad, 420, d); return v, f, uv, P
def oak_with_hole():
    v, f, uv, P = build_oak(); base = P[0, 2] + 2; hc = np.array([np.interp(HOLE_Z, P[:, 2] - base, P[:, 0]), OAK[1], HOLE_Z + base])
    front = v[:, 1] < OAK[1]; e = np.hypot((v[:, 0] - hc[0]) / HOLE_R[0], (v[:, 2] - hc[2]) / HOLE_R[1]) * (1 + .1 * noise(v[:, 0] * .7, v[:, 2] * .7, 3)); 
    lip = front & (e < 2.); v[lip, 1] -= .75 * np.exp(-((e[lip] - 1.25) / .28) ** 2); inn = front & (e < 1.05); v[inn, 1] += 4.5 * np.clip((1.05 - e[inn]) / .3, 0, 1) ** .7
    return v, f, uv, hc, P

def shafts(g, n, box):
    s = np.array(mats.SUN); S = Soup()
    for _ in range(n):
        p = np.array([g.uniform(box[0], box[1]), g.uniform(box[2], box[3]), 0]); w = g.uniform(1.2, 5); side = norm(np.cross(s, [0, 1, .2])); L = 95
        a = p - s * 4; V = [a - side * w, a + side * w, a + s * L - side * w, a + s * L + side * w]
        m = 8; u = np.linspace(0, 1, m); VV = np.array([[a + s * L * q + side * w * k for k in (-1, 0, 1)] for q in u]).reshape(-1, 3); S.add(VV, geo.grid_faces(m, 3), [[q, k] for q in u for k in (0, .5, 1)])
    a, b, c, r = S.get(); o = put(mesh('shafts', a, b, 'shaft', c)); o.visible_shadow = False; o.visible_diffuse = o.visible_glossy = o.visible_transmission = False

def reset(shot):
    global MAT
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; MAT.clear(); LIB.clear(); MAT.update(mats.all_mats()); mats.sky(sc)
    l = bpy.data.lights.new('sun', 'SUN'); l.energy = 16.; l.color = (1, .80, .56); l.angle = .02; o = bpy.data.objects.new('sun', l); sc.collection.objects.link(o)
    o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Vector(mats.SUN).to_track_quat('Z', 'Y'); library(); return sc
