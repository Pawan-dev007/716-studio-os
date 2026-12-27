"""The shots of "Who took the ground?". Everything is seen from the squirrel's eyes. build(shot) returns a scene with every frame keyed."""
import os, sys, math, bpy, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); SN = '/tmp/claude-0/s/371896340450/scratchpad/sn/w_%s.blend'
import snowyard as N
from snowyard import ST, H, hz, TREE, RT, LAMP, UP, Y, norm, rot, basis, noise, fbm, put, mesh, light, chunks
import mats, geo, world, hero, crewpose as C7, tools716 as W7
from world import LIB, MAT, lay
from shots import Cam, keyed, M4, ss, lerp, wob, bound, gait as paws_gait
from mathutils import Matrix
FPS = 24
SHOTS = {1: (0., 5.4), 2: (5.4, 4.6), 3: (10., 1.4), 4: (11.4, 2.4), 5: (13.8, 2.8), 6: (16.6, 6.4), 7: (23., 6.4), 8: (29.4, 4.), 9: (33.4, 1.8), 10: (35.2, 6.8), 11: (42., 4.4), 12: (46.4, 2.6), 13: (49., 3.6), 14: (52.6, 4.4)}
AIRS = {**{k: 'dawn' for k in range(1, 9)}, 9: 'late', 10: 'late', 11: 'sun', 12: 'sun', 13: 'sun', 14: 'sun'}; SUNP = {'dawn': (189, 1, .0), 'late': (189, 3, .25), 'sun': (189, 8, 3.4)}
EXPO = {**{k: 2.0 for k in range(1, 9)}, 4: .6, 9: 1.4, 10: 1.35, 11: .60, 12: 1.6, 13: .35, 14: .9}; IRIS = {1: 2., 2: 2.4, 3: 2., 4: 1.6, 5: 2.4, 6: 2., 7: 2.8, 8: 4., 9: 2.4, 10: 3.5, 11: 2., 12: .9, 13: 2., 14: 1.6}
v3 = lambda a, z=0.: np.array([a[0], a[1], z], float); T0 = v3(TREE); F1 = norm(np.array([43., -140., 0.])); R1 = np.array([F1[1], -F1[0], 0.]); HZ = 34.; rt = lambda f: np.array([f[1], -f[0], 0.])
def top(x, y):
    k = ST['holes']; ST['holes'] = []; z = hz(x, y); ST['holes'] = k; return z
def C(d, z=0.): return T0 + F1 * d + UP * (HZ + z)
def S(d): p = T0 + F1 * d; p[2] = top(p[0], p[1]); return p
jig = lambda t, k, a=1., f=1.4: np.array([wob(t, k, f), wob(t, k + 3, f), wob(t, k + 6, f)]) * a
pulse = lambda t, a, w=.07: math.exp(-((t - a) / w) ** 2)

# ---------------------------------------------------------------- where the squirrel is: camera, paws, acorn
HITS = (1.45, 2.2, 2.95); OUT = 2.95
def s1(t):
    k = ss(t, 3.15, 4.4); hit = sum(pulse(t, a, .09) for a in HITS); up_ = ss(t, .5, 1.1); p = C(1.0 + .35 * hit + 3.75 * k, -.35 + .25 * up_ + .35 * k); f = norm(F1 + UP * (-.30 + .30 * up_ - .10 * k - .05 * math.sin(k * 3.14))) + jig(t, 1, .02 + .02 * k); f = f + R1 * .16 * math.sin(max(0, t - 4.3) * 2.2); c = Cam(p, f, roll=.10 * (1 - up_) + .03 * wob(t, 4, 1.2), lens=22, focus=float(lerp(2.7, 60., ss(t, 3.0, 3.5)))); H_ = []
    for s in (-1, 1):
        push = sum(ss(t, a - .22, a) - ss(t, a + .05, a + .30) for a in HITS); a = c.at(s * .46, -.62, 1.55); b = C(3.55, .05) + R1 * s * .42 + UP * .1; q = lerp(a, b, push * .95) - UP * 1.0 * (1 - up_); d = norm(F1 + UP * (.25 + .5 * push) - R1 * s * .1); n = norm(UP - F1 * (.2 + .9 * push)); e = ss(t, 3.4, 4.3); q = lerp(q, C(5.0, -1.02) + R1 * s * .44, e); H_.append((q, norm(lerp(d, F1 - UP * .15, e)), norm(lerp(n, UP, e))))
    return c, H_, None
def s2(t): lean = ss(t, .2, 1.4); squat = ss(t, 3.0, 3.6); wig = math.sin(t * 15) * ss(t, 3.3, 3.5) * (1 - ss(t, 4.2, 4.5)); p = C(3.1 + 1.0 * lean - .5 * squat, .05 - .28 * squat) + R1 * .07 * wig; f = norm(LAMP_T - p) + UP * (-.10 + .10 * lean) + jig(t, 1, .012); return Cam(p, f, roll=.05 * wig + .03 * wob(t, 4, .8), lens=float(lerp(23, 38, ss(t, .3, 3.4))), focus=70.), [(C(4.86 + .08 * s, -.98) + R1 * s * .42, norm(F1 - R1 * s * .1 - UP * .12), UP) for s in (-1, 1)], None
LAMP_T = v3(LAMP, 17.); D0, D1 = 10., 16.
def s3(t):
    u = min(1., max(0., (t - .22) / 1.0)); a, b = C(4.3, -.15), S(D0) + UP * .1; w = u * u * .55 + u * .45; p = lerp(a, b, u); p[2] = a[2] + 3.2 * u - (a[2] + 3.2 - b[2]) * u * u; f = norm(lerp(F1 + UP * .02, F1 * .75 - UP * 1., ss(u, .25, .95))); c = Cam(p, f + jig(t, 1, .03, 4), up=UP if u < .9 else UP, roll=.14 * math.sin(u * 5), lens=20, focus=20.); fly = ss(t, .2, .5); return c, [tuple(lerp(x, y, fly) for x, y in zip((c.at(s * .42, -.9, .9), norm(F1 - UP * .1), UP), (c.at(s * (.55 + .16 * math.sin(t * 9 + s)), -.55, 1.7), norm(c.f + c.u * .25 + c.r * s * .22), c.u))) for s in (-1, 1)], None
def s4(t): k = 1 - math.exp(-5 * t); p = np.array([0, 0, .9 * (1 - k)]) + jig(t, 2, .05); lk = ss(t, 1.0, 1.75); f = norm(lerp([0, 1, -.55], [.12, .62, .95], lk)); c = Cam(p, f + jig(t, 1, .03), up=(0, -.3 * lk, 1), roll=.30 * (1 - k) + .08 * wob(t, 4, .8), lens=21, focus=1.9); return c, [(c.at(s * (.52 + .10 * math.sin(t * 1.7 + s)), -.62 + .10 * math.sin(t * 2.2 + 2 * s) + .15 * lk, 1.55), norm(c.f + c.u * (.3 + .2 * math.sin(t * 2 + s)) + c.r * s * .25), c.u) for s in (-1, 1)], None
def s5(t): b = S(D0); k = ss(t, .12, .48); z = lerp(-2.0, 1.15, k) + .5 * math.sin(math.pi * ss(t, .3, .85)) - .25 * ss(t, .9, 1.6); f = norm(LAMP_T - b - UP * 1.5) + UP * (.55 * (1 - k) + .04); sh = ss(t, .95, 1.05) * (1 - ss(t, 1.35, 1.5)); f = f + R1 * .10 * math.sin(t * 46) * sh + jig(t, 1, .02) - UP * .10 * ss(t, 1.9, 2.5); return Cam(b + UP * z, f, roll=.16 * math.sin(t * 46 + .8) * sh + .04 * wob(t, 4, .8), lens=22, focus=float(lerp(3, 50, ss(t, .5, 1.)))), None, None
HOPS = [(.30, .95), (1.45, 2.12), (2.65, 3.35)]
def s6(t):
    d = D0; z = .75; crouch = 0
    for i, (a, b) in enumerate(HOPS):
        u = min(1., max(0., (t - a) / (b - a))); d += 2. * u; z += (3.0 - .35 * i) * u * (1 - u) * 1.55 - .9 * pulse(t, b + .10, .12) - .25 * pulse(t, a - .08, .10)
    tired = ss(t, 3.4, 3.9); turn = ss(t, 4.25, 5.0); p = S(d) + UP * (z + .10 * tired * math.sin(t * 6.5)); yaw = -math.pi * .985 * turn; fl = rot(UP, yaw) @ F1; pit = -.06 - .20 * tired * (1 - turn) + .10 * turn + .42 * ss(t, 5.3, 6.2) + .22 * sum(math.cos(math.pi * min(1, max(0, (t - a) / (b - a)))) * (a < t < b) for a, b in HOPS) * 1.; p = p - F1 * .4 * turn; c = Cam(p, norm(fl + UP * pit) + jig(t, 1, .016), roll=.12 * math.sin(math.pi * turn) + .04 * wob(t, 4, .8), lens=21, focus=float(lerp(12, 11, turn))); H_ = []
    for s in (-1, 1):
        air = max(math.sin(math.pi * min(1, max(0, (t - a) / (b - a)))) for a, b in HOPS); g = c.at(s * .44, -.85 + .05 * math.sin(t * 6.5), 1.35) if turn < .02 else c.at(s * .44, -.85 - 1.2 * turn, 1.35); H_.append((lerp(g, c.at(s * .5, -.62, 1.65), air), norm(c.f + UP * (.25 * air) - c.r * s * .08), norm(UP + c.u)))
    return c, H_, None
