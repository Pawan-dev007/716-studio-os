"""The seven shots of "There you are": yard, squirrel, truck and the crew. build(shot) returns a scene with every frame keyed."""
import os, sys, math, bpy, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); CREW = '/tmp/claude-0/s/371896340450/scratchpad/mh/crew_%s.blend'
import yard716 as Y
from yard716 import ground, TREE, RT
import mats, geo, world, hero, tools716 as W7, crewpose as C7
from world import LIB, MAT, put, mesh, lay
from geo import norm, rot, basis, noise
from shots import Cam, keyed, M4, ss, lerp, wob, bound, gait as paws_gait, UP
FPS = 24; SHOTS = {1: (0., 3.4), 2: (3.4, 3.4), 3: (6.8, 4.), 4: (10.8, 2.4), 5: (13.2, 2.6), 6: (15.8, 3.8), 7: (19.6, 3.6)}; IRIS = {1: 1.2, 2: 2.4, 3: .55, 4: 1.8, 5: 3.2, 6: 3.2, 7: .75}
SUNS = {1: (-40, 30), 2: (-60, 34), 3: (-60, 40), 4: (-112, 32), 5: (-112, 32), 6: (-118, 34), 7: (-100, 32)}; EXPO = {1: .55, 2: .3, 3: .35, 4: .45, 5: .45, 6: .45, 7: .40}; PARK = np.array([60., 15., 0.]); LD = .34           # LD: depth of the leaf layer
u2 = lambda a: np.array([a[0], a[1], 0.]); hyp = np.hypot; gz = lambda x, y: float(ground(x, y))

# ---------------------------------------------------------------- where the squirrel is
def s1(t):
    k = 1 - (1 - min(1, t / 3.05)) ** 1.5; y = 3 + 46.5 * k; x = 6.5 - 5.5 * k; go = 1 - ss(t, 2.3, 3.0); up, tilt = bound(t); p = np.array([x, y, gz(x, y) + LD + 1.35 + .24 * go * up]); f = norm(np.array([-.13 - .20 * k, 1, -.10 + .05 * go * tilt])); f = norm(lerp(f, [-.62, 1, .55], ss(t, 2.55, 3.35))) + np.array([wob(t, 1, 5), 0, wob(t, 2, 5)]) * (.012 + .03 * go); c = Cam(p, f, roll=.05 * go * math.sin(t * 6.28) + .04 * wob(t, 4, 2), lens=21, focus=9.)
    def path(d): yy = y + d; xx = x - .13 * d; return np.array([xx, yy, gz(xx, yy) + LD + .34]), UP, norm(np.array([-.13, 1, 0]))
    H = [paws_gait(t, s, path) for s in (-1, 1)]; rest = [(lambda q: (q[0] + np.array([s * .42, 0, .1]), norm(np.array([-.1 * s, 1, -.12])), UP))(path(1.6 + .1 * s)) for s in (-1, 1)]; return c, [tuple(lerp(b, a, go) for a, b in zip(h, r)) for h, r in zip(H, rest)], None
def s2(t): p = np.array([-1.6, 52.6, gz(-1.6, 52.6) + 1.9]); k = ss(t, 0, 1.5); f = norm(lerp([-.30, .72, .75], [-.10, .40, 1.05], k)) + np.array([wob(t, 1, .9), wob(t, 3, .9), 0]) * .035; return Cam(p, f, up=(0, -.3, 1), roll=.10 * wob(t, 4, .5) + .06 * t, lens=19, focus=30.), None, None
DIG = np.array([1.2, 50.2]); SC = [(.42 + .27 * i, -1 if i % 2 else 1) for i in range(9)]            # scratches: time, paw
def s3(t):
    b = np.array([DIG[0], DIG[1] - 2.2, gz(DIG[0], DIG[1] - 2.2)]); jig = sum(math.exp(-((t - a) / .07) ** 2) for a, _ in SC); stop = ss(t, 2.9, 3.2); p = b + UP * (2.15 - .22 * ss(t, .1, .5) + .10 * stop) + np.array([0, .05 * jig, -.06 * jig]); f = norm(lerp([0, 1, -.62], [0, 1, -.92], ss(t, 0, .4))); f = f + np.array([wob(t, 1, 1.4), 0, wob(t, 2, 1.4)]) * .03 + np.array([.22 * (ss(t, 3.15, 3.35) - ss(t, 3.55, 3.75)), 0, 0]); c = Cam(p, f, roll=.05 * wob(t, 3, .8) + .10 * (ss(t, 3.2, 3.4) - ss(t, 3.6, 3.8)), lens=23, focus=2.6); H = []
    for s in (-1, 1):
        q = np.array([DIG[0] + s * .45, DIG[1] - .62, 0.]); q[2] = gz(*q[:2]) + LD * (1 - .8 * ss(t, .5, 2.2)) + .12; d = norm(np.array([-.1 * s, 1, -.28]))
        for a, w in SC:
            if w == s and a - .16 <= t <= a + .20: u = (t - a + .16) / .36; lift = math.sin(math.pi * min(1, u / .45)) if u < .45 else 0; q = q + np.array([0, .55 * math.sin(math.pi * min(1, u / .5) / 2) * (1 if u < .5 else math.cos(math.pi * (u - .5))), .42 * lift - .10 * (u > .45)]); d = norm(d + np.array([0, 0, -.5 * math.sin(math.pi * u)]))
        H.append((q, d, UP))
    return c, H, None
