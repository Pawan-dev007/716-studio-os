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
    x, y = np.asarray(x, float), np.asarray(y, float); return 1.2 * noise(x / 48, y / 48, 2.2) + .3 * noise(x / 10, y / 10, 5.1)

def mesh(name, v, f, m, uv=None, r=None, smooth=True, mi=None):
    me = bpy.data.meshes.new(name); v = np.asarray(v, np.float32); f = np.asarray(f, np.int64)
    if f.shape[1] == 4 and (f[:, 2] == f[:, 3]).any():
        tri = f[:, 2] == f[:, 3]; cnt = np.where(tri, 3, 4); keep = np.ones(f.shape, bool); keep[tri, 3] = False; flat = f[keep]
    else: cnt = np.full(len(f), f.shape[1]); flat = f.ravel()
    me.vertices.add(len(v)); me.vertices.foreach_set('co', v.ravel()); me.loops.add(len(flat)); me.loops.foreach_set('vertex_index', flat.astype(np.int32))
    me.polygons.add(len(f)); me.polygons.foreach_set('loop_start', np.r_[0, np.cumsum(cnt)[:-1]].astype(np.int32))
    if uv is not None: a = me.attributes.new('leafuv', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', np.c_[uv, np.zeros(len(uv))].astype(np.float32).ravel())
    if r is not None: a = me.attributes.new('rnd', 'FLOAT', 'POINT'); a.data.foreach_set('value', np.asarray(r, np.float32))
    for q in (m if isinstance(m, list) else [m]): me.materials.append(MAT[q])
    if mi is not None: me.polygons.foreach_set('material_index', np.asarray(mi, np.int32))
    me.update(calc_edges=True); me.polygons.foreach_set('use_smooth', np.full(len(f), smooth)); return me

def put(me, loc=(0, 0, 0), R=None, s=1., name=None):
    o = bpy.data.objects.new(name or me.name, me)
    M = np.eye(4); M[:3, :3] = (np.eye(3) if R is None else R) * (s if np.isscalar(s) else np.asarray(s)); M[:3, 3] = loc
    o.matrix_world = Matrix(M.tolist()); bpy.context.scene.collection.objects.link(o); return o

LIB = {}
def pair(name, wood, lv, mw, ml):
    a, b, c, r = wood.get(); a2, b2, c2, r2 = lv.get(); return mesh(name, np.r_[a, a2], np.r_[b, b2 + len(a)], [mw, ml], np.r_[c, c2], np.r_[r, r2], mi=np.r_[np.zeros(len(b)), np.ones(len(b2))])
def solo(name, q, m): return mesh(name, q[0], q[1], m, q[2], q[3] if len(q) > 3 else None)
def library(want=()):
    L = LIB; w = set(want)
    L['leaf'] = [solo(f'leaf{i}', geo.oak_leaf(1.2, .34 + .09 * (i % 3), 3 + .5 * (i % 3), seed=i, curl=.3 + .28 * (i % 5), bend=(-.1, .4, .8, .2)[i % 4], wrinkle=.04 + .03 * (i % 4)), 'litter') for i in range(16)]
    if 'ground' in w:
        L['big'] = [solo(f'big{i}', geo.oak_leaf(1.45, .50, 3.1 + .3 * (i % 2), 110, 17, seed=60 + i, curl=.25 + .2 * (i % 3), bend=(.2, .5, -.1)[i % 3], wrinkle=.07), 'litterh') for i in range(8)]
        L['orange'] = [solo(f'orange{i}', geo.oak_leaf(1.45, .50, 3.1 + .3 * (i % 2), 90, 15, seed=80 + i, curl=.25 + .2 * (i % 3), bend=(.2, .5, -.1)[i % 3], wrinkle=.07), 'orange') for i in range(6)]
        L['fern'] = [solo(f'fern{i}', geo.fine_fern(i).get(), 'fern') for i in range(4)]; L['moss'] = [solo(f'moss{i}', geo.feather_moss(i), 'moss') for i in range(8)]
        L['broad'] = [solo(f'broad{i}', geo.broadleaf(i).get(), 'broad') for i in range(6)]; L['crumb'] = [solo(f'crumb{i}', geo.crumbs(i).get(), 'crumb') for i in range(5)]; L['shroom'] = []
        for i in range(4):
            hh = .5 + .16 * i; R0 = .30 + .06 * i; prof = [(.05 + .02 * (1 - t), t * hh) for t in np.linspace(0, 1, 6)] + [(R0 * .5, hh - .02), (R0 * .97, hh - .07)] + [(R0 * math.cos(a), hh - .05 + R0 * .75 * math.sin(a)) for a in np.linspace(0, 1.55, 12)]; th = np.linspace(0, 6.283, 28, endpoint=False)
            V = np.array([[.05 * math.sin(z * 3) + r * np.cos(t) * (1 + .04 * np.sin(3 * t)), r * np.sin(t), z] for r, z in prof for t in th]); L['shroom'].append(mesh(f'shroom{i}', V, geo.grid_faces(len(prof), 28, True), 'mushroom'))
        L['stick'] = []
        for i in range(5):
            g = np.random.default_rng(70 + i); d = np.array([0, 1., 0]); P = [np.zeros(3)]
            for k in range(9): d = norm(d + g.normal(0, .2, 3) * [1, 1, .35]); P.append(P[-1] + d * .42)
            S = Soup(); S.add(*tube(P, np.linspace(.05, .02, 10), 7)); S.add(*tube([P[5], P[5] + norm(d + g.normal(0, .8, 3)) * .6, P[5] + d * 1.2], [.03, .02, .01], 5)); L['stick'].append(solo(f'stick{i}', S.get(), 'bark'))
    if 'moss' in w and 'moss' not in L: L['moss'] = [solo(f'moss{i}', geo.feather_moss(i), 'moss') for i in range(8)]
    L['tree'] = [pair(f'tree{i}', *geo.slim_tree(20 + i, H, r, f, n, 1.25), 'bark', 'canopy') for i, (H, r, f, n) in enumerate(((150, 1.5, .24, 30), (170, 1.8, .30, 30), (135, 1.2, .16, 28), (160, 1.4, .42, 26)))]
    L['bush'] = [pair(f'bush{i}', *geo.slim_tree(40 + i, H, .32, .12, 16, .62, 18), 'bark', 'canopy') for i, H in enumerate((34, 46, 26))]
    if 'shoot' in w: L['shoot'] = [pair(f'shoot{i}', *geo.side_shoot(300 + i, 7.5 + i % 3, 62, .85), 'bark', 'shoot') for i in range(7)]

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

def forest(g, keep, box, step=22., low=.8, H=(.85, 1.15)):
    """Slim trees and yellow-green undergrowth. keep(x, y) says where they may stand."""
    n = 0
    for x in np.arange(box[0], box[1], step):
        for y in np.arange(box[2], box[3], step):
            p = np.array([x, y]) + g.uniform(-step * .45, step * .45, 2); a = g.integers(4); s = g.uniform(*H); t = rot((g.normal(), g.normal(), 0), g.normal(0, .035)) @ rot((0, 0, 1), g.uniform(0, 6.28))
            if keep(*p): put(LIB['tree'][a], (*p, ground(*p) - .5), t, s); n += 1
            q = p + g.uniform(-step * .5, step * .5, 2)
            if g.random() < low and keep(*q): put(LIB['bush'][g.integers(3)], (*q, ground(*q) - .3), rot((0, 0, 1), g.uniform(0, 6.28)), g.uniform(.6, 1.2))
    return n

def reset(shot, want=(), energy=9.):
    global MAT
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; MAT.clear(); LIB.clear(); MAT.update(mats.all_mats()); mats.sky(sc)
    l = bpy.data.lights.new('sun', 'SUN'); l.energy = energy; l.color = (1, .92, .78); l.angle = .02; o = bpy.data.objects.new('sun', l); sc.collection.objects.link(o)
    o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Vector(mats.SUN).to_track_quat('Z', 'Y'); library(want); return sc