P7 = np.array([-.3, 44.7, 0]); HOME = np.array([29., 137.5, 0])
def s7(t): p = v3(P7, top(*P7[:2]) + 1.9); a = HOME + UP * (Y.ground(*HOME[:2]) + 11.) + np.array([3.5, 0, 0]); tilt = ss(t, 4.9, 5.3) * (1 - ss(t, 6.2, 6.4)); return Cam(p, norm(a - p) + jig(t, 1, .0035), roll=.16 * tilt + .01 * wob(t, 4, .7), lens=float(lerp(82, 108, ss(t, 3.6, 5.0))), focus=float(np.linalg.norm(a - p))), None, None
def truck8(t):
    """Along the street towards -x, right turn up the drive. Returns the place and the heading."""
    s = 24. + 36. * t - 2.2 * t * t; R = 46.; a0 = 26.; L = R * math.pi / 2; x, y = LANE + R, -164.
    if s < a0: return np.array([x + a0 - s, y, 0]), math.pi
    if s < a0 + L: a = (s - a0) / R; return np.array([x - R * math.sin(a), y + R * (1 - math.cos(a)), 0]), math.pi - a
    return np.array([LANE, y + R + s - a0 - L, 0]), math.pi / 2
LANE = 58.
def s8(t): p = v3((1., 46.), top(1., 46.) + 2.3); T = truck8(t)[0]; k = ss(t, .35, 1.15); a = lerp(v3((40, -80), 10), T + [0, 14, 9], k); up_ = ss(t, 3.45, 3.95); rum = .006 * ss(t, 0, .4) * (1 + 1.5 * ss(t, 1.5, 3.4)); f = norm(a - p) + UP * .03 + np.array([noise(t * 31, 1.), noise(t * 31, 5.), noise(t * 31, 9.)]) * rum + jig(t, 1, .010); f = norm(lerp(f, norm(T0 - p) + UP * .5, up_)); return Cam(p, f, roll=.03 * wob(t, 4, .8) + .25 * math.sin(math.pi * up_), lens=float(lerp(lerp(30, 58, k), lerp(66, 24, up_), ss(t, 1.2, 3.4))), focus=float(max(20, np.linalg.norm(a - p)))), None, None
A9 = norm(np.array([.80, -.60, 0.])); B9 = np.array([-A9[1], A9[0], 0.])
def s9(t):
    z = 6. + 31. * (t / 1.8) ** .92; up, tl = bound(t * 1.3); sw = .9 * math.sin(t * 3.4); gzz = float(Y.ground(*TREE)); R = RT * (1 - .0035 * z) + .5; d = norm(A9 + B9 * sw / 4.6); p = T0 + d * (R + 1.05 + .14 * up) + UP * (z + gzz); f = UP - d * (.20 + .03 * tl) + B9 * .12 * math.cos(t * 3.4) + jig(t, 2, .03, 8); c = Cam(p, f, up=d, roll=.07 * math.sin(t * 6), lens=19, focus=9.)
    def path(k): return T0 + d * (R + .02) + UP * (z + gzz + k), d, UP
    return c, [paws_gait(t * 1.35 + (.17 if s > 0 else 0), s, path, 1.7, .3, .36, .36) for s in (-1, 1)], None
E10 = np.array([1.5, 71., 37.2]); L10 = norm(np.array([.51, .86, .03]))
def truck10(t): return np.array([LANE, -38. + 25. * t - .55 * t * t, 0]), math.pi / 2
def s10(t):
    T = truck10(t)[0] + [0, 6, 6]; w = np.array([20., 140., 3.]); k = ss(t, 4.15, 5.1); T = lerp(T, np.array([LANE, -16., 0.]), ss(t, 1.7, 2.8)); p = E10 + UP * .06 * math.sin(t * 2.6) + L10 * .5 * ss(t, .2, 1.); a = lerp(T, w, k); f = norm(a - p); f = norm(lerp(f, norm(f + UP * .10), k)) + jig(t, 1, .012); return Cam(p, f, roll=.03 * wob(t, 4, .7) + .05 * math.sin(math.pi * k), lens=float(lerp(23, 31, ss(t, 4.3, 5.7))), focus=float(np.linalg.norm(a - p))), [(E10 + L10 * (1.5 + .12 * s) + np.array([L10[1], -L10[0], 0]) * s * .38 - UP * 1.05, norm(L10 + np.array([.3, 0, 0]) * s), UP) for s in (-1, 1)], None
def run11(t): return 92. - 33. * t - 1.2 * math.sin(t * 3)
def s11(t):
    y = run11(t); x = 60.5 + 1.8 * math.sin(t * 1.7 + .4) - 10. * ss(t, 3.2, 4.4); vx = (1.8 * 1.7 * math.cos(t * 1.7 + .4) - 10. / 1.2 * (3.3 < t < 4.3)) / 33; up, tl = bound(t * 1.05); d = norm(np.array([vx, -1, 0])); p = np.array([x, y, .12 + 1.30 + .24 * up]); lk = ss(t, .40, .95) * (1 - ss(t, 1.50, 1.90)); w = v3(WB, 16.5); f = norm(lerp(d + UP * (-.02 + .05 * tl), norm(w - p), lk * .80)) + jig(t, 1, .022, 5); c = Cam(p, f, roll=.05 * math.sin(t * 6.6) + .03 * wob(t, 4, 2), lens=20, focus=float(lerp(16, 25, lk)))
    def path(k): return np.array([x, y, .13]) + d * k, UP, d
    return c, [paws_gait(t * 1.05, s, path, 2.7, .7, .38, .6) for s in (-1, 1)], None
WB = np.array([53.5, 26.]); WC = np.array([70.5, -4.])
F12 = norm(np.array([-1., -.42, 0.])); R12 = rt(F12); DIG = np.array([42.0, -77.6]); SC = [(.18 + .20 * i, -1 if i % 2 else 1) for i in range(8)]
def s12(t):
    b = v3(DIG) - F12 * 2.5; b[2] = .15; j = sum(pulse(t, a) for a, _ in SC); k = ss(t, 1.0, 1.9); p = b + F12 * (.75 * k + .05 * j) + UP * (1.55 - .1 * k - .06 * j); f = norm(lerp(F12 + UP * .06, F12 - UP * .62, ss(t, .1, 1.7))) + jig(t, 1, .03) + R12 * .16 * (ss(t, 2.0, 2.15) - ss(t, 2.3, 2.45)); c = Cam(p, f, roll=.05 * wob(t, 3, .8) + .10 * (ss(t, 2.0, 2.2) - ss(t, 2.35, 2.5)), lens=23, focus=2.3); H_ = []
    for s in (-1, 1):
        q = b + F12 * (1.55 + .5 * k) + R12 * s * .42 + UP * (.95 - .55 * k); d = norm(F12 - UP * .3 - R12 * s * .1)
        for a, w in SC:
            if w == s and a - .16 <= t <= a + .20: u = (t - a + .16) / .36; q = q + F12 * .5 * math.sin(math.pi * u) * (1 if u < .5 else .4) + UP * (.34 * math.sin(math.pi * min(1, u / .5)) - .3 * (u > .5) * math.sin(math.pi * u)); d = norm(d - UP * .5 * math.sin(math.pi * u))
        H_.append((q, d, UP))
    return c, H_, None
P13 = np.array([85., -92., 0]); F13 = norm(np.array([math.sin(math.radians(191)), math.cos(math.radians(191)), 0])); R13 = rt(F13)
def s13(t):
    p = v3(P13, top(*P13[:2]) + 1.75); L = ss(t, .15, 1.0); f = norm(lerp(F13 - UP * .42, F13 + UP * .035, ss(t, .1, .95))) + jig(t, 1, .012); fo = lerp(1.55, 60., ss(t, 2.15, 2.5)); c = Cam(p, f, roll=.03 * wob(t, 3, .8), lens=24, focus=float(fo)); pos = c.at(.02 * wob(t, 6, 2), lerp(-.72, -.20, L) + .012 * math.sin(t * 2.4), 1.55); tip = norm(c.u + c.f * .1); r, uu, _ = geo.frame(tip, c.f); RA = np.stack([-r, uu, tip], 1); RA = rot(tip, .5 * L + .15 * math.sin(t * 1.3)) @ RA
    return c, [(pos + c.r * s * .42 + c.u * .05 - c.f * .10, norm(-c.r * s * .8 + c.f * .42 + c.u * .22), norm(c.u * .85 + c.r * s * .5 - c.f * .1)) for s in (-1, 1)], (pos, RA)