def s4(t): k = ss(t, 0, .45); p = np.array([5.5, 47.5, 0]); p[2] = gz(5.5, 47.5) + .55 + 1.95 * k; T = truck_at(t); a = lerp([42, -20, 6], T + [-8, 0, 9], ss(t, .1, 1.2)); f = norm(a - p) + np.array([0, 0, .03]); return Cam(p, f + np.array([wob(t, 1, 1.2), 0, wob(t, 2, 1.2)]) * .018, roll=.04 * wob(t, 3, .7), lens=25, focus=60.), None, None
def truck_at(t): u = min(1, t / 1.95); return PARK + np.array([0, -92 * (1 - u) ** 2.1, 0])
C5 = np.array([6., 47.]); F5 = norm(np.array([50., -31., 0.])); R5 = np.array([F5[1], -F5[0], 0])
def s5(t): p = u2(C5) - F5 * 2.4 * ss(t, .9, 2.6); p[2] = gz(*p[:2]) + 2.6; return Cam(p, F5 + UP * (.155 + .10 * ss(t, .8, 2.6)) + np.array([wob(t, 1, 1.2), 0, wob(t, 2, 1.2)]) * .014, roll=.03 * wob(t, 3, .7), lens=27, focus=float(max(14, 44 - 13.6 * t))), None, None
C6 = np.array([-7.5, 67.]); F6 = norm(np.array([.75, -.66, 0])); R6 = np.array([F6[1], -F6[0], 0])
def s6(t): k = ss(t, .1, 1.3); p = u2(C6) + R6 * (1.6 - 7.4 * k) + F6 * 1.0 * k; p[2] = gz(*p[:2]) + 2.9 + .25 * k; return Cam(p, F6 + UP * .085 - R6 * (.05 - .05 * k) + np.array([wob(t, 1, .9), 0, wob(t, 2, .9)]) * .016, roll=-.05 * (1 - k) + .03 * wob(t, 3, .7), lens=27, focus=float(lerp(9, 38, ss(t, .1, .7)))), None, None
F7 = norm(np.array([.80, -.60, 0])); R7 = np.array([F7[1], -F7[0], 0]); AC = np.array([3.2, 49.0])
def s7(t):
    k = ss(t, .0, 1.25); back = 6.2 - 4.1 * k; g_ = ss(t, 1.35, 1.7); L = ss(t, 1.75, 2.45); go = 1 - ss(t, .9, 1.25); up, tl = bound(t); p = u2(AC) - F7 * back; p[2] = gz(*p[:2]) + 1.72 + .10 * go * up + .35 * L; A0 = np.array([*AC, gz(*AC) + .62]); look = lerp(A0 + F7 * 4 + UP * .6, A0 + UP * .15, ss(t, .3, 1.1)); f = norm(look - p); f = norm(lerp(f, F7 + UP * .02, L)); fo = lerp(float(np.linalg.norm(A0 - p)), 1.55, L); fo = lerp(fo, 50., ss(t, 2.75, 3.05)); c = Cam(p, f + np.array([wob(t, 1, 1.3), 0, wob(t, 2, 1.3)]) * .016, roll=.04 * wob(t, 3, .8), lens=24, focus=float(fo)); R0 = basis(norm(np.array([-.75, .35, -.12])), .4) @ rot((1, 0, 0), -math.pi / 2)
    pos = lerp(A0, c.at(.02 * wob(t, 6, 2), -.36 + .012 * math.sin(t * 2.4), 1.55), L); tip = norm(c.u + c.f * .1); r, uu, _ = geo.frame(tip, c.f); from_ = C7.Matrix(R0.tolist()).to_quaternion(); to = C7.Matrix(np.stack([-r, uu, tip], 1).tolist()).to_quaternion(); RA = np.array(from_.slerp(to, L).to_matrix()); H = []
    def path(d): q = u2(p) + F7 * d; q[2] = gz(*q[:2]) + .55; return q, UP, F7
    for s in (-1, 1): a = paws_gait(t, s, path, 2.2, .8, .42, .4); b = path(1.45 + .1 * s); b = (b[0] - R7 * s * -.42 + UP * .1, norm(F7 - UP * .12), UP); h = tuple(lerp(y, x, go) for x, y in zip(a, b)); h = tuple(lerp(x, y, g_) for x, y in zip(h, (A0 + R7 * s * .36 - F7 * .12, norm(F7 * .9 - R7 * s * .35), norm(UP * .8 + R7 * s * .6)))); H.append(tuple(lerp(x, y, L) for x, y in zip(h, (pos + c.r * s * .42 + c.u * .05 - c.f * .10, norm(-c.r * s * .8 + c.f * .42 + c.u * .22), norm(c.u * .85 + c.r * s * .5 - c.f * .1)))))
    return c, H, (pos, RA)