GA = norm(np.array([math.sin(math.radians(11)), math.cos(math.radians(11)), 0])); GP = np.array([104., -66., 0]); CG = GP - GA * 3.9
def car14(t): return np.array([66. - 30. * t - 11. * t * t, -156., -.55])
def s14(t): k = ss(t, 1.75, 2.3); k2 = ss(t, 1.6, 2.4); q = lerp(P13, CG, k2); p = v3(q, float(lerp(top(*q[:2]) + 1.8, top(*GP[:2]) + .80, ss(t, 2.0, 2.4))) + 2.6 * math.sin(math.pi * k2)); a = lerp(car14(t) + [6, 0, 9], GP + UP * (top(*GP[:2]) + .35), 0); f1 = norm(car14(t) + [4, 0, 8] - p); f2 = norm(GP + UP * (top(*GP[:2]) + .55) - p); ang = math.atan2(f1[0] * f2[1] - f1[1] * f2[0], f1 @ f2); f = rot(UP, ang * k) @ f1; f = norm(f * [1, 1, 0]) + UP * lerp(f1[2], f2[2], k) + jig(t, 1, .010); return Cam(p, f, roll=.10 * math.sin(math.pi * k) + .02 * wob(t, 4, .7), lens=float(lerp(26, 40, k)), focus=float(lerp(80, 3.8, k))), None, None
VIEW = {1: s1, 2: s2, 3: s3, 4: s4, 5: s5, 6: s6, 7: s7, 8: s8, 9: s9, 10: s10, 11: s11, 12: s12, 13: s13, 14: s14}
def squirrel(shot, T, sc):
    fr = [round(t * FPS) for t in T]; D = [VIEW[shot](max(0., t)) for t in T]; cd = bpy.data.cameras.new('cam'); cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); sc.camera = cam; cd.sensor_width = 36; cd.clip_start, cd.clip_end = .02, 4000; keyed(cam, fr, [M4(c.p, c.mat()) for c, _, _ in D]); cd.dof.use_dof = True; cd.dof.aperture_blades = 7; cd.dof.aperture_fstop = IRIS[shot]
    for f, (c, _, _) in zip(fr, D): cd.lens = c.lens; cd.keyframe_insert('lens', frame=f); cd.dof.focus_distance = float(c.focus); cd.dof.keyframe_insert('focus_distance', frame=f)
    if D[0][1]:
        grip = shot == 13
        for i, s in enumerate((-1, 1)):
            h, f = hero.group(hero.paw(s, grip), 'hand'), hero.group(hero.forearm(s), 'arm'); mh, mf = [], []
            for t, (c, Q, _) in zip(T, D): p, d, n = Q[i]; mh.append(M4(p, basis(norm(d), 0, norm(n)))); sh = E10 + np.array([L10[1], -L10[0], 0]) * s * .45 - L10 * 1.0 - UP * 1.5 if shot == 10 else c.at(s * .50, -1.35, .15) if shot in (1, 12) else c.at(s * .85, -1.5, .5) if shot == 13 else c.at(s * .55, -1.05, -.2); mf.append(M4(p, basis(norm(p - sh), 0, norm(n))))
            z = .92 if grip else 1.1; keyed(h, fr, [m @ np.diag([z] * 3 + [1]) for m in mh]); keyed(f, fr, [m @ np.diag([z, 1.05, z, 1]) for m in mf])
    if D[0][2] is not None: keyed(hero.group(hero.acorn(), 'acorn'), fr, [M4(*x[2]) @ np.diag([1.15] * 3 + [1]) for x in D])
    return fr, D

# ---------------------------------------------------------------- snow that flies
def spray(T, fr, g, n, src, t0, vel, size=(.05, .22), grav=30., drag=1.6, floor=None, lib=None, hide=False):
    """n lumps leave src(i) at t0(i) with speed vel(i), slow down in the air and stay where they land."""
    lib = lib or chunks(6)
    for i in range(n):
        p, a, v = np.asarray(src(i), float), t0(i), np.asarray(vel(i), float); s = size[0] + (size[1] - size[0]) * g.random() ** 2.2; ax = norm(g.normal(size=3)); w = g.uniform(3, 14); R0 = basis(norm(g.normal(size=3))); ms = []; stop = None
        for t in T:
            u = max(0., t - a); q = p + v * (1 - math.exp(-drag * u)) / drag - UP * grav * (u / drag - (1 - math.exp(-drag * u)) / drag ** 2); th = w * u
            if floor is not None and u > 0:
                if stop is None and q[2] < floor(q): stop = (np.array([q[0], q[1], floor(q)]), th)
                if stop: q, th = stop
            ms.append(M4(q, rot(ax, th) @ R0) @ np.diag([s if t >= a - .001 else 1e-4] * 3 + [1]))
        o = put(lib[i % len(lib)]); keyed(o, fr, ms)
        if hide: hidden(o, fr, [t >= a for t in T])
def hidden(o, fr, on):
    """on(k) says if the object is drawn in key k."""
    last = None
    for f, k in zip(fr, on):
        if k != last: o.hide_render = not k; o.keyframe_insert('hide_render', frame=f); last = k
    for a in ([o.animation_data.action] if o.animation_data else []):
        for l in a.layers:
            for st in l.strips:
                for b in st.channelbags:
                    for c in b.fcurves:
                        if c.data_path == 'hide_render': [setattr(q, 'interpolation', 'CONSTANT') for q in c.keyframe_points]
def hollow(inside=False):
    """The hole in the oak. From outside: a dark opening with a rolled lip. From inside: the whole room."""
    def disp(a, s_, r): return r * (.13 * noise(np.cos(a) * 1.3, np.sin(a) * 1.3, s_ * .55) + .05 * noise(np.cos(a) * 5, np.sin(a) * 5, s_ * .9)) + .03 * noise(np.cos(a) * 14, np.sin(a) * 14, s_ * 1.4)
    if inside: q = geo.tube([C(d) for d in (-2.2, -2.1, -1., 0, 1., 2., 2.8, 3.4, 3.9, 4.4, 4.75, 4.95)], [.1, 1.5, 1.95, 2.05, 1.95, 1.75, 1.5, 1.30, 1.18, 1.16, 1.28, 1.55], 120, disp); put(mesh('hollow', q[0], q[1], 'rotwood', q[2])); g = np.random.default_rng(3); [put(LIB['leaf'][g.integers(16)], C(g.uniform(-1.4, 3.0)) + R1 * (x := g.uniform(-1.3, 1.3)) - UP * (math.sqrt(max(.2, 1.72 ** 2 - x * x)) - .12), lay(norm(UP + g.normal(0, .22, 3)), g.uniform(0, 6.3)), g.uniform(.45, .7)) for _ in range(260)]
    else:
        d0 = RT * (1 - .0035 * HZ); q = geo.tube([C(d0 + a) for a in (-.6, .0, .28, .42, .44)], [2.0, 1.95, 1.75, 1.45, 1.2], 90, disp); put(mesh('lip', q[0], q[1], 'bark', q[2])); q = geo.tube([C(d0 + a) for a in (.40, .41)], [1.4, .01], 40, disp); put(mesh('dark', q[0], q[1], 'black', q[2]))

# ---------------------------------------------------------------- people
def shovel():
    """Origin at the top grip, the shaft runs down -z. The scoop carries its load on the +y side."""
    A = [W7.tb([(0, 0, -.10), (0, 0, -.12), (0, 0, -1.14)], [.012, .0155, .0155], 'wood', 14), W7.tb([(-.062, 0, 0), (.062, 0, 0)], .0155, 'black', 14)] + [W7.tb([(s * .060, 0, 0), (s * .050, 0, -.06), (0, 0, -.13)], .010, 'black', 10) for s in (-1, 1)]; nx, ny = 26, 16; u, v = np.meshgrid(np.linspace(-1, 1, nx), np.linspace(0, 1, ny), indexing='ij')
    x = u * .235 * (.88 + .12 * v); y = .02 + .20 * v ** 1.1 + .050 * np.abs(u) ** 6 * (1 - .4 * v) + .05 * (1 - v) ** 6; z = -1.08 - .355 * v; o = put(mesh('scoop', np.stack([x, y, z], -1).reshape(-1, 3), geo.grid_faces(nx, ny), 'scoop')); q = o.modifiers.new('s', 'SOLIDIFY'); q.thickness = .006; A.append(o); A.append(W7.tb([(0, .0, -1.02), (0, .012, -1.12), (0, .05, -1.20)], [.022, .030, .012], 'scoop', 14))
    a, b = np.meshgrid(np.linspace(-1, 1, 24), np.linspace(0, 1, 18), indexing='ij'); hh = (1 - np.abs(a) ** 3) * np.sin(np.pi * np.clip(b * .95 + .03, 0, 1)) ** .6; ld = put(mesh('load', np.stack([a * .21, .035 + .20 * b ** 1.1 + .13 * hh * (1 + .5 * noise(a * 2.4, b * 2.4, 3.)), -1.10 - .33 * b - .05 * hh], -1).reshape(-1, 3), geo.grid_faces(24, 18), 'snow')); A.append(ld); return W7.group('shovel', A), ld
class Folk:
    def __init__(s, k, tool=True):
        s.B = C7.Body(SN % k, k); s.K = {}; s.on = []; s.tool = tool
        for o in s.B.obs: o.animation_data_clear() if o.type != 'ARMATURE' else None
        if tool: s.shovel, s.ld = shovel()
    def log(s, n, m): s.K.setdefault(n, []).append(m)
    def done(s, fr):
        [keyed(getattr(s, n), fr, ms) for n, ms in s.K.items()]
        if s.tool: hidden(s.ld, fr, s.on or [False] * len(fr))
    def place(s, p, d, z=None): s.B.place(p[0], p[1], (float(Y.ground(p[0], p[1])) if z is None else z) + .15, math.atan2(d[0], -d[1]))
    def hold(s, head, grip, load=False, side=0.):
        """Shovel from the top grip to the heel of the scoop, both hands on it."""
        ax = norm(np.asarray(grip, float) - head); up_ = norm(UP + np.array([side, 0, 0])); n = norm(up_ - ax * (up_ @ ax)); m = np.eye(4); m[:3, :3] = np.stack([np.cross(n, ax), n, ax], 1); m[:3, 3] = grip; s.log('shovel', s.B.M @ m); s.on.append(bool(load)); return [('grip', grip - ax * BL[5], ax), ('grip', np.asarray(grip, float), norm(np.array([.9, .15, .1])))], n, m
def feet(B, w=.13, f=.10, yaw=12): z, y = B.h['ball_l'][2], B.h['ball_l'][1]; return [((w, y - f, z), 0, yaw), ((-w, y + f, z), 0, -yaw)]
EL = [np.array([.75, .35, -.5]), np.array([-.9, .5, -.2])]
BL = [44, 8, 17, .17, .14, .30]
def scoop(w, u, base=.0, look=(14, 0, 0), big=1.):
    """One shovelful, u from 0 to 1: push in, lift, turn, throw, back. Returns where the load leaves."""
    B = w.B; e = lambda a, b: ss(u, a, b); push = e(.0, .24); lift = e(.26, .46); turn = e(.42, .62); back = e(.70, .98); tn = turn - back; lf = lift - back; y = -.70 - .34 * (push - back) + .22 * lf; z = base + .05 + .52 * lf * big; x = .04 + .42 * tn; head = np.array([x, y + .28 * tn, z + .10 * tn]); grip = np.array([-.12 - .02 * tn, -.24 - .08 * (push - back) + .02 * lf, B.H + .08 + .05 * lf - .10 * (push - back)]); L = np.linalg.norm(grip - head); head = grip + (head - grip) / L * 1.10
    H_, n, m = w.hold(head, grip, .22 < u < .60, .55 * ss(u, .56, .66) - .55 * ss(u, .72, .85)); ln = BL[0] + BL[1] * (push - back) - BL[2] * lf; B.pose(hip=(.03 * tn, BL[4] + .02 * push, -BL[3] - .04 * (push - back) + .05 * lf), hrot=(ln * .45, 0, 10 * tn), bend=(ln, 0, 26 * tn), look=(look[0], look[1], look[2]), feet=feet(B, .15, .16, 14), hands=H_, elbows=EL); return B.w(head + np.array([0, -.1, .1]))
def stand_with(w, t, look=(4, 0, 0), slump=0., wave=0., twist=0.):
    """Upright, the shovel planted at the side, one hand on the grip."""
    B = w.B; br = math.sin(t * 2.0); g = np.array([-.33, -.26, 1.17 - .02 * slump]); w.hold(g - [0.01, .06, 1.10], g, False); l, el = C7.swing(B, 'l', 1.3)
    if wave: sh = B.h['upperarm_l']; wv = math.sin(t * 9) * wave; l = ('hang', lerp(l[1], (sh[0] + .24 + .05 * wv, -.20, sh[2] + .20), wave), lerp(l[2], (.22 * wv, -.05, 1), wave), lerp(l[3], (-1., -.1, .1), wave)); el = lerp(el, (.8, .1, -1.), wave)
    B.pose(hip=(-.02, 0, -.012 - .012 * slump), hrot=(1, -1, twist * .3), bend=(2 + 9 * slump + .5 * br, 1, twist * .7), look=look, feet=feet(B, .13, .03, 12), hands=[l, ('grip', g, norm(np.array([.95, -.1, .1])))], elbows=[el, np.array([-1., .5, -.5])], shoulders=[(-5 * slump, 6 * slump)] * 2 if slump else None)
def homeowner(T, fr, g):
    w = Folk('h'); B = w.B; d = norm(np.array([.05, -1., 0])); rel = []
    for t, f in zip(T, fr):
        w.place(HOME, d)
        if t < 2.35: q = scoop(w, .10 + t / 2.35 * .66, .30, (12, 0, 0)); rel.append(q)
        else:
            k = ss(t, 2.35, 2.75); sl = ss(t, 3.35, 4.0); yaw = 38 * (ss(t, 2.6, 3.1) - ss(t, 4.25, 4.65)) - 24 * ss(t, 4.25, 4.65); stand_with(w, t, (4 + 4 * sl, yaw, 6 * ss(t, 5.0, 5.4)), .9 * sl, 0, yaw * .30)
        B.key(f)
    w.done(fr); i = next(j for j, t in enumerate(T) if .10 + t / 2.35 * .66 > .60); p = rel[i]; spray(T, fr, g, 26, lambda i: p + g.normal(0, .7, 3), lambda i: T[0] + (i % 26) * 0 + 1.80 + g.uniform(0, .10), lambda i: (g.uniform(3, 9), g.uniform(-5, 2), g.uniform(3, 9)), (.10, .8), floor=lambda q: hz(q[0], q[1]) + .05)
def crew10(T, fr, g):
    for k, p, d, ph, per in (('c', (26., 134.5), (.96, .28), .15, 2.3), ('b', (3.5, 139.5), (.12, 1.), .55, 2.6)):
        w = Folk(k); d = norm(np.array([*d, 0.])); th = []
        for t, f in zip(T, fr): u = (t / per + ph) % 1.; w.place(p, d); q = scoop(w, u, .02); th.append((u, q)); w.B.key(f)
        w.done(fr)
        for i in range(1, len(T)):
            if th[i][0] >= .60 > th[i - 1][0]: q = th[i][1]; s_ = w.B.M[:3, :3] @ np.array([1., -.2, .8]) / 10; t0 = T[i]; spray(T, fr, g, 34, lambda i: q + g.normal(0, .8, 3), lambda i: t0 + g.uniform(0, .12), lambda i: s_ * g.uniform(8, 16) + g.normal(0, 2.4, 3), (.10, .75), floor=lambda q: hz(q[0], q[1]) + .05)
def shaped(o):
    """Vertices with this person's own face and body shapes applied; the raw mesh is only the neutral template."""
    n = len(o.data.vertices); a = np.empty(n * 3, np.float32)
    if not o.data.shape_keys: o.data.vertices.foreach_get('co', a); return a.reshape(-1, 3).astype(float)
    K = o.data.shape_keys.key_blocks; K[0].data.foreach_get('co', a); B0 = a.astype(float); out = B0.copy()
    for k in K[1:]:
        if k.value and not k.mute: k.data.foreach_get('co', a); out += k.value * (a - B0)
    return out.reshape(-1, 3)
def smile(B, amt=1.):
    """Corners of the mouth up and out, cheeks lifted."""
    b = next(o for o in B.obs if o.name.startswith(B.who + '_body')); eye = next(o for o in B.obs if o.name.startswith(B.who + '_eyes')); V = shaped(b); E = np.array([v.co for v in eye.data.vertices]); ez, ey = E[:, 2].mean(), E[:, 1].min(); mz = ez - .068; D = np.zeros_like(V)
    for s in (-1, 1): q = np.exp(-(((V[:, 0] - s * .024) / .011) ** 2 + ((V[:, 2] - mz) / .010) ** 2 + ((V[:, 1] - ey) / .05) ** 2)); D += q[:, None] * np.array([s * .0055, .003, .0065]) * amt; q = np.exp(-(((V[:, 0] - s * .034) / .014) ** 2 + ((V[:, 2] - ez + .036) / .013) ** 2 + ((V[:, 1] - ey) / .05) ** 2)); D += q[:, None] * np.array([s * .001, -.003, .003]) * amt
    kb = b.data.shape_keys.key_blocks if b.data.shape_keys else None
    if kb is None: b.shape_key_add(name='Basis')
    k = b.shape_key_add(name='smile', from_mix=False); base = np.empty(len(V) * 3, np.float32); b.data.shape_keys.key_blocks[0].data.foreach_get('co', base); k.data.foreach_set('co', (base.reshape(-1, 3) + D).astype(np.float32).ravel()); k.value = 0.; return k