VIEW = {1: s1, 2: s2, 3: s3, 4: s4, 5: s5, 6: s6, 7: s7}
def squirrel(shot, T, sc):
    fr = [round(t * FPS) for t in T]; D = [VIEW[shot](max(0., t)) for t in T]; cd = bpy.data.cameras.new('cam'); cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); sc.camera = cam; cd.sensor_width = 36; cd.lens = D[0][0].lens; cd.clip_start, cd.clip_end = .02, 4000; keyed(cam, fr, [M4(c.p, c.mat()) for c, _, _ in D]); cd.dof.use_dof = True; cd.dof.aperture_blades = 7; cd.dof.aperture_fstop = IRIS[shot]
    for f, (c, _, _) in zip(fr, D): cd.dof.focus_distance = float(c.focus); cd.dof.keyframe_insert('focus_distance', frame=f)
    if D[0][1]:
        grip = shot == 7
        for i, s in enumerate((-1, 1)):
            h, f = hero.group(hero.paw(s, grip), 'hand'), hero.group(hero.forearm(s), 'arm'); mh, mf = [], []
            for t, (c, H, _) in zip(T, D): p, d, n = H[i]; mh.append(M4(p, basis(norm(d), 0, norm(n)))); sh = c.at(s * .50, -1.35, .15) if shot == 3 else lerp(c.at(s * .5, -1.1, -.1), c.at(s * .85, -1.5, .5), ss(t, 1.75, 2.45)) if shot == 7 else c.at(s * .55, -1.05, -.2); mf.append(M4(p, basis(norm(p - sh), 0, norm(n))))
            z = .92 if grip else 1.1; keyed(h, fr, [m @ np.diag([z] * 3 + [1]) for m in mh]); keyed(f, fr, [m @ np.diag([z, 1.05, z, 1]) for m in mf])
    if D[0][2] is not None: keyed(hero.group(hero.acorn(), 'acorn'), fr, [M4(*x[2]) @ np.diag([1.15] * 3 + [1]) for x in D])
    return fr, D

# ---------------------------------------------------------------- leaves
def leafR(g, up=None): up = g.random() if up is None else up; R = lay(norm(UP + g.normal(0, .15 + .42 * up ** 2, 3)), g.uniform(0, 6.28)); return R @ np.diag([1, -1, -1]) if g.random() < .4 else R
def litter(n, box, g, keep=None, lift=.0, s=(.7, 1.25)):
    out = []
    for x, y in zip(g.uniform(box[0], box[1], n), g.uniform(box[2], box[3], n)):
        if hyp(x - TREE[0], y - TREE[1]) < RT + .8 or (keep and not keep(x, y)): continue
        up = g.random(); out.append(put(LIB['leaf'][g.integers(16)], (x, y, ground(x, y) + .10 + LD * up + lift), leafR(g, up), g.uniform(*s)))
    return out
def drift(n, T, fr, g, box, vz=(2.4, 4.4), near=None, far=2.6):
    """Leaves coming down from the crown."""
    for _ in range(n):
        q = np.array([g.uniform(*box[0]), g.uniform(*box[1]), 0.]); z0 = g.uniform(*box[2]); w, ph, v = g.uniform(1.4, 3.), g.uniform(0, 6), g.uniform(*vz); ax = norm(g.normal(size=3)); R0 = basis(norm(g.normal(size=3))); sc = g.uniform(.8, 1.2)
        ms = [M4(q + [1.3 * math.sin(w * t + ph) + .7 * t, .8 * math.cos(w * t * .8 + ph), max(z0 - v * t, float(ground(q[0], q[1])) + LD)], rot(ax, w * 1.3 * t + math.sin(w * t)) @ R0) @ np.diag([sc] * 3 + [1]) for t in T]
        if near is None or min(np.linalg.norm(m[:3, 3] - d[0].p) for m, d in zip(ms, near)) > far: keyed(put(LIB['leaf'][g.integers(16)]), fr, ms)