def crew11(T, fr, g):
    w = Folk('b'); B = w.B; k = smile(B, 1.15)
    mc = next(o for o in B.obs if o.name.startswith('b_body')).data.shape_keys.key_blocks['mouth-corner-puller']; mc0 = mc.value; mc.slider_max = 3; MC = 1.1
    # collar worn lower and open at the front, so the smile shows from the ground
    for o in bpy.data.objects:
        if '_collar' in o.name:
            a = np.array([v.co for v in o.data.vertices]); fr_ = np.clip(-a[:, 1] / np.abs(a[:, 1]).max(), 0, 1); a[:, 2] = a[:, 2] * .85 - .010 - .018 * fr_; o.data.vertices.foreach_set('co', a.astype('f').ravel()); o.data.update()
    for t, f in zip(T, fr):
        w.place(WB, norm(np.array([.25, 1., 0])), 0.); y = run11(max(0, t)); q = np.array([60.5, y, 1.]) - v3(WB, 16.); loc = B.M[:3, :3].T @ q; yaw = math.degrees(math.atan2(loc[0], -loc[1])); pit = math.degrees(math.atan2(-loc[2], math.hypot(loc[0], loc[1]))); a = ss(t, .25, .75); stand_with(w, t, (6 + a * (min(26, pit) - 6), a * max(-62, min(62, yaw)), 0), .25 * a, 0, a * max(-20, min(20, yaw * .3))); B.key(f); k.value = ss(t, .65, 1.05); k.keyframe_insert('value', frame=f); mc.value = mc0 + (MC - mc0) * k.value; mc.keyframe_insert('value', frame=f)
    w.done(fr); w = Folk('c')
    for t, f in zip(T, fr): w.place(WC, norm(np.array([.9, -.45, 0])), 0.); scoop(w, (t / 2.3 + .2) % 1., .02); w.B.key(f)
    w.done(fr)

# ---------------------------------------------------------------- the plow truck
def lorry(T, fr, at, g, beacon=1., down=True, roll=True, bow=True):
    TB = Y.TB
    with bpy.data.libraries.load(TB) as (a, b): b.objects = list(a.objects)
    new = [o for o in b.objects if o]; sc = bpy.context.scene; [sc.collection.objects.link(o) for o in new if o.name not in sc.collection.objects]; root = next(o for o in new if o.name.startswith('Truck716')); bl = next(o for o in new if o.name.startswith('blade7')); WH = [o for o in new if o.name.startswith('wheel7')]; bl.rotation_mode = 'XYZ'; bl.rotation_euler = (0, 0, -.42); bl.location.z = .03 if down else .30
    for o in new:
        if o.type == 'LIGHT':
            n = o.name.split('.')[0]
            if n == 'l': o.data.energy = 9000.
            elif n == 'dash7L': o.data.energy = 60.
            else: o.data.energy = 0.
    dist = 0.; m = []; P = []
    for i, t in enumerate(T):
        p, h = at(max(0., t)); m.append(M4(p + UP * .1, rot(UP, h - math.pi)) @ np.diag([10., 10., 10., 1])); dist += 0 if not P else np.linalg.norm(p - P[-1]); P.append(p)
        for w in WH: w.rotation_mode = 'XYZ'; w.rotation_euler = (0, -dist / 4.1, 0); w.keyframe_insert('rotation_euler', frame=fr[i])
    keyed(root, fr, m)
    if beacon:
        for k in (0, 1):
            o = light('SPOT', (0, 0, 0), (1., .42, .04), 9.0e5 * beacon, .8, None, 62); o.data.spot_blend = .8; keyed(o, fr, [M @ M4((-.06, 0, 2.42), np.eye(3)) @ np.diag([.1, .1, .1, 1]) @ M4((0, 0, 0), rot(UP, t * 2 * math.pi * 1.05 + math.pi * k) @ rot((1, 0, 0), math.pi / 2 - .10)) for M, t in zip(m, T)])
        o = light('POINT', (0, 0, 0), (1., .42, .04), 5000 * beacon, 1.2); keyed(o, fr, [M @ M4((-.06, 0, 2.75), np.eye(3)) for M in m])
    if bow:                                     # the roll of snow in front of the blade
        L = chunks(8); c_, s_ = math.cos(-.42), math.sin(-.42); n = 210
        for i in range(n):
            per = g.uniform(.45, .9); ph = g.random(); sz = .035 + .125 * g.random() ** 2; y0 = g.uniform(-1.25, 1.0); ax = norm(g.normal(0, .4, 3) + [0, 1, 0]); ms = []
            for t, M in zip(T, m):
                q = (t / per + ph) % 1.; kk = int(t / per + ph); y = y0 + .75 * q + .2 * math.sin(kk * 2.3 + i); th = q * 2 * math.pi; r = .24 + .10 * math.sin(kk * 1.7 + i); lx = -.33 - r * (1 - math.cos(th)) * .8 - .10 * math.sin(kk + i); z = .10 + r * 1.25 * (1 + math.sin(th - .6)) * .9; over = max(0., y - 1.22); z = max(.05, z - over * 1.2 + (.0 if over == 0 else .10)); pt = np.array([-3.3 + lx * c_ - y * s_, lx * s_ + y * c_, z]); ms.append(M @ M4(pt, rot(ax, -th * 1.4 + i)) @ np.diag([sz] * 3 + [1]))
            keyed(put(L[i % 8]), fr, ms)
        a, b = np.meshgrid(np.linspace(-1.28, 1.5, 60), np.linspace(0, 1, 26), indexing='ij'); q = b * math.pi; hh = .52 * (1 + .25 * noise(a * 3, 1.)) * (1 - .35 * np.clip((a - .9) / .6, 0, 1)); X = -.12 - .60 * b * (1 + .2 * noise(a * 2.2, 5.)); Z = np.sin(np.clip(q + .5, 0, math.pi)) * hh + .05 * noise(a * 7, b * 7, 1.) + .02; o = put(mesh('bow', np.stack([-3.3 + X * c_ - a * s_, X * s_ + a * c_, Z], -1).reshape(-1, 3), geo.grid_faces(60, 26), 'snow')); o.parent = root
        ln = chunks(4); tip = lambda M: (M @ np.array([-3.3 - .1 * c_ - 1.35 * s_, -.1 * s_ + 1.35 * c_, .35, 1]))[:3]; times = [T[0] + (T[-1] - T[0]) * i / 420 for i in range(420)]
        def src(i): t = times[i]; j = min(len(T) - 1, int(np.searchsorted(T, t))); return tip(m[j]) + g.normal(0, 1.2, 3)
        def vel(i): t = times[i]; h = at(max(0, t))[1]; f = np.array([math.cos(h), math.sin(h), 0]); return f * g.uniform(6, 20) + rt(f) * g.uniform(6, 22) + UP * g.uniform(2, 13)
        spray(T, fr, g, 420, src, lambda i: times[i], vel, (.08, .8), 34., floor=lambda q: max(.1, hz(q[0], q[1])), lib=ln)
    return root, m
def seamless(o):
    """Surface directions straight from the height map, so neighbouring slices light the same at their shared edge."""
    m = o.data; P = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', P); x, y = P[0::3], P[1::3]; e = .22; n = np.stack([H(x - e, y) - H(x + e, y), H(x, y - e) - H(x, y + e), 0 * x + 2 * e], -1) * (1 if m.polygons[0].normal.z > 0 else -1); m.normals_split_custom_set_from_vertices(n / np.linalg.norm(n, axis=1)[:, None]); return o
def banks(g, y0, y1, n):
    """Broken lumps the blade left lying on the slopes beside the drive."""
    L = chunks(8); x0, x1 = ST['clear'][:2]; out = []
    for _ in range(n):
        s = .10 + .62 * g.random() ** 2.6; x = x1 + g.normal(1.6, 1.7) if g.random() < .72 else x0 - g.normal(.3, .6); y = g.uniform(y0, y1); out.append(put(L[g.integers(8)], (x, y, hz(x, y) + s * .15), basis(norm(g.normal(size=3))), s))
    return out
def plowed(T, fr, at, y0, y1, g, step=2.5):
    """The drive in slices: deep snow until the blade has passed, black road after it."""
    aft = ST['clear']; X = np.r_[np.arange(38., 94.01, .45)]; f1 = lambda x, y: H(x, y); ys = np.arange(y0, y1, step)
    front = [at(max(0., t)) for t in T]; tip = [p + 33. * np.array([math.cos(h), math.sin(h), 0]) for p, h in front]
    for y in ys:
        yy = y + step / 8 * np.arange(9); ST['clear'] = None; a = seamless(N.field(X, yy, 'sb')); ST['clear'] = aft; b = seamless(N.field(X, yy, 'sa')); e_ = ramp(X, yy); past = lambda y: [not (q[1] < y + step * .5 + 1.0 or q[0] > 90) for q in tip]; on = [not k for k in past(y)]; hidden(a, fr, on); hidden(b, fr, past(y)); hidden(e_, fr, [k and not m for k, m in zip(past(y), past(y + step))]); [hidden(q, fr, [not k for k in on]) for q in banks(g, y, y + step, 9)]
def ramp(X, yy):
    """The leading end of the newest slice slopes down, so the pile grows with the blade and never shows a hollow edge."""
    A = [(yy[-1], H(X, 0 * X + yy[-1]))]; e = A[-1][1]; lo = np.minimum(e, 3.5)
    for k in range(1, 25): y = yy[-1] + k / 3.; A.append((y, np.minimum(e + (lo - 4. - e) * ss(k / 24, 0, 1), H(X, 0 * X + y) - .10)))
    return put(mesh('sa', np.stack([np.stack([X, 0 * X + y, z], -1) for y, z in A]).reshape(-1, 3), geo.grid_faces(len(A), len(X)), 'snow'))
def cab(T, fr, m, look=0.):
    w = Folk('a', False); B = w.B; M0 = M4(np.array([.13, -.42, .0]), rot(UP, -math.pi / 2)); dz = 1.06 - B.H
    for t, f, R in zip(T, fr, m): B.M = R @ M0; B.rig.matrix_world = Matrix(B.M.tolist()); B.pose(hip=(0, 0, dz), hrot=(-8, 0, 0), bend=(6, 0, 0), look=(2, look, 0), feet=[((.12, -.80, .50), 0, 4), ((-.12, -.78, .50), 0, -4)], hands=[('grip', (.17, -.47, 1.40), (-.3, .1, 1)), ('grip', (-.17, -.47, 1.40), (.3, .1, 1))], elbows=[np.array([.6, .1, -1]), np.array([-.6, .1, -1])]); B.key(f)