def blown(P0, jet, T, fr, g, wind=None):
    """Leaves on the ground pushed by the blower. jet(t) gives the nozzle point and direction. Small steps, gravity, drag, tumbling."""
    n = len(P0); p = P0.copy(); v = np.zeros((n, 3)); m = g.uniform(.7, 1.4, n); ang = np.zeros(n); ax = norm(g.normal(size=(n, 3)) * [1, 1, .4]); ax /= np.linalg.norm(ax, axis=1)[:, None]; R0 = [leafR(g, .4) for _ in range(n)]; keep = [[] for _ in range(n)]; moved = np.zeros(n, bool); sub = 5; dt = 1 / FPS / sub; ph = g.uniform(0, 6, n)
    for i, t in enumerate(T):
        for k in range(n): keep[k].append((p[k].copy(), ang[k]))
        for j in range(sub):
            tt = t + j * dt; N, d = jet(max(0, tt)); q = p - N; a = q @ d; off = np.linalg.norm(q - a[:, None] * d, axis=1); w = np.exp(-(off / (1.6 + .24 * np.maximum(a, 0))) ** 2) * (a > -.5) * np.clip(1 - a / 17, 0, 1) ** .7; w *= np.clip(1.4 - (p[:, 2] - ground(p[:, 0], p[:, 1])) / 9, .1, 1); gust = 1 + .5 * np.sin(tt * 21 + ph)
            F = (w * 250 * gust / m)[:, None] * (d * [1, 1, 0] + UP * (.52 + .34 * np.sin(ph * 3))[:, None] + .35 * ax) ; air = p[:, 2] > ground(p[:, 0], p[:, 1]) + .5; v += dt * (F - UP * 26 * air[:, None] - v * np.where(air, 2.6, 9.)[:, None]); st = (~air) & (np.linalg.norm(v, axis=1) < .8) & (w < .02); v[st] = 0; p += v * dt; gl = ground(p[:, 0], p[:, 1]) + .22; lo = p[:, 2] < gl; p[lo, 2] = np.maximum(gl[lo], p[lo, 2]) if 0 else gl[lo]; v[lo, 2] = np.maximum(v[lo, 2], 0); sp = np.linalg.norm(v, axis=1); ang += dt * sp * .62; moved |= sp > 1.
    for k in range(n):
        s = g.uniform(.75, 1.2); me = LIB['leaf'][g.integers(16)]
        if not moved[k]: put(me, P0[k], R0[k], s)
        else: keyed(put(me), fr, [M4(q, rot(ax[k], a) @ R0[k]) @ np.diag([s] * 3 + [1]) for q, a in keep[k]])

# ---------------------------------------------------------------- the yard for each shot
def yard(shot, g):
    Y.extra(); Y.floor(); Y.oak(g, .05); Y.house(-52, Y.FRONT, 82, 110, 'siding'); Y.house(-160, Y.FRONT + 4, 78, 100, 'brick', H=50.)
    M_ = Y.maples(); P_ = [(104, 118, .8), (128, 60, 1.0), (118, -40, .9), (150, -110, 1.1), (124, -170, .9), (176, 20, 1.1), (190, -210, 1.2), (96, -300, 1.1), (40, -300, 1.), (-30, -290, 1.1), (-100, -300, 1.), (150, -330, 1.2), (250, -60, 1.3), (260, 100, 1.3), (250, -250, 1.3), (-120, 330, 1.2), (-40, 380, 1.3), (60, 340, 1.2), (130, 330, 1.2), (-190, 260, 1.1), (210, 250, 1.2), (-150, 40, 1.), (-170, 130, 1.1)]
    for i, (x, y, s) in enumerate(P_): put(M_[(i * 5 + 2) % len(M_)], (x, y, -1), rot(UP, i * 2.1), s)
    for x, y, a, sd in ((-20, -300, math.pi, 'siding2'), (92, -330, math.pi, 'siding'), (205, -20, -math.pi / 2, 'siding'), (212, -130, -math.pi / 2, 'brick'), (205, 90, -math.pi / 2, 'siding2'), (212, -245, -math.pi / 2, 'siding2')):            # over the road and on the side street, facing us
        old = set(bpy.data.objects); Y.house(-40, 0, 80, 90, sd); M = Y.Matrix.Translation((x, y, 0)) @ Y.Matrix.Rotation(a, 4, 'Z')
        for o in set(bpy.data.objects) - old: o.matrix_world = M @ o.matrix_world
def lorry(g, T, fr, at, load=0.):
    root, WH = Y.truck(g); m = []
    for t in T: p = at(max(0, t)); pv = at(max(0, t) - .04); ac = (at(max(0, t) + .04)[1] - 2 * p[1] + pv[1]) / .0016; stop = t - 1.95; nod = math.radians(.9 * math.exp(-max(0, stop) * 4) * math.cos(max(0, stop) * 10) * (stop > 0) + .8 * ss(t, .2, .8) * (stop <= 0)) if shot_ == 4 else 0; m.append(M4(p + UP * .1, rot(UP, -math.pi / 2) @ rot((0, 1, 0), -nod)) @ np.diag([10., 10., 10., 1]))
    keyed(root, fr, m)
    for w in WH:
        w.rotation_mode = 'XYZ'; r0 = w.rotation_euler.copy()
        for f, t in zip(fr, T): w.rotation_euler = (r0[0], r0[1] - (at(max(0, t))[1] - PARK[1]) / 4.1, r0[2]); w.keyframe_insert('rotation_euler', index=1, frame=f)
    if load:
        n = 34; a, b = np.meshgrid(np.linspace(-1, 1, n), np.linspace(-1, 1, n), indexing='ij'); z = 1.35 + load * (1 - np.abs(a) ** 3) * (1 - np.abs(b) ** 3) + .05 * noise(a * 4, b * 4, 1.); h = put(mesh('load', np.stack([1.81 + a * .87, b * .76, z], -1).reshape(-1, 3), geo.grid_faces(n, n), 'litter')); h.parent = root
        for _ in range(620): i, j = g.integers(n, size=2); q = np.array([1.81 + a[i, j] * .87, b[i, j] * .76, z[i, j] + g.uniform(0, .05)]); o = put(LIB['leaf'][g.integers(16)], q, leafR(g), .1 * g.uniform(.8, 1.2)); o.parent = root
    return root, m