# ---------------------------------------------------------------- build
def build(shot):
    g = np.random.default_rng(170 + shot); T = [i / FPS for i in range(-1, int(round(SHOTS[shot][1] * FPS)) + 2)]; N.AIR = AIRS[shot]; az, el, en = SUNP[N.AIR]; az = {11: 184, 13: 193, 14: 193}.get(shot, az); az, el = math.radians(az), math.radians(el); mats.SUN = (math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el)); mats.FOGK = {'dawn': .45, 'late': .35, 'sun': .30}[N.AIR]
    ST.update(clear=None, walk=None, holes=[]); sc = world.reset(shot, (), en); bpy.data.lights['sun'].color = (1., .62, .34); bpy.data.lights['sun'].angle = .03
    if N.AIR == 'sun': ST['clear'] = (43.6, 76.6, -127., 186.); ST['walk'] = N.WALK
    if shot == 6: ST['holes'] = []
    if shot == 5: ST['holes'] = [(*S(D0)[:2], 1.35, 3.8)]
    if shot == 4: return under(sc, T, g)
    if shot == 1: N.yard(*C(30.)[:2], 14, .5, False, 1., neigh=False); hollow(True); fr, D = squirrel(1, T, sc); plug(T, fr, g); light('POINT', C(-.2, 1.1), (.50, .62, 1.), 26., .5)
    if shot == 2: N.yard(*C(30.)[:2], 14, .5, False, 1., neigh=False); hollow(True); fr, D = squirrel(2, T, sc)
    if shot == 3: N.yard(*S(D0)[:2], 9, .16, False, 1., neigh=False); fr, D = squirrel(3, T, sc); clods(g, S(D0), 9., 70)
    if shot == 5: N.yard(*S(D0)[:2], 8, .12, False, 1., neigh=False); fr, D = squirrel(5, T, sc); pop(T, fr, g, D)
    if shot == 6:
        fr = [round(t * FPS) for t in T]; N.materials(); q = [S(D0 + 2. * i)[:2] for i in range(4)]; old = N.ground
        def grounds(*a, **k):
            for i in range(4): ST['holes'] = [(x, y, 1.35, 3.6) for x, y in q[:i + 1]]; o = old(*a, **k); t0 = -9 if i == 0 else HOPS[i - 1][1] - .02; t1 = 99 if i == 3 else HOPS[i][1] - .02; hidden(o, fr, [t0 <= t < t1 for t in T])
        N.ground = grounds; N.yard(*S(13.)[:2], 8, .15, True, 1.); N.ground = old; hollow(); ST['holes'] = []; fr, D = squirrel(6, T, sc); L = chunks(6); clods(g, S(13.), 8., 60)
        for i, (a, b) in enumerate(HOPS):
            c = S(D0 + 2. * i + 2.); spray(T, fr, g, 80, lambda j: c + np.array([math.cos(j * 2.4) * .9, math.sin(j * 2.4) * .9, .1]), lambda j: b - .05 + g.uniform(0, .06), lambda j: np.array([math.cos(j * 2.4), math.sin(j * 2.4), 0]) * g.uniform(1, 6) + UP * g.uniform(4, 13), (.03, .20), floor=lambda q: hz(q[0], q[1]) + .03, lib=L)
    if shot == 7: ST['walk'] = [((26.2, 32.), (132.5, 140.5))]; ST['holes'] = [(6. + 4.2 * i, 136.8 + .9 * (-1) ** i, 1.1, 4.2) for i in range(5)] + [(HOME[0] - 1.2, HOME[1] + .5, 1.6, 5.), (HOME[0] + 1.2, HOME[1] + .3, 1.6, 5.)]; N.yard(HOME[0], HOME[1] - 4, 15, .30, True, 1., stepsn=.6); c = N.suv(1.); c.location = (60, 205, .1); fr, D = squirrel(7, T, sc); homeowner(T, fr, g)
    if shot in (8, 10):
        ST['clear'] = (45.6, 71.4, -127., 172.); at = truck8 if shot == 8 else truck10; fr = [round(t * FPS) for t in T]; hs = H; full = N.H
        def under_(x, y): return full(x, y) - 6. * (np.abs(np.asarray(x) - 66.) < 27.4)
        if shot == 10: ST['walk'] = [((-1., 11.), (131., 146.)), ((10., 28.5), (131., 141.))]
        N.H = under_; N.yard(*((1., 46.) if shot == 8 else (20., 128.)), 9 if shot == 8 else 24, .2 if shot == 8 else .32, True, 1. if shot == 8 else .6, stepsn=1. if shot == 8 else 0., extra_x=(38.5, 38.7, 93.3, 93.5)); N.H = full
        c = N.suv(1.); c.location = (60, 205, .1); plowed(T, fr, at, -127., 190., g); fr, D = squirrel(shot, T, sc); _, m = lorry(T, fr, at, g, 1. if shot == 8 else .55); cab(T, fr, m, 20.)
        if shot == 8: spray(T, fr, g, 60, lambda i: D[0][0].at(g.uniform(-3, 3), g.uniform(2, 5), g.uniform(2.5, 7)), lambda i: g.uniform(.1, .5) if i < 34 else g.uniform(1.4, 1.8), lambda i: g.normal(0, .8, 3), (.03, .13), floor=lambda q: hz(q[0], q[1]) + .03)
        if shot == 10: limb(g); crew10(T, fr, g)
    if shot == 9: N.yard(8., 40., 6, .5, True, .8, neigh=False); fr, D = squirrel(9, T, sc); amber(T, fr, (58., 20., 22.))
    if shot == 11: N.yard(60., 20., 16.8, .28, False, 0., 80., stepsn=0.); banks(g, -90., 96., 900); fr, D = squirrel(11, T, sc); bpy.data.objects['sun'].visible_glossy = False; old = set(bpy.data.objects); crew11(T, fr, g); lk_ = bpy.data.collections.new('crewlight'); [lk_.objects.link(o) for o in set(bpy.data.objects) - old]; q_ = light('AREA', (62., 60., 26.), (1., .93, .86), 26000., 1., (WB[0], WB[1], 14.)); q_.data.size = 22.; q_.light_linking.receiver_collection = lk_; lorry(T, fr, lambda t: (np.array([-28., -151., -.6]), math.pi), g, .5, False, False, False); N.dust and edge(g)
    if shot == 12: ST['holes'] = [(DIG[0], DIG[1], 1.75, 14.), (*(v3(DIG) - F12 * 1.9 + R12 * 1.4)[:2], 2.2, 14.), (*(v3(DIG) - F12 * 2.6)[:2], 2.4, 14.)]; N.yard(DIG[0], DIG[1], 7, .12, False, 0., stepsn=0., neigh=False); ST['holes'] = []; fr, D = squirrel(12, T, sc); dig(T, fr, g)
    if shot in (13, 14): N.yard(P13[0], P13[1] - 6, 17, .22, False, 0., stepsn=0., extra_x=np.arange(60, 68, .3)); clods(g, v3(P13, 0), 13., 700, (.03, .42)); fr, D = squirrel(shot, T, sc)
    if shot == 14:
        c = N.suv(0.); keyed(c, fr, [M4(car14(max(0, t)), rot(UP, -math.pi / 2)) for t in T]); N.suv(1.).location = (116., 60., 1.); G_ = N.gary(); z = top(*GP[:2]); yaw = math.atan2(-GA[0], GA[1]); up_ = lambda t: ss(t, 2.35, 2.6) - ss(t, 3.75, 4.05); keyed(G_, fr, [M4(GP + UP * (z - .62 + .95 * up_(t) + .05 * math.sin(math.pi * ss(t, 2.45, 2.95))), rot(UP, yaw + .5 * (ss(t, 2.75, 2.95) - ss(t, 3.15, 3.35))) @ rot((0, 1, 0), .10 * ss(t, 3.3, 3.5))) for t in T])
        for a, n in ((2.38, 90), (3.92, 40)): spray(T, fr, g, n, lambda i: GP + UP * (z + .05) + np.array([math.cos(i * 2.4), math.sin(i * 2.4), 0]) * .35, lambda i: a + g.uniform(0, .08), lambda i: np.array([math.cos(i * 2.4), math.sin(i * 2.4), 0]) * g.uniform(.6, 3.) + UP * g.uniform(3, 9), (.02, .12), floor=lambda q: hz(q[0], q[1]) + .02)
    if shot in (2, 3, 5, 6, 7, 8, 9, 10): c = D[len(D) // 2][0]; k = {7: .45, 8: .5, 9: .4, 10: .3}.get(shot, .8); N.flakes(c.p + c.f * (45 if shot != 7 else 40), T, fr, keyed, M4, int(5200 * k), 60., 4, (.04, .095) if shot != 7 else (.04, .08))
    if shot == 1: N.flakes(C(50.), T, fr, keyed, M4, 3600, 42., 4)
    sc.frame_end = fr[-1]; return sc
def clods(g, c, r, n, s=(.02, .10)):
    L = chunks(6)
    for _ in range(n): a, q = g.uniform(0, 6.28), r * math.sqrt(g.random()); x, y = c[0] + q * math.cos(a), c[1] + q * math.sin(a); z = s[0] + (s[1] - s[0]) * g.random() ** 3; put(L[g.integers(6)], (x, y, hz(x, y) + z * .3), basis(norm(g.normal(size=3))), z)
def packed(G):
    """Snow with the morning behind it: thin places glow, thick ones stay dark, and the grain shows."""
    co = G.coords(); a, b, c = G.noise(co, 2.6, 5, .62), G.noise(co, 11., 4, .7), G.noise(co, 46., 3, .65); thin = G.new('ShaderNodeAttribute', attribute_name='rnd').outputs['Fac']
    e = G.m('ADD', thin, G.m('ADD', G.m('MULTIPLY_ADD', b, .34, -.17), G.m('MULTIPLY_ADD', c, .30, -.15))); col = G.ramp(e, [(.08, (.006, .016, .046, 1)), (.42, (.026, .068, .160, 1)), (.72, (.085, .185, .360, 1)), (1., (.30, .47, .72, 1))])
    n = G.bump(a, .5, .08, G.bump(b, .7, .035, G.bump(c, .8, .012))); return G.mixs(.55, G.bsdf((.80, .86, .94, 1), .6, .3, n), G.new('ShaderNodeEmission', ins={'Color': col, 'Strength': .62}).outputs[0])
def plug(T, fr, g):
    """Snow packed in the opening: one rough wall, already cracked where nobody can see it. Every push moves the middle, the last one breaks it."""
    MAT['packed'] = mats.mat('packed', packed, fog=False); n = 330; R = 1.72; q = np.linspace(-R, R, n); X, Z = np.meshgrid(q, q, indexing='ij'); r = np.hypot(X, Z)
    big = fbm(X * .9, Z * .9, 3.1, 3); lump = np.abs(noise(X * 2.3, Z * 2.3, 7.)); mid = fbm(X * 5.5, Z * 5.5, 1.7, 3); fine = noise(X * 19, Z * 19, 4.) * .6 + noise(X * 41, Z * 41, 8.) * .4; h = .30 * big + .30 * lump + .085 * mid + .020 * fine; dep = 3.74 - h - .16 * (r / R) ** 2 * (Z < 0)
    thin = np.clip(.60 - .95 * (h - h.mean()) + .30 * np.clip(1 - np.hypot(X, Z - .25) / 1.3, 0, 1) - .24 * r / R + .10 * Z, 0, 1); k = 150; cen = np.stack([(rr := R * 1.05 * np.sqrt(g.random(k))) * np.cos(aa := g.uniform(0, 6.283, k)), rr * np.sin(aa)], -1)
    ux = X + .10 * noise(X * 4, Z * 4, 11.) + .035 * noise(X * 14, Z * 14, 2.); uz = Z + .10 * noise(X * 4, Z * 4, 21.) + .035 * noise(X * 14, Z * 14, 5.); fx, fz = ux[:-1, :-1], uz[:-1, :-1]; own = np.argmin((fx[..., None] - cen[:, 0]) ** 2 + (fz[..., None] - cen[:, 1]) ** 2, -1); own[r[:-1, :-1] > R] = -1
    P = T0 + F1 * dep[..., None] + R1 * X[..., None] + UP * (HZ + Z[..., None]); idx = np.arange(n * n).reshape(n, n); quad = np.stack([idx[:-1, :-1], idx[1:, :-1], idx[1:, 1:], idx[:-1, 1:]], -1)
    for i in range(k):
        F = quad[own == i]
        if len(F) < 12: continue
        ids, inv = np.unique(F, return_inverse=True); F = inv.reshape(-1, 4); V = P.reshape(-1, 3)[ids]; c = V.mean(0); th = np.maximum(.10, .34 - .1 * g.random()); B = c + (V - c) * .74 + F1 * th; m = len(V); E = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 3]], F[:, [3, 0]]]); key = np.sort(E, 1) @ np.array([m, 1]); _, first, cnt = np.unique(key, return_index=True, return_counts=True); E = E[first[cnt == 1]]
        o = put(mesh('shard%d' % i, np.r_[V, B], np.r_[F, F[:, ::-1] + m, np.c_[E[:, 1], E[:, 0], E[:, 0] + m, E[:, 1] + m]], 'packed', r=np.r_[thin.ravel()[ids], thin.ravel()[ids] * .8])); x, z = cen[i]; rr = math.hypot(x, z); near = max(0., 1 - rr / 1.45); side = max(math.exp(-((x - s_ * .42) ** 2 + (z - .1) ** 2) / .09) for s_ in (-1, 1)); a = math.atan2(z, x)
        t0 = OUT - .02 + .15 * (1 - near) + g.uniform(0, .04); stay = rr > 1.16 and g.random() < .85; v = F1 * g.uniform(7, 18) + R1 * math.cos(a) * g.uniform(1, 6) + UP * (math.sin(a) * 4 + g.uniform(0, 5)); ax = norm(g.normal(size=3)); w = g.uniform(2, 9); tw = norm(R1 * z - UP * x + 1e-6); ms = []
        for t in T: give = sum((.10 * near + .13 * side) * ss(t, h_ - .06, h_ + .03) * (1 - .35 * ss(t, h_ + .1, h_ + .4)) for h_ in HITS[:2]); u = 0 if stay else max(0., t - t0); A = rot(ax, w * u) @ rot(tw, -.35 * give * (1 + side)); ms.append(M4(c + F1 * give + v * u - UP * 15 * u * u - A @ c, A))
        keyed(o, fr, ms)
    L = chunks(8, 'snowcg'); spray(T, fr, g, 210, lambda i: C(g.uniform(3.8, 4.3)) + R1 * g.uniform(-1.1, 1.1) + UP * g.uniform(-1.1, 1.1), lambda i: OUT + g.uniform(-.02, .12), lambda i: F1 * g.uniform(5, 16) + R1 * g.normal(0, 3) + UP * g.uniform(-1, 6), (.05, .24), 30., lib=L, hide=True)
    q = geo.tube([C(4.36), C(4.40)], [1.75, .01], 40); o = put(mesh('back', q[0], q[1], 'snowg')); hidden(o, fr, [t < OUT for t in T]); spray(T, fr, g, 150, lambda i: C(3.45) + R1 * ((-1) ** i * .42 + g.normal(0, .20)) + UP * g.normal(.1, .22), lambda i: HITS[i % 3] + g.uniform(-.03, .05), lambda i: -F1 * g.uniform(.3, 3.2) + R1 * g.normal(0, 1.2) + UP * g.uniform(-1, 2), (.015, .075), 22., lib=L, hide=True)
def pop(T, fr, g, D):
    c = S(D0); L = chunks(6); spray(T, fr, g, 190, lambda i: c + np.array([math.cos(i * 2.4), math.sin(i * 2.4), 0]) * g.uniform(.2, 1.1) - UP * .1, lambda i: .20 + g.uniform(0, .10), lambda i: np.array([math.cos(i * 2.4), math.sin(i * 2.4), 0]) * g.uniform(1, 7) + F1 * 1.5 + UP * g.uniform(6, 19), (.02, .13), floor=lambda q: hz(q[0], q[1]) + .03, lib=L); clods(g, c, 8., 50)
    for i in range(26):                              # snow left on the nose, shaken off
        r, u = g.uniform(-.34, .34), -.40 - .10 * g.random(); t0 = .98 + g.uniform(0, .35) if i % 4 else 99; v = g.normal(0, 4, 3) + UP * 2; s = g.uniform(.03, .10); R0 = basis(norm(g.normal(size=3))); keyed(put(L[i % 6]), fr, [M4(cm.at(r, u - .16 * abs(r), .72) + (lambda q: v * q - UP * 15 * q * q)(max(0, t - t0)), cm.mat() @ R0) @ np.diag([s] * 3 + [1]) for t, (cm, _, _) in zip(T, D)])
def under(sc, T, g):
    """Below the snow: blue light from above, crumbs sinking, no sound."""
    N.materials()
    def ice(G):
        co = G.coords(); z = G.new('ShaderNodeSeparateXYZ', ins={0: co}).outputs[2]; a, b, c = G.noise(co, .9, 5, .6), G.noise(co, 4.2, 4, .65), G.noise(co, 24., 2); e = G.m('ADD', G.m('MULTIPLY_ADD', z, .17, .42), G.m('MULTIPLY_ADD', a, .55, -.27)); e = G.m('ADD', e, G.m('MULTIPLY_ADD', b, .26, -.13)); near = G.new('ShaderNodeVectorMath', operation='DISTANCE', ins={0: co, 1: (.33, 1.24, 1.90)}).outputs['Value']; e = G.m('ADD', e, G.rng(near, 1.9, .1, 0., .08)); col = G.ramp(e, [(.12, (.004, .016, .060, 1)), (.38, (.018, .085, .26, 1)), (.62, (.10, .34, .72, 1)), (.88, (.62, .92, 1.25, 1))]); em = G.new('ShaderNodeEmission', ins={'Color': col, 'Strength': 1.}).outputs[0]; return G.mixs(.62, G.bsdf((.62, .78, .95, 1), .45, .5, G.bump(a, .6, .2, G.bump(b, .7, .08, G.bump(c, .8, .02)))), em)
    MAT['ice'] = mats.mat('ice', ice, fog=False); n = 220; th, ph = np.meshgrid(np.linspace(0, 2 * math.pi, n, endpoint=False), np.linspace(.0005, math.pi - .0005, 130), indexing='ij'); d = np.stack([np.sin(ph) * np.cos(th), np.sin(ph) * np.sin(th), np.cos(ph)], -1); lp = np.abs(noise(d[..., 0] * 3.1, d[..., 1] * 3.1, d[..., 2] * 3.1 + 4)); r = 2.5 * (1 + .30 * noise(d[..., 0] * 1.4, d[..., 1] * 1.4, d[..., 2] * 1.4) - .30 * lp + .10 * noise(d[..., 0] * 9, d[..., 1] * 9, d[..., 2] * 9)); hole = norm(np.array([.16, .60, .92])); V = d * r[..., None]; F = geo.grid_faces(130, n, True); put(mesh('cave', V.transpose(1, 0, 2).reshape(-1, 3), F, 'ice'))
    light('POINT', hole * 1.35, (.75, .9, 1.), 3.5, .4); light('POINT', (0, -.6, .8), (.35, .6, 1.), 26., .6); fr, D = squirrel(4, T, sc); L = chunks(8)
    for i in range(330):
        p = g.normal(size=3); p = p / np.linalg.norm(p) * g.uniform(.9, 2.3); s = .012 + .075 * g.random() ** 3; v = np.array([*g.normal(0, .10, 2), -g.uniform(.10, .45)]); kick = g.normal(0, 1.2, 3) - UP * 1.4; ax = norm(g.normal(size=3)); w = g.uniform(.3, 2.); keyed(put(L[i % 8]), fr, [M4(p + v * t + kick * (1 - math.exp(-3.2 * max(0, t))) / 3.2 + UP * .5, rot(ax, w * t)) @ np.diag([s] * 3 + [1]) for t in T])
    sc.frame_end = fr[-1]; return sc
def amber(T, fr, p):
    for k in (0, 1): o = light('SPOT', (0, 0, 0), (1., .42, .04), 1.3e5, 8., None, 62); o.data.spot_blend = .8; keyed(o, fr, [M4(p, rot(UP, t * 2 * math.pi * 1.05 + math.pi * k + 1.2) @ rot((1, 0, 0), math.pi / 2)) for t in T])
def limb(g):
    y = np.linspace(-12.6, 20, 100); X = np.array([L10[1], -L10[0], 0.]); P = E10 - UP * 1.80 + L10 * y[:, None] - X * (.05 * np.clip(y, 0, 99) ** 2)[:, None] - UP * (.95 * np.log1p(np.exp((y - 1.7) * 2.2)) / 2.2)[:, None]; R = np.interp(y, [-12.6, 0, 20], [1.9, .80, .2]); q = geo.tube(P, R, 40, lambda a, s_, r: r * (.12 * noise(np.cos(a) * 2, np.sin(a) * 2, s_ * .5) + .08 * np.abs(noise(np.cos(a) * 6, np.sin(a) * 6, s_ * .4)))); put(mesh('limb', q[0], q[1], 'bark', q[2])); u, v = np.meshgrid(np.linspace(-1, 1, 24), np.arange(len(y)), indexing='ij'); h = (1 - np.abs(u) ** 2.4) * np.interp(y, [-12.6, 0, 20], [.6, .40, .16])[v] * (1 + .35 * noise(y[v] * .6, u, 2.)); press = np.exp(-((y[v] - 1.6) / .55) ** 2) * .75; Q = P[v] + X * (u * R[v] * .86)[..., None] + UP * (np.sqrt(np.clip(1 - (u * .86) ** 2, 0, 1)) * R[v] + h * (1 - press))[..., None]; put(mesh('limbsnow', Q.reshape(-1, 3), geo.grid_faces(24, len(y)), 'snow'))
def edge(g):
    L = chunks(8)
    for _ in range(420): side = g.random() < .5; x = (44.6 + g.exponential(1.0)) if side else (75.4 - g.exponential(1.0)); y = g.uniform(-110, 110); s = .06 + .55 * g.random() ** 3; put(L[g.integers(8)], (x, y, .12 + s * .4), basis(norm(g.normal(size=3))), s)
    for _ in range(260): s = .02 + .10 * g.random() ** 2; put(L[g.integers(8)], (g.uniform(45, 75), g.uniform(-90, 95), .12 + s * .3), basis(norm(g.normal(size=3))), s)
def dig(T, fr, g):
    c = v3(DIG, .15); a = hero.group(hero.acorn(), 'acorn'); a.matrix_world = Matrix((M4(c + UP * .36 - F12 * .1, basis(norm(np.array([-.6, .5, -.12])), .4) @ rot((1, 0, 0), -math.pi / 2)) @ np.diag([1.15] * 3 + [1])).tolist()); L = chunks(8); n = 420
    q = np.linspace(-1.5, 1.5, 60); X, Y_ = np.meshgrid(q, q, indexing='ij'); r = np.hypot(X, Y_); put(mesh('soil', np.stack([c[0] + X, c[1] + Y_, .22 + .10 * noise(X * 2, Y_ * 2, 1.) + .05 * noise(X * 7, Y_ * 7, 2.) - .5 * np.clip(r - 1.15, 0, 1)], -1).reshape(-1, 3), geo.grid_faces(60, 60), 'dirt'))
    for i in range(n):
        th, rr = g.uniform(0, 6.28), 1.45 * math.sqrt(g.random()); lay_ = i / n; p = c + np.array([rr * math.cos(th), rr * math.sin(th), .15 + 2.4 * lay_ * (1 - .25 * rr)]); fr_ = (p - c) @ -F12; k = np.clip(.62 * (1 - lay_) + .30 * (1 - (fr_ + 1.4) / 2.8), 0, .97); t0, side = SC[int(k * len(SC))]; t0 += .03 + g.uniform(0, .10); v = -F12 * g.uniform(1.5, 7.) + R12 * side * g.uniform(2, 8.) + UP * g.uniform(1, 7); ax = norm(g.normal(size=3)); w = g.uniform(4, 13); R0 = basis(norm(g.normal(size=3))); s = .07 + .17 * g.random() ** 2; keyed(put(L[i % 8]), fr, [M4(p + (lambda u: v * (1 - math.exp(-1.8 * u)) / 1.8 - UP * 10 * u * u)(max(0, t - t0)), rot(ax, w * max(0, t - t0)) @ R0) @ np.diag([s] * 3 + [1]) for t in T])