shot_ = 0

# ---------------------------------------------------------------- the crew at work
class Worker:
    def __init__(s, k, tool=None):
        s.B = C7.Body(CREW % k, k); s.tool = tool; s.K = {}
        if tool == 'blower': s.pack, s.wand, s.muffs = W7.blower(s.B)
        if tool in ('rake', 'rakewalk'): s.rake = W7.rake()
        for o in s.B.obs: o.animation_data_clear() if o.type != 'ARMATURE' else None
    def log(s, name, m): s.K.setdefault(name, []).append(m)
    def done(s, fr): [keyed(getattr(s, n), fr, ms) for n, ms in s.K.items()]
    def wear(s):
        if s.tool == 'blower': m = np.eye(4); B = s.B; m[:3, 3] = (0, BACK[B.who], B.h['upperarm_l'][2] - .10); s.log('pack', B.off('spine_03', m)); s.log('muffs', B.off('head', np.eye(4)))
BACK = {'a': .165, 'b': .15, 'c': .14}
def wand_hold(w, tip, hip=(0, 0, 0)):
    """Tube from the right hip to the nozzle point. Returns the right hand's grip and logs the tube."""
    B = w.B; a = np.array([-.27, .02, .60 * B.H + .52]) + hip; d = norm(np.asarray(tip) - a); f = -d; r = norm(np.cross(f, UP)); u = np.cross(r, f); m = np.eye(4); m[:3, :3] = np.stack([r, f, u], 1); m[:3, 3] = a; w.K.setdefault('wand', []).append(B.M @ m); return ('grip', a + d * .39 + u * .115, u * .97 + d * .1, d), a + d * 1.2, d
def on_path(B, p0, d, dist): yaw = math.atan2(d[0], -d[1]); p = u2(p0) + u2(d) * dist * 10; B.place(p[0], p[1], gz(p[0], p[1]) + .12, yaw)
def crew_walk(T, fr, g):
    """Shot 5: the three of them come over from the truck."""
    L = [('a', 'blower', 50., 1.5, 1.42, 0.), ('b', 'rakewalk', 53., -8.6, 1.38, .37), ('c', 'roll', 57., 10.2, 1.45, .71)]
    for k, tool, f0, r0, sp, ph in L:
        w = Worker(k, tool); B = w.B; d = -F5 + R5 * (-r0 * .0065); d = norm(d)
        if tool == 'roll': w.roll = W7.group('roll', [W7.tb([(0, y, 0) for y in np.linspace(-.42, .42, 30)], .085, 'tarp', 28, lambda a, s_, r: .008 * noise(a * 2, s_ * 9, 1.) + .006 * np.sin(a * 3 + s_ * 6))])
        for t, f in zip(T, fr):
            s_ = sp * max(-.1, t); on_path(B, u2(C5) + F5 * f0 + R5 * r0, d, s_); walkd = s_ + ph
            def arms(B, a, s, w=w, t=t):
                l, el = C7.swing(B, 'l', a, .85); r, er = C7.swing(B, 'r', a, .85)
                if w.tool == 'blower': bob = -.018 * math.cos(2 * a); r = wand_hold(w, (-.33 + .03 * s, -.80, .26 + bob), (0, 0, bob - .04))[0]; er = np.array([-.5, 1., -.1])
                if w.tool == 'rakewalk': sh = B.h['upperarm_r']; top = np.array([sh[0] - .07, -.30, sh[2] - .30 + .02 * s]); ax = norm(np.array([.02, .62, .78])); r = ('grip', top, ax, (.1, -1, .25)); er = np.array([-.5, .6, -.8]); m = np.eye(4); m[:3, :3] = np.stack([norm(np.cross([0, 1, 0], -ax)), np.cross(-ax, norm(np.cross([0, 1, 0], -ax))), -ax], 1); m[:3, 3] = top - ax * .42; w.K.setdefault('rake', []).append(B.M @ m)
                if w.tool == 'roll': sh = B.h['upperarm_l']; q = np.array([sh[0] + .075, -.06, B.H + .16 + .012 * math.cos(2 * a)]); l = ('hang', q + [.05, -.17, -.085], (-.35, -.9, .12), (-.5, -.2, 1.)); el = np.array([.6, 1., -.3]); m = np.eye(4); m[:3, :3] = rot((1, 0, 0), .10) @ rot(UP, .08); m[:3, 3] = q; w.K.setdefault('roll', []).append(B.M @ m)
                return (l, r), (el, er)
            C7.walk(B, walkd, arms, step=.70, look=({'a': 5, 'b': 2, 'c': 4}[k], {'a': 0, 'b': -14 * ss(t, .5, 1.) + 10 * ss(t, 1.6, 2.1), 'c': 16 * ss(t, .7, 1.2)}[k], 0), lean=3.); w.wear(); B.key(f)
        w.done(fr)
def stand(B, hw=.12, fwd=.0, yaw=12): z = B.h['ball_l'][2]; y = B.h['ball_l'][1]; return [((hw, y - fwd, z), 0, yaw), ((-hw, y + fwd, z), 0, -yaw)]
def rake_pull(w, t, per=1.55):
    B = w.B; u = (t / per) % 1.; ss_ = lambda a, b: ss(u, a, b); pull = ss_(.18, .66); back = ss_(.70, 1.); y = -1.42 + .78 * (pull - back); lift = .20 * math.sin(math.pi * ss_(.66, 1.)) ** 1.2 + .03 * (1 - ss_(.08, .18)); head = np.array([.03, y, .02 + lift]); lean = 13 - 9 * (pull - back); top = np.array([.10, -.18 + .12 * (pull - back), B.H + .40]); ax = norm(top - head); top = head + ax * W7.RAKE
    r = norm(np.cross(ax, [0, 1, 0])); r = -r if r[0] < 0 else r; m = np.eye(4); m[:3, :3] = np.stack([r, np.cross(ax, r), ax], 1); m[:3, 3] = top; w.log('rake', B.M @ m); H = [('grip', top - ax * .62, ax), ('grip', top - ax * .14, ax)]; f = stand(B, .13, .17, 14); hp = (.0, -.05 + .06 * (pull - back), -.055 - .02 * (1 - pull + back)); return B.pose(hip=hp, hrot=(lean * .5, 1, 8 * (pull - back) - 4), bend=(lean + 6, 0, -8 * (pull - back) + 4), look=(16, 0, 0), feet=f, hands=H, elbows=[np.array([.7, .35, -.6]), np.array([-.8, .4, -.3])])
def crew_work(T, fr, g):
    """Shot 6: blower in front, rake behind, the tarp on its way to the truck."""
    A0 = u2(C6) + F6 * 38 + R6 * 5.5; da = norm(-R6 * .93 - F6 * .36); w = Worker('a', 'blower'); B = w.B; N = []
    def body(t): return .42 * t
    for t, f in zip(T, fr):
        on_path(B, A0, da, body(t)); sw = math.sin(t * 2 * math.pi / 1.7 + .6); tip = np.array([-.10 + .52 * sw, -1.05 - .06 * abs(sw), .20 + .02 * math.sin(t * 9)])
        def arms(B, a, s): r, n, d = wand_hold(w, tip, (0, 0, -.03)); l, el = C7.swing(B, 'l', a, .35); N.append((B.w(n), norm(B.M[:3, :3] @ (d * [1, 1, .25])))); return (l, r), (el, np.array([-.6, 1, -.2]))
        C7.walk(B, body(t), arms, step=.42, look=(16, 9 * sw, 0), lean=5.); w.wear(); B.key(f)
    w.done(fr); t0 = T[0]; jet = lambda t: N[min(len(N) - 1, max(0, int(round((t - t0) * FPS))))]
    c = N[0][0]; dd = u2(da); sd = np.array([dd[1], -dd[0], 0]); n = 4200; a, b = 1 + 34 * g.random(n) ** 1.1, g.normal(0, 8.5, n); P = np.array([u2(c) + dd * x + sd * y for x, y in zip(a, b)]); ok = (hyp(P[:, 0] - TREE[0], P[:, 1] - TREE[1]) > RT + 1) & (P[:, 0] < 43); P, a_ = P[ok], a[ok]; P[:, 2] = ground(P[:, 0], P[:, 1]) + .12 + (LD + .9 * np.exp(-((a_ - 7) / 5) ** 2)) * g.random(len(P)); blown(P, jet, T, fr, g)
    # rake
    p = u2(C6) + F6 * 50 + R6 * 10.5; w = Worker('b', 'rake'); B = w.B; d = norm(-R6 * .62 - F6 * .78)
    for t, f in zip(T, fr): on_path(B, p, d, 0); rake_pull(w, t + .3); B.key(f)
    w.done(fr); q = B.w((0, -.78, 0))
    for _ in range(520): x = q + np.array([*g.normal(0, (4.2, 3.4)), 0]); r = hyp(*(x - q)[:2]); x[2] = gz(*x[:2]) + .1 + 1.5 * math.exp(-(r / 3.4) ** 2) * g.random(); put(LIB['leaf'][g.integers(16)], x, leafR(g), g.uniform(.75, 1.2))
    # tarp
    p = np.array([37.5, 47., 0]); w = Worker('c'); B = w.B; d = norm(np.array([.12, -1., 0])); w.tarp = W7.tarp(g)
    for t, f in zip(T, fr):
        on_path(B, p, d, .85 * t); h = np.array([-.13, .02, B.h['upperarm_r'][2] - .07 - .05]); m = np.eye(4); m[:3, 3] = h + [0, .04, .92 - h[2] + 0]; m[:3, :3] = np.eye(3); m[2, 3] = .93; m[1, 3] = .30; w.K.setdefault('tarp', []).append(B.M @ m)
        def arms(B, a, s): return (('grip', (.03, .235, .985), (.2, -1., .35), (-.5, .7, -.4)), ('grip', (-.10, .24, .975), (-.2, -1., .35), (.2, .8, -.5))), (np.array([1, .1, -.3]), np.array([-1, .1, -.3]))
        C7.walk(B, .85 * t, arms, step=.52, look=(6, -8, 0), lean=15.); B.key(f)
    w.done(fr)
def crew_done(T, fr, g):
    """Shot 7: the job is finished. One waves, the other two stand by the truck."""
    for k, tool, f_, r_, yaw_ in (('c', None, 40., .3, .10), ('a', None, 42., -11., -.40), ('b', 'rake', 47., 12., .35)):
        w = Worker(k, tool); B = w.B; p = u2(AC) + F7 * f_ + R7 * r_; d = -F7; d = rot(UP, yaw_) @ d
        for t, f in zip(T, fr):
            on_path(B, p, d, 0); br = math.sin(t * 2.1 + ord(k)); sway = .016 * math.sin(t * .9 + ord(k)); l, el = C7.swing(B, 'l', 1.3); r, er = C7.swing(B, 'r', 1.3); lk = (7, 0, 0); H = [l, r]; E = [el, er]
            if k == 'c':
                u = ss(t, 1.9, 2.4); sh = B.h['upperarm_r']; wv = math.sin((t - 2.3) * 9.) * u; up_ = np.array([sh[0] - .25 - .05 * wv, -.20, sh[2] + .20]); H[1] = ('hang', lerp(r[1], up_, u), lerp(r[2], (-.22 * wv, -.05, 1), u), lerp(r[3], (1., -.1, .1), u)); E[1] = lerp(er, (-.8, .1, -1.), u); lk = (9 + 3 * u, 4 * u, -3 * u)
            if k == 'b': top = np.array([-.36, -.20, 1.62]); ax = np.array([.0, 0, 1.]); m = np.eye(4); m[:3, 3] = (-.36, -.20, W7.RAKE + .01); w.log('rake', B.M @ m); H[1] = ('grip', (-.36, -.20, 1.30), ax, (-.2, -1, .15)); E[1] = np.array([-1, .5, -.7])
            if k == 'a': H = [('hang', np.array([B.h['thigh_l'][0] + .13, -.03, B.H + .10]), (-.75, -.45, -.5), (-.2, .9, .3)), r]; E[0] = np.array([1., .5, .1]); lk = (6, 18, 0)
            B.pose(hip=(sway, 0, -.012), hrot=(1, 60 * sway, 0), bend=(2 + .5 * br, -60 * sway, 0), look=lk, feet=stand(B, .13, .04 if k != 'b' else -.05), hands=H, elbows=E, curl=(26, 8 if k == 'c' and t > 2 else 74 if k == 'b' else 26)); B.key(f)
        w.done(fr)
def cab(T, fr, root_m, g):
    """Shot 4: two of the crew on the front seat."""
    for k, y in (('a', -.42), ('b', .42)):
        w = Worker(k); B = w.B; M0 = M4(np.array([.13, y, .0]), rot(UP, -math.pi / 2)); dz = 1.06 - B.H
        for t, f, R in zip(T, fr, root_m):
            B.M = R @ M0; B.rig.matrix_world = C7.Matrix(B.M.tolist()); hx = B.h['thigh_l'][0]; feet = [((.12, -.80, .50), 0, 4), ((-.12, -.78, .50), 0, -4)]; H = [('grip', (.17, -.47, 1.40), (-.3, .1, 1)), ('grip', (-.17, -.47, 1.40), (.3, .1, 1))] if k == 'a' else [('hang', (.13, -.38, 1.17), (-.1, -1, -.15), (-1, 0, .2)), ('hang', (-.13, -.38, 1.17), (.1, -1, -.15), (1, 0, .2))]
            B.pose(hip=(0, 0, dz), hrot=(-8, 0, 0), bend=(6, 0, 0), look=(2, {'a': -34, 'b': -30}[k] * ss(t, 1.2, 1.8), 0), feet=feet, hands=H, elbows=[np.array([.6, .1, -1]), np.array([-.6, .1, -1])]); B.key(f)

def build(shot, crew=True):
    global shot_; shot_ = shot; az, el = map(math.radians, SUNS[shot]); mats.SUN = (math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el)); mats.FOGK = {1: 1.}.get(shot, .55); g = np.random.default_rng(70 + shot); T = [i / FPS for i in range(-1, int(round(SHOTS[shot][1] * FPS)) + 2)]
    sc = world.reset(shot, (), 8.); g0 = Y.ground; Y.ground = (lambda x, y: g0(x, y) - 1.0 * np.clip(1.5 - np.sqrt((np.asarray(x, float) - DIG[0]) ** 2 / 1.9 + (np.asarray(y, float) - DIG[1] + .1) ** 2 / 1.25), 0, 1)) if shot == 3 else g0; yard(shot, g); Y.ground = g0; fr, D = squirrel(shot, T, sc); clear = lambda x, y: True
    if shot == 1: Y.grass(3, 28, 17, 60, g, lambda x, y: g.random() < .45, .66); litter(7600, (-14, 20, -2, 58), g); litter(5200, (-60, 43, 0, 170), g, lambda x, y: not (-14 < x < 20 and y < 58)); drift(26, T, fr, g, ((-16, 16), (14, 66), (2, 26)), near=D, far=8.)
    if shot == 2: drift(110, T, fr, g, ((-24, 16), (50, 84), (6, 70)), near=D)
    if shot == 3:
        bare = lambda x, y: (x - DIG[0]) ** 2 / 2.6 + (y - DIG[1] + .75) ** 2 / 3.6 > 1; Y.grass(DIG[0], DIG[1], 9, 26, g, lambda x, y: not bare(x, y), .6); litter(2600, (-11, 14, 44, 64), g, bare); q = []; th = np.arange(0, 1, .05); xs, ys = np.meshgrid(np.arange(-2.6, 2.61, .04), np.arange(-2.2, 2.21, .04), indexing='ij'); r = np.sqrt(xs ** 2 / 1.9 + ys ** 2 / 1.25); X_, Y_ = DIG[0] + xs, DIG[1] - .1 + ys; put(mesh('hole', np.stack([X_, Y_, ground(X_, Y_) + .12 - .62 * np.clip(1.15 - r, 0, 1) ** .8 + .09 * geo.fbm(xs * 3, ys * 3, 0, 4)], -1).reshape(-1, 3), geo.grid_faces(*xs.shape), 'earth'))
        for i in range(170):                                             # the pile over the hole, thrown back scratch by scratch
            a, rr = g.uniform(0, 6.28), math.sqrt(g.random()); p = np.array([DIG[0] + 1.35 * rr * math.cos(a), DIG[1] - .1 + 1.1 * rr * math.sin(a), 0]); lay_ = i / 170; p[2] = gz(*p[:2]) + .05 + .75 * lay_; j = min(len(SC) - 1, int((1 - lay_) * len(SC) * .98)); t0, side = SC[j]; t0 += .05 + g.uniform(-.02, .10); v = np.array([side * g.uniform(3.5, 9.), g.uniform(-5., 1.5), g.uniform(3, 7.5)]); ax = norm(g.normal(size=3)); w = g.uniform(5, 14); R0 = leafR(g); s_ = g.uniform(.65, 1.0)
            keyed(put(LIB['leaf'][g.integers(16)]), fr, [M4(p + (lambda u: v * (1 - math.exp(-2.2 * u)) / 2.2 - UP * 9 * u * u)(max(0, t - t0)), rot(ax, w * max(0, t - t0)) @ R0) @ np.diag([s_] * 3 + [1]) for t in T])
    if shot in (4, 5):
        c = VIEW[shot](1.)[0].p; Y.grass(c[0] + 6, c[1] - 5, 12, 62, g, lambda x, y: g.random() < .45, .66); litter(6200, (-6, 30, 20, 56), g); litter(9000, (-20, 43, -60, 70), g, lambda x, y: not (-6 < x < 30 and 22 < y < 56)); litter(260, (44, 76, -80, 90), g, lift=-.2)
        _, m = lorry(g, T, fr, truck_at if shot == 4 else (lambda t: PARK)); drift(10, T, fr, g, ((5, 45), (5, 50), (6, 24)), near=D, far=9.); crew and (cab(T, fr, m, g) if shot == 4 else crew_walk(T, fr, g))
    if shot == 6:
        A0 = u2(C6) + F6 * 38 + R6 * 5.5; da = norm(-R6 * .93 - F6 * .36); full = lambda x, y: (np.array([x, y, 0]) - A0) @ da > 13; Y.grass(C6[0] + 14, C6[1] - 14, 26, 95, g, None, .8); litter(5000, (-6, 43, 30, 130), g, lambda x, y: full(x, y) and (np.array([x, y, 0]) - A0) @ da > 40); litter(150, (-4, 43, -60, 70), g, lambda x, y: not full(x, y)); lorry(g, T, fr, lambda t: PARK, .25); crew and crew_work(T, fr, g)
    if shot == 7: Y.grass(AC[0] + 4, AC[1] - 3, 15, 80, g, None, .62); litter(26, (-4, 43, -70, 60), g, lambda x, y: hyp(x - AC[0], y - AC[1]) > 7); lorry(g, T, fr, lambda t: PARK, .42); drift(3, T, fr, g, ((8, 40), (5, 45), (8, 20)), near=D); crew and crew_done(T, fr, g)
    sc.frame_end = fr[-1]; return sc
