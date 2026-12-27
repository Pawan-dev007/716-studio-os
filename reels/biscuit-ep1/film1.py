"""Episode 1, "My street". Everything is seen from the squirrel's eyes. build(shot) returns a scene with every frame keyed."""
import os, sys, math, bpy, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import street as A
from street import *
from snowfilm import C, HZ, F1, R1, T0, E10, L10, Folk, feet, spray, hidden, hollow, limb, smile, shaped, clods, EL, jig, pulse, v3, rt
import crewpose as C7
from shots import Cam, bound, gait as paws_gait
FPS = 24
SHOTS = {1: (0., 6.0), 2: (6.0, 6.0), 3: (12.0, 5.0), 4: (17.0, 4.6), 5: (21.6, 5.4), 6: (27.0, 4.4), 7: (31.4, 5.2), 8: (36.6, 4.4), 9: (41.0, 5.4), 10: (46.4, 4.6), 11: (51.0, 2.6), 12: (53.6, 4.0), 13: (57.6, 8.8)}
AIRS = {**{k: 'day' for k in range(1, 13)}, 13: 'eve'}; SUNP = {k: (214, 24, 4.2) for k in range(1, 13)}; SUNP.update({4: (62, 26, 4.2), 9: (30, 27, 4.4), 1: (190, 13, 4.), 2: (150, 17, 4.), 3: (62, 27, 4.4), 7: (62, 26, 4.), 8: (62, 26, 4.), 13: (189, -6, .0)})
EXPO = {k: .25 for k in range(1, 13)}; EXPO.update({1: 1.2, 13: 2.0}); IRIS = {k: 2.8 for k in range(1, 14)}; IRIS.update({5: 2.4, 6: 1.3, 7: 2.2, 8: 2., 11: 1.6, 13: 2.})
hzz = A.hz; X10 = np.array([L10[1], -L10[0], 0.])
def limb_top(y): c = limb_axis(np.asarray(float(y))); return c + UP * (float(np.interp(y, [-12.6, 0, 20], [1.9, .80, .2])) + .06)

# ---------------------------------------------------------------- where the squirrel is: camera, paws, what he holds
def s1(t):
    """Wakes, stretches both paws to the light, glances at his treasures, goes to the door."""
    st = ss(t, .55, 1.5) * (1 - ss(t, 2.0, 2.7)); lk = ss(t, 2.5, 3.1) * (1 - ss(t, 4.0, 4.6)); k = ss(t, 4.3, 5.9); p = C(-.35 + .35 * ss(t, .3, 1.6) + 3.9 * k, -.62 + .22 * ss(t, .2, 1.4) + .30 * k); f = norm(F1 + UP * (-.06 + .05 * st)); f = norm(lerp(f, norm(NEST - p), lk * .92)) + jig(t, 1, .014); c = Cam(p, f, roll=.16 * (1 - ss(t, .1, 1.3)) + .05 * math.sin(3.1 * lk) + .02 * wob(t, 4, 1.), lens=21, focus=float(lerp(lerp(2.6, 2.1, lk), 60., ss(t, 4.4, 5.2)))); H_ = []
    for s in (-1, 1): sh = .05 * math.sin(t * 34) * pulse(t, 1.75, .16); q = lerp(c.at(s * .46, -.80, 1.05), c.at(s * .50, -.20 + sh, 1.85), st) - c.u * .7 * lk; e = ss(t, 4.7, 5.7); q = lerp(q, C(4.95, -1.0) + R1 * s * .44, e); H_.append((q, norm(lerp(norm(c.f + c.u * (.10 + .30 * st) - c.r * s * .06), F1 - UP * .15, e)), norm(lerp(norm(c.u - c.f * .35 * st), UP, e))))
    return c, H_, None
NEST = C(1.9, -1.18) + R1 * 1.02
def truck2(t): u = min(1., max(0., (t - .1) / 4.6)); return np.array([PARK[0] + 175. * (1 - u) ** 2.0, PARK[1] - 14. * (1 - ss(u, .35, .95)), PARK[2]]), math.pi + .16 * math.sin(math.pi * ss(u, .35, .95))
def s2(t):
    p = C(3.7 + .7 * ss(t, .0, 1.), .15) + UP * .03 * math.sin(t * 2.4); a = truck2(t)[0] + [0, 0, 12]; ro = np.array([-28., FAR + 20, 12.]); k = ss(t, .9, 2.0); f = norm(lerp(norm(ro - p), norm(a - p), k * .86)) + UP * .02 + jig(t, 1, .008); return Cam(p, f, roll=.02 * wob(t, 4, .8), lens=float(lerp(24, 37, ss(t, 1.2, 4.8))), focus=150.), [(C(4.9 + .08 * s, -.98) + R1 * s * .42, norm(F1 - R1 * s * .1 - UP * .12), UP) for s in (-1, 1)], None
def run3(t): return 236. + 21. * t
def s3(t):
    y = run3(t); up, tl = bound(t * 1.12); z = 17.5 + .60; x = FX + .10 * math.sin(t * 5); p = np.array([x, y, z + 1.45 + .26 * up]); k = ss(t, .9, 2.4) * (1 - .35 * ss(t, 3.6, 4.8)); f = norm(np.array([.10 + .52 * k, 1., -.10 - .10 * k + .045 * tl])) + jig(t, 1, .016, 4); c = Cam(p, f, roll=.05 * math.sin(t * 7) + .02 * wob(t, 4, 2), lens=20, focus=float(lerp(16, 40, k)))
    def path(d): return np.array([FX, y + d, z + .05]), UP, np.array([0, 1., 0])
    return c, [paws_gait(t * 1.12, s, path, 2.5, .7, .30, .5) for s in (-1, 1)], None
F4 = norm(np.array([-.52, -.86, 0.])); R4 = rt(F4); DIG = np.array([LAMP[0] - 1.2, LAMP[1] + 2.6]); PAT = (1.15, 1.5, 1.85, 2.2)
def s4(t):
    b = v3(DIG, 0.) - F4 * 2.3; g0 = hzz(*DIG); b[2] = g0; up_ = ss(t, 2.45, 3.05); sd = .30 * (ss(t, 3.2, 3.45) - ss(t, 3.75, 4.05)); j = sum(pulse(t, a, .05) for a in PAT); p = b + UP * (1.55 - .10 * j + .55 * up_) + F4 * .06 * j - F4 * .2 * up_; f = norm(lerp(F4 - UP * .66, norm(np.array([4., -139., 11.]) - p) + UP * .02, up_)); f = f + jig(t, 1, .016); c = Cam(p, f, roll=.04 * wob(t, 3, .8), lens=float(lerp(22, 29, up_)), focus=float(lerp(2.3, 70., ss(t, 2.55, 3.0)))); H_ = []; dn = ss(t, .1, .75)
    for s in (-1, 1): q = b + F4 * (2.15) + R4 * s * (.30 + .10 * ss(t, .8, 1.1)) + UP * (.95 - .72 * dn + .42 * ss(t, .80, 1.05)); q = q - UP * .42 * sum(pulse(t, a, .075) for a in PAT) ; q = lerp(q, c.at(s * .44, -.92, 1.5), up_); H_.append((q, norm(F4 - UP * (.35 + .2 * (1 - up_)) - R4 * s * .22), norm(UP + F4 * .3 - R4 * s * .15 * (1 - up_))))
    ac = b + F4 * 2.32 + UP * (.78 - 1.05 * ss(t, .1, .80)); return c, H_, (ac, basis(norm(np.array([.3, -.4, -1.])), .3))
P5 = np.array([6., 66.]); SMAN = np.array([12., 117.]); DAVE = SMAN + np.array([9.0, -1.0])
def gust(t): return .10 + .10 * math.sin(t * 2.1) + .50 * ss(t, 1.2, 1.9) - .42 * ss(t, 2.2, 2.8) + .95 * ss(t, 3.5, 4.3) + .05 * math.sin(t * 7)
def s5(t): p = v3(P5, hzz(*P5) + 2.1); a = np.array([15.0 + 6.5 * gust(t), 118., 13.6 - 1.5 * gust(t)]); f = norm(a - p) + jig(t, 1, .006); return Cam(p, f, roll=.012 * wob(t, 4, .7) + .10 * (ss(t, 3.9, 4.3) - ss(t, 5.0, 5.3)), lens=float(lerp(38, 47, ss(t, .4, 5.))), focus=float(np.linalg.norm(a - p))), None, None
HOOK = np.array([-27., 92., 17.]); P6 = HOOK + np.array([.9, -4.3, -2.7])
def s6(t): a = HOOK + np.array([.0, 0, -2.45 - .10 * ss(t, 1., 3.)]); p = P6 + np.array([.25 * math.sin(t * .8), .55 * ss(t, .2, 3.8), .06 * math.sin(t * 2.2)]); f = norm(a - p) + jig(t, 1, .010); return Cam(p, f, roll=.12 * (ss(t, 2.0, 2.5) - ss(t, 3.4, 3.8)) + .02 * wob(t, 4, .8), lens=float(lerp(30, 38, ss(t, .3, 4.))), focus=float(np.linalg.norm(a - p) - .55)), None, None
P7 = np.array([-30.5, FAR + 53.]); 
def s7(t): p = v3(P7, 1.75); a = np.array([ROSE[0] - .3, ROSE[1] + 1., 6. + 9.4 - 2.4 * (ss(t, .2, 1.2) - ss(t, 1.7, 2.6)) + 2.6 * ss(t, 1.7, 3.2)]); f = norm(a - p) + jig(t, 1, .007); return Cam(p, f, roll=.02 * wob(t, 4, .7) + .11 * (ss(t, 3.1, 3.5) - ss(t, 4.6, 5.0)), lens=float(lerp(33, 74, ss(t, 1.7, 3.4))), focus=float(np.linalg.norm(a - p) - 1.)), None, None
STEP = np.array([ROSE[0] - .6, FAR + 21.3, 6.02]); F8 = np.array([.04, -1., 0.]); F8 = norm(F8); R8 = rt(F8)
def s8(t):
    b = STEP - F8 * 2.2; get = ss(t, .15, .55); up_ = ss(t, .75, 1.35); tn = 1.1 * ss(t, 1.7, 2.5) - .5 * ss(t, 3.0, 3.6); p = b + UP * (1.45 + .75 * up_) - F8 * .1 * up_; f = norm(lerp(F8 - UP * .58, F8 + UP * .10, up_)) + jig(t, 1, .013); c = Cam(p, f, roll=.03 * wob(t, 3, .8) + .08 * math.sin(3.14 * ss(t, 2.4, 3.4)), lens=float(lerp(23, 25, up_)), focus=float(lerp(2.15, 1.5, up_))); rest = STEP + UP * .16; pos = lerp(rest, c.at(0, -.30 + .02 * math.sin(t * 9) * ss(t, 3.2, 3.5), 1.5), up_); ax = norm(lerp(np.array([1., .25, .03]), norm(c.r * .9 + c.u * .35), up_)); R_ = rot(norm(c.f), tn) @ basis(ax) @ TOZ; H_ = []
    for s in (-1, 1): g0 = rest + R8 * s * lerp(.95, .46, get) + UP * lerp(.5, .06, get); q = lerp(g0, pos + c.r * s * .42 - c.f * .06 + c.u * .0, up_); H_.append((q, norm(lerp(F8 * .8 - UP * .2 - R8 * s * .8, -c.r * s * .85 + c.f * .40 + c.u * .16, up_)), norm(lerp(UP, c.u * .85 + c.r * s * .5 - c.f * .1, up_))))
    return c, H_, (pos, R_)
Y9 = 8.4; W9 = np.array([7.9, 60.5]); OFF9 = 4.0
def s9(t):
    p = limb_top(Y9) + UP * (1.75 + .03 * math.sin(t * 2.5)); a = np.array([4.8, 60.5, 36.2 + 1.4 * ss(t, 2.6, 3.4)]); f = norm(a - p) + jig(t, 1, .010); c = Cam(p, f, roll=.02 * wob(t, 4, .7), lens=float(lerp(23, 28, ss(t, .5, 5.))), focus=float(np.linalg.norm(a - p) - 1.5)); d = norm(-L10 + UP * .02); return c, [(limb_top(Y9 - 1.75 - .1 * s) + X10 * s * -.36 + UP * .12, norm(d + X10 * s * .15), UP) for s in (-1, 1)], None
def s10(t): p = E10 + UP * .06 * math.sin(t * 2.6) + L10 * .4 + UP * .3; a = np.array([25., 155., 31. + 2. * ss(t, .3, 3.)]); f = norm(a - p) + jig(t, 1, .008); return Cam(p, f, roll=.02 * wob(t, 4, .7), lens=float(lerp(35, 45, ss(t, .2, 4.4))), focus=100.), [(E10 + L10 * (1.5 + .12 * s) + X10 * s * .38 - UP * 1.05, norm(L10 + np.array([.3, 0, 0]) * s), UP) for s in (-1, 1)], None
def s11(t):
    p = E10 + UP * .35 + L10 * .4; g_ = norm(np.array([30., 150., 12.]) - p); L = ss(t, .05, .75); hug = ss(t, 1.85, 2.3); f = norm(g_ + UP * lerp(-.30, .04, L)) + jig(t, 1, .010); c = Cam(p, f, roll=.03 * wob(t, 3, .8), lens=25, focus=float(lerp(1.5, 1.42, L))); pos = c.at(.0, lerp(-.75, -.24, L) - .28 * hug + .01 * math.sin(t * 3), 1.5 - .25 * hug); R_ = basis(norm(c.u + c.r * .25 * math.sin(t * 1.6 - .5) - c.f * .15)) @ TOZ
    return c, [(pos + c.r * s * .40 - c.u * .02 - c.f * .05, norm(-c.r * s * .85 + c.f * .38 + c.u * .2), norm(c.u * .85 + c.r * s * .5 - c.f * .1)) for s in (-1, 1)], (pos - c.u * .22, R_)
P12 = np.array([4., 76.]); D12 = np.array([24.5, 121.]); C12 = np.array([3.6, 112.5])
def s12(t): p = v3(P12, hzz(*P12) + 2.3); z_ = ss(t, 1.9, 3.1); a = np.array([15. + 5. * z_, 119., 11.2 + 2.6 * z_]); f = norm(a - p) + jig(t, 1, .006); return Cam(p, f, roll=.012 * wob(t, 4, .7), lens=float(lerp(31, 35, ss(t, .3, 2.)) + 17 * z_), focus=float(np.linalg.norm(a - p))), None, None
def s13(t):
    """Night in the hole. The little bulb comes up in front of Rose's porch light and seems to burn."""
    p = C(2.7, -.05) + UP * .02 * math.sin(t * 1.9); a = PL13; low = ss(t, 5.2, 6.8); f = norm(norm(a - p) + UP * (-.035 * (1 - ss(t, 2.6, 3.6)) - .10 * low)) + jig(t, 1, .005); c = Cam(p, f, roll=.015 * wob(t, 4, .5) + .10 * low, lens=float(lerp(24, 31, ss(t, .4, 4.6))), focus=float(lerp(200., 1.65, ss(t, 2.0, 2.9)))); L = ss(t, 1.5, 2.9); d = norm(a - p); pos = p + d * 1.65 - c.u * (1.75 * (1 - L) + .16 + .22 * low) + c.r * (.10 * (1 - L)); R_ = basis(norm(c.u + c.r * .10 * math.sin(t * 1.3))) @ TOZ
    return c, [(pos + c.r * s * .40 + c.u * .16 - c.f * .02, norm(-c.r * s * .85 + c.f * .38 + c.u * .2), norm(c.u * .85 + c.r * s * .5 - c.f * .1)) for s in (-1, 1)], (pos, R_)
PL13 = np.array([-28.5, FAR + 3.4, 20.])
VIEW = {1: s1, 2: s2, 3: s3, 4: s4, 5: s5, 6: s6, 7: s7, 8: s8, 9: s9, 10: s10, 11: s11, 12: s12, 13: s13}
def squirrel(shot, T, sc, item=None):
    fr = [round(t * FPS) for t in T]; D = [VIEW[shot](max(0., t)) for t in T]; cd = bpy.data.cameras.new('cam'); cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); sc.camera = cam; cd.sensor_width = 36; cd.clip_start, cd.clip_end = .02, 4000; keyed(cam, fr, [M4(c.p, c.mat()) for c, _, _ in D]); cd.dof.use_dof = True; cd.dof.aperture_blades = 7; cd.dof.aperture_fstop = IRIS[shot]
    for f, (c, _, _) in zip(fr, D): cd.lens = c.lens; cd.keyframe_insert('lens', frame=f); cd.dof.focus_distance = float(c.focus); cd.dof.keyframe_insert('focus_distance', frame=f)
    if D[0][1]:
        grip = shot in (8, 11, 13)
        for i, s in enumerate((-1, 1)):
            h, f = hero.group(hero.paw(s, grip), 'hand'), hero.group(hero.forearm(s), 'arm'); mh, mf = [], []
            for t, (c, Q, _) in zip(T, D):
                p, d, n = Q[i]; mh.append(M4(p, basis(norm(d), 0, norm(n)))); sh = E10 + X10 * s * .45 - L10 * 1.0 - UP * 1.5 if shot == 10 else c.at(s * .50, -1.35, .15) if shot in (1, 4) else c.at(s * .85, -1.5, .5) if grip else c.at(s * .55, -1.05, -.2); mf.append(M4(p, basis(norm(p - sh), 0, norm(n))))
            z = .92 if grip else 1.1; keyed(h, fr, [m @ np.diag([z] * 3 + [1]) for m in mh]); keyed(f, fr, [m @ np.diag([z, 1.05, z, 1]) for m in mf])
    if item is not None: keyed(item[0], fr, [M4(*x[2]) @ np.diag([item[1]] * 3 + [1]) for x in D])
    return fr, D

# ---------------------------------------------------------------- people
def stroll(w, T, fr, path, arms, look=(4, 0, 0), step=.66, lean_=4., z=None):
    """Walk along path(t) -> (position, direction); the feet follow the distance covered."""
    d = 0.; P = None
    for t, f in zip(T, fr): p, h = path(t); d += 0 if P is None else np.linalg.norm(p - P) / 10; P = p; w.B.place(p[0], p[1], (hzz(p[0], p[1]) if z is None else z) + .1, math.atan2(h[0], -h[1])); C7.walk(w.B, d, arms, step, look, lean_); w.B.key(f)
    w.done(fr)
def carry_side(k, h=.78):
    """One arm carries something long at the side, the other swings."""
    def arms(B, a, s):
        o = 'r' if k == 'l' else 'l'; sg = 1 if k == 'l' else -1; gr = ('grip', (sg * .27, -.05, h + .008 * math.sin(2 * a)), (0, -1, 0)); fw = C7.swing(B, o, a, .8); el = np.array([sg * .7, .8, -.3]); return ([gr, fw[0]], [el, fw[1]]) if k == 'l' else ([fw[0], gr], [fw[1], el])
    return arms
def carry_box(h=1.02): return lambda B, a, s: ([('hang', (.30, -.36, h), (-.2, -1., -.15), (0, .2, 1.)), ('hang', (-.30, -.36, h), (.2, -1., -.15), (0, .2, 1.))], [np.array([.7, .6, -.5]), np.array([-.7, .6, -.5])])
def ladder_team(T, fr, a, b, speed, t0=0.):
    """Two people carry the ladder between them, one behind the other."""
    a, b = v3(a), v3(b); d = norm(b - a); pos = lambda t: a + d * speed * (t - t0); lead, back = Folk('a', False), Folk('b', False); stroll(lead, T, fr, lambda t: (pos(t) + d * 34, d), carry_side('r'), (3, 0, 0)); stroll(back, T, fr, lambda t: (pos(t), d), carry_side('r'), (5, 4, 0)); L = ladder(46.); r = rt(d); ms = []
    for t in T: q = pos(t); zz = hzz(*q[:2]) * .5 + hzz(*(q + d * 34)[:2]) * .5; c = q + r * 2.7 + UP * (7.9 + zz) - d * 6.5; ms.append(M4(c, np.stack([UP, -r, d], 1) @ np.diag([1., 1., 1.])))
    keyed(L, fr, ms)
def climber(w, base, d, zr, tilt=.26):
    """Feet on the rung at height zr of a ladder at base leaning towards d. Returns the ladder side in the person's own space."""
    d = norm(np.array([d[0], d[1], 0.])); u = norm(d * math.sin(tilt) + UP * math.cos(tilt)); p = np.asarray(base, float) + u * zr / math.cos(tilt); q = p - d * 1.9; w.B.place(q[0], q[1], p[2] + .12, math.atan2(d[0], -d[1])); return lambda s, h: np.array([s * .21, -.19 - .04 - h * math.tan(tilt), h]), np.array([0, -math.sin(tilt), math.cos(tilt)])
def on_ladder(B, w=.10): z, y = B.h['ball_l'][2], B.h['ball_l'][1]; return [((w, -.19, z), 0, 5), ((-w, -.19, z), 0, -5)]
def shadeless(o): pass
def facing(B, p): loc = B.M[:3, :3].T @ (np.asarray(p, float) - B.w(B.h['head'])); return math.degrees(math.atan2(loc[0], -loc[1])), math.degrees(math.atan2(-loc[2], math.hypot(loc[0], loc[1])))
def grin(w, k):
    B = w.B; s = smile(B, 1.15); mc = next(o for o in B.obs if o.name.startswith(B.who + '_body')).data.shape_keys.key_blocks.get('mouth-corner-puller')
    if mc is None: return lambda a, f: (setattr(s, 'value', a), s.keyframe_insert('value', frame=f))
    mc0 = mc.value; mc.slider_max = 3; return lambda a, f: (setattr(s, 'value', a), s.keyframe_insert('value', frame=f), setattr(mc, 'value', mc0 + (k - mc0) * a), mc.keyframe_insert('value', frame=f))
def tree_worker(T, fr, D):
    """Takes the string off the trunk, hand over hand, then notices who is watching."""
    w = Folk('b', False); B = w.B; base = np.array([13.6, 60.5, hzz(13.6, 60.5) - .3]); d = np.array([-1., 0, 0]); lad = ladder(48.); lean(lad, base, d, .215); H = hanging(25., 'bulb', .8); hm = []; g = grin(w, 1.0); per = 1.25
    for t, f in zip(T, fr):
        rail, ax = climber(w, base, d, 21., .215); u = (max(t, 0) / per) % 1.; out = ss(u, .30, .62) * (1 - ss(u, .82, 1.)); see = ss(t, 2.7, 3.2) * (1 - ss(t, 4.7, 5.1)); hold = see; out = lerp(out, .55, hold); cy, cp = facing(B, D[0][0].p); lt = np.array([-.26, -.62, 1.52]); ot = np.array([-.42, -.40, 1.16]); hr = lerp(lt, ot, out) + np.array([0, 0, .06 * math.sin(math.pi * out)]); hands = [('grip', rail(1, 1.40), ax), ('grip', hr, norm(np.array([.3, -.2, 1.])))]
        B.pose(hip=(.02, .02, -.025), hrot=(4, 0, -4 * out), bend=(6, 0, -8 * out - 10 * see), look=(lerp(6, max(-25, min(25, cp)), see), lerp(-8, max(-66, min(66, cy + 12)), see), 0), feet=on_ladder(B), hands=hands, elbows=[np.array([.8, .5, -.4]), np.array([-.9, .5, -.5])]); B.key(f); g(ss(t, 3.0, 3.5) * (1 - .4 * ss(t, 4.8, 5.2)), f); hm.append(M4(B.w(hr), rot(UP, .3 * math.sin(t * 2.1)) @ rot((1, 0, 0), .05 * math.sin(t * 3.3))))
    w.done(fr); keyed(H, fr, hm); return w
def switch_off(fr, T, t_off):
    """Somebody pulled the plug: all bulbs go dark at once."""
    for n in bpy.data.materials['bulb'].node_tree.nodes:
        if n.type == 'EMISSION' and n.inputs['Strength'].default_value > 5 and not n.inputs['Strength'].is_linked:
            for t, v in ((t_off - .02, 9.), (t_off + .03, .06)): n.inputs['Strength'].default_value = v; n.inputs['Strength'].keyframe_insert('default_value', frame=t * FPS)
def roof_crew(T, fr):
    """One on the tall ladder at the corner, one at the porch, one on the ground coiling the string."""
    out = []
    for k, base, d, L, zr, tilt, per, ph, hl in (('b', (36.6, 157.5, .1), (0, 1.), 58., 36., .25, 1.35, .1, 36.), ('a', (19.5, 141.5, None), (0, 1.), 36., 15., .27, 1.2, .5, 15.)):
        w = Folk(k, False); B = w.B; base = np.array([base[0], base[1], hzz(*base[:2]) if base[2] is None else base[2]]); lean(ladder(L), base, d, tilt); H = hanging(hl + 12, 'bulboff', 1.4, curl=6.); hm = []
        for t, f in zip(T, fr): rail, ax = climber(w, base, d, zr, tilt); u = (t / per + ph) % 1.; e = ss(u, .35, .65) * (1 - ss(u, .8, 1.)); hr = lerp(np.array([-.34, -.62, 1.66]), np.array([-.46, -.38, 1.22]), e); B.pose(hip=(-.02, .02, -.02), hrot=(4, 0, -6 * e), bend=(5, -2, -8 * e), look=(-14 + 20 * e, -14, 0), feet=on_ladder(B), hands=[('grip', rail(1, 1.40), ax), ('grip', hr, norm(np.array([.3, -.2, 1.])))], elbows=[np.array([.8, .5, -.4]), np.array([-.9, .5, -.4])]); B.key(f); hm.append(M4(B.w(hr), rot(UP, .2 * math.sin(t * 2.2 + ph * 9))))
        w.done(fr); keyed(H, fr, hm)
    w = Folk('c', False); B = w.B; c0 = np.array([28., 143.]); d = norm(np.array([.55, -.85, 0])); K = W7.group('coilh', coil(np.zeros(3), 1.75, 7)); hm = []
    for t, f in zip(T, fr): B.place(c0[0], c0[1], hzz(*c0) + .1, math.atan2(d[0], -d[1])); a = t * 5.4; r = np.array([-.10 + .20 * math.cos(a), -.42, 1.10 + .17 * math.sin(a)]); l = np.array([.13, -.38, 1.04]); B.pose(hip=(0, .01, -.02), hrot=(1, 1, 3), bend=(7, 0, 4 * math.sin(a)), look=(16 + 3 * math.sin(a), 0, 0), feet=feet(B, .14, .05, 12), hands=[('grip', l, (0, -1, .15)), ('grip', r, (.1, -1, .2))], elbows=[np.array([.8, .6, -.6]), np.array([-.8, .6, -.6])]); B.key(f); hm.append(M4(B.w(l + np.array([-.03, -.02, -.12])), B.M[:3, :3] / 10 @ rot((1, 0, 0), math.pi / 2)))
    w.done(fr); keyed(K, fr, hm); tote((32.5, 137., hzz(32.5, 137.)), .3, False, True); tote((35.5, 146., .15), 1.2)
def rose(T, fr):
    """Bends down slowly, one hand on the post, leaves a peanut, straightens up and says good morning."""
    w = Folk('r', False); B = w.B; K = next(o for o in B.obs if o.name.startswith('r_body')).data.shape_keys.key_blocks; PN = peanut(); pm = []; d = norm(np.array([.10, 1., 0])); talk = [(3.14, .0), (3.22, .05), (3.34, .60), (3.50, .22), (3.62, .28), (3.70, .02), (3.80, .45), (3.94, .12), (4.10, .40), (4.28, .10), (4.44, 0.)]
    def key(n, v, f): K[n].value = v; K[n].keyframe_insert('value', frame=f)
    for t, f in zip(T, fr):
        B.place(ROSE[0], ROSE[1] - .2, 6.1, math.atan2(d[0], -d[1])); k = ss(t, .1, 1.35) - ss(t, 1.75, 3.0); kn = k; h0 = np.array([-.17, -.33, .95]); lw = np.array([-.07, -.20, .045]); hr = lerp(h0, lw, k) + np.array([0, -.10 * math.sin(math.pi * k), 0]); lh = lerp(np.array([.22, -.12, .80]), np.array([.13, -.17, .47]), k); cy, cp = facing(B, D7(t)); s = ss(t, 2.5, 3.1); wv = ss(t, 2.75, 3.2)
        B.pose(hip=(0, .20 * k, -.17 * kn - .01), hrot=(56 * k, 0, 0), bend=(44 * k + 7, 0, -4 * k), look=(lerp(-26 * k + 6, max(-20, min(32, cp - 4)), s), lerp(0, max(-40, min(40, cy)), s), 5 * ss(t, 3.6, 4.2)), feet=feet(B, .11, .05, 9), hands=[('hang', lh, norm(np.array([-.05, -.35 - .4 * k, -1.])), norm(np.array([-.5, -1., .1]))), ('grip', hr, norm(np.array([1., -.1, .1]))) if wv < .02 else ('hang', lerp(hr, np.array([-.27, -.30, 1.17]), wv), norm(lerp(np.array([-.1, -1., -.1]), np.array([.05 - .28 * math.sin((t - 3.) * 11) * ss(t, 3.0, 3.3) * (1 - ss(t, 4.3, 4.8)), -.25, 1.]), wv)), norm(lerp(np.array([.3, -.2, 1.]), np.array([1., .1, .1]), wv)))], elbows=[np.array([.7, .9, -.1]), np.array([-.8, .7, .1 - .7 * wv])], curl=[24, 14 if wv > .5 else lerp(66, 34, ss(t, 1.40, 1.70) * (1 - ss(t, 2.2, 2.7)))]); B.key(f)
        hand = B.w(hr + np.array([.0, -.02, -.02])); q = lerp(hand, STEP + UP * .16, ss(t, 1.32, 1.5)); pm.append(M4(q, basis(np.array([1., .25, .03])) @ TOZ))
        a = float(np.interp(t, [q[0] for q in talk], [q[1] for q in talk])); key('mouth-open', a * .55, f); key('mouth-corner-puller', .25 + .85 * ss(t, 2.8, 3.4), f); blink = pulse(t, .5, .05) + pulse(t, 2.35, .06) + pulse(t, 4.65, .06); [key(f'eye-{q}-closure', min(1, blink), f) for q in ('left', 'right')]; [key(f'eye-{q}-slit', .4 * ss(t, 2.8, 3.4), f) for q in ('left', 'right')]
    w.done(fr); keyed(PN, fr, pm)
D7 = lambda t: v3(P7, 1.75)
def dave5(T, fr, sm):
    """Holds on to a blow-up snowman that has other plans."""
    w = Folk('h', False); B = w.B; Kb = sm.data.shape_keys.key_blocks; sm.location = (SMAN[0], SMAN[1], hzz(*SMAN) - .1)
    for t, f in zip(T, fr):
        g = gust(max(t, 0)); Kb['lean'].value = g; Kb['lean'].keyframe_insert('value', frame=f); p = DAVE + np.array([1.6 * g, -.2]); d = norm(np.array([-1., .22, 0])); B.place(p[0], p[1], hzz(*p) + .1, math.atan2(d[0], -d[1])); a = 1.25 * g; sf = lambda s, zz: SMAN + 0 * p
        def grab(y, z): q = bend(np.array([[4.9, y, z]]), 1.25)[0] * g + np.array([4.9, y, z]) * (1 - g) + np.array([SMAN[0], SMAN[1], hzz(*SMAN)]); return B.M[:3, :3].T @ (q - B.M[:3, 3]) / 100 * 1. if False else np.linalg.inv(B.M)[:3, :3] @ q + np.linalg.inv(B.M)[:3, 3]
        l, r = grab(-3.3, 13.6), grab(3.0, 14.8); push = ss(g, .3, .8); B.pose(hip=(0, .10 * push, -.05 - .10 * push), hrot=(6 - 16 * push, 0, 4 * math.sin(t * 3)), bend=(12 - 34 * push, 2 * math.sin(t * 5), 5 * math.sin(t * 2.6)), look=(-10 - 14 * push, 8 * math.sin(t * 2.2), 0), feet=[((.16, B.h['ball_l'][1] - .22, B.h['ball_l'][2]), 0, 10), ((-.16, B.h['ball_l'][1] + .30, B.h['ball_l'][2]), 14 * push, -14)], hands=[('hang', l, (-.45, -.5, .75), (-.3, .2, 1.)), ('hang', r, (.45, -.5, .75), (.3, .2, 1.))], elbows=[np.array([.9, .2, -.6]), np.array([-.9, .2, -.6])]); B.key(f)
    w.done(fr)
def cuffs(B):
    """Knit glove cuffs that go up into the sleeves."""
    gl = next(o for o in B.obs if 'glove' in o.name.lower()); 
    for k in 'lr':
        a, b = np.array(B.h[f'lowerarm_{k}'], float), np.array(B.h[f'hand_{k}'], float); d = norm(b - a); L = np.linalg.norm(b - a); v, f, uv = tube([a + d * L * u for u in (.55, .8, .97, 1.08)], [.034, .035, .036, .037], 24); me = mesh('cuff', v, f, 'black', uv); me.materials.clear(); me.materials.append(gl.data.materials[0]); o = put(me); o.matrix_world = gl.matrix_world.copy(); vg = o.vertex_groups.new(name=f'lowerarm_{k}'); vg.add(list(range(len(v))), 1., 'REPLACE'); m = o.modifiers.new('a', 'ARMATURE'); m.object = B.rig; o.parent = B.rig; o.matrix_parent_inverse.identity(); o.matrix_basis.identity()
def low_collar():
    """Collar worn lower and open at the front, so the smile shows from the ground."""
    for o in bpy.data.objects:
        if '_collar' in o.name: a = np.array([v.co for v in o.data.vertices]); q = np.clip(-a[:, 1] / np.abs(a[:, 1]).max(), 0, 1); a[:, 2] = a[:, 2] * .85 - .010 - .018 * q; o.data.vertices.foreach_set('co', a.astype('f').ravel()); o.data.update()
def fixed12(T, fr, sm):
    """The plug is out. One of the crew folds the snowman into a bin; Dave approves."""
    Kb = sm.data.shape_keys.key_blocks; S0 = np.array([13., 117.]); sm.location = (S0[0], S0[1], hzz(*S0) - .1)
    for t, f in zip(T, fr): a = ss(t, -.3, 1.0); b = ss(t, .55, 1.9); [(setattr(Kb[n], 'value', v), Kb[n].keyframe_insert('value', frame=f)) for n, v in (('sag', a * (1 - b) + .0), ('flat', b), ('lean', .10 * (1 - a)))]
    w = Folk('h', False); B = w.B; d = norm(np.array([-.45, -.9, 0])); g = grin(w, .9); low_collar(); cuffs(B)
    for t, f in zip(T, fr): B.thumb_up = 'r' if t > 1.9 else None; B.place(D12[0], D12[1], hzz(*D12) + .1, math.atan2(d[0], -d[1])); th = ss(t, 2.0, 2.5); cy, cp = facing(B, v3(P12, 3.)); sh = B.h['upperarm_l']; l0, el = C7.swing(B, 'l', 1.3); r0, er = C7.swing(B, 'r', 1.4); r1 = ('grip', (-.20, -.44, 1.18 + .015 * math.sin(t * 6)), (0.05, .05, 1.)); r = r0 if th < .02 else ('hang', lerp(r0[1], np.array([-.36, -.38, 1.24]), th), lerp(r0[2], (.80, -.55, .12), th), lerp(r0[3], (.0, .1, 1.), th)); B.pose(hip=(.02, 0, -.012), hrot=(1, 1, 0), bend=(3 + 2 * math.sin(t * 1.8), 0, 0), look=(lerp(22, max(-10, min(20, cp)), th), lerp(30, max(-50, min(50, cy)), th), 4 * th), feet=feet(B, .14, .02, 13), hands=[l0, r], elbows=[el, lerp(er, (-.9, .5, -.6), th)], curl=[22, lerp(22, 88, th)]); B.key(f); g(ss(t, 2.1, 2.7), f)
    w.done(fr); w = Folk('c', False); B = w.B; d = norm(np.array([.9, .42, 0]))
    for t, f in zip(T, fr): B.place(C12[0], C12[1], hzz(*C12) + .1, math.atan2(d[0], -d[1])); u = (t / 1.15) % 1.; e = ss(u, 0, .5) - ss(u, .55, 1.); k = ss(t, .5, 1.3); z = lerp(.80, .34 + .28 * e, k); B.pose(hip=(0, .10 * k, -.03 - .22 * k), hrot=(26 * k, 0, 0), bend=(8 + 34 * k - 14 * e * k, 0, 6 * e), look=(6, 0, 0), feet=feet(B, .17, .10, 14), hands=[('grip', (.20, -.56, z), (-.9, -.2, .2)), ('grip', (-.20, -.58, z + .03), (.9, -.2, .2))], elbows=[np.array([.8, .7, -.1]), np.array([-.8, .7, -.1])]); B.key(f)
    w.done(fr)

# ---------------------------------------------------------------- build
def treasure(g):
    """What he keeps at home: acorns, a bottle cap, a mitten's lost button, a coin."""
    for i in range(9): a = hero.group(hero.acorn(), 'acorn'); q = NEST + R1 * g.uniform(-.55, .35) + F1 * g.uniform(-.6, .55) + UP * (.02 + .13 * (i > 5)); a.matrix_world = Matrix((M4(q, basis(norm(g.normal(size=3) * [1, 1, .4]))) @ np.diag([1.05] * 3 + [1])).tolist())
    a = np.linspace(0, 2 * math.pi, 84, endpoint=False); V = np.concatenate([np.c_[r * (1 + w * np.cos(a * 21)) * np.cos(a), r * (1 + w * np.cos(a * 21)) * np.sin(a), 0 * a + z] for r, w, z in ((.16, .05, 0), (.15, .02, .035), (.125, 0, .055), (.002, 0, .058))]); o = put(mesh('crown_', V, grid_faces(4, 84, True), 'nyred')); o.matrix_world = Matrix(M4(NEST - F1 * .05 + R1 * -.42 + UP * .16, basis(norm(-F1 + UP * .8 - R1 * .5)) @ TOZ).tolist())
def build(shot):
    g = np.random.default_rng(700 + shot); T = [i / FPS for i in range(-1, int(round(SHOTS[shot][1] * FPS)) + 2)]; N.AIR = AIRS[shot]; az, el, en = SUNP[shot]; az, el = math.radians(az), math.radians(el); mats.SUN = (math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el)); mats.FOGK = .22 if N.AIR == 'day' else .35
    N.ST.update(clear=None, walk=None, holes=[]); sc = world.reset(shot, (), en); bpy.data.lights['sun'].color = (1., .80, .58); bpy.data.lights['sun'].angle = .02; far = C(30.)[:2]; fr = [round(t * FPS) for t in T]
    if shot == 1: street(*far, 14, .5, trunk=False, limb=False, tl=None); hollow(True); lip_lights(); treasure(g); fr, D = squirrel(1, T, sc); light('POINT', C(-.6, 1.0), (1., .80, .60), 34., .6); light('POINT', NEST + UP * 1.3 - R1 * .6, (1., .80, .58), 26., .4)
    if shot == 2: street(*far, 14, .5, trunk=False, limb=False, tl=None); hollow(True); lip_lights(); fr, D = squirrel(2, T, sc); drive(T, fr, truck2, g)
    if shot == 3: street(FX + 14, 300, 26, .4, back=True, far=False, tl=None, ll=None, limb=False, hy=60); fr, D = squirrel(3, T, sc); tufts((FX + 22, 300), 60, g, 200)
    if shot == 4:
        street(*DIG, 8, .10, tl=(3., 40.), limb=False, ll=None); parked(g=g); ac = hero.group(hero.acorn(), 'acorn'); fr, D = squirrel(4, T, sc, (ac, 1.15)); tufts(DIG, 26, g, 90, 1.1); bury(T, fr, g); lt = Folk('c', False); stroll(lt, T, fr, lambda t: (np.array([33. - 5.2 * (t - 2.6), -122.5, 0.]), np.array([-1., 0., 0])), carry_box()); mv = tote((0, 0, 0)); d = 0.; keyed(mv, fr, [M4(np.array([33. - 5.2 * (t - 2.6) - 4.6, -122.5, 9.1 + hzz(20, -122.5)]), rot(UP, math.pi / 2)) for t in T]); ladder_team(T, fr, (-34., -111.), (40., -111.), 7.5, 2.0)
    if shot == 5: street(SMAN[0], SMAN[1] - 14, 26, .30, trunk=False, limb=False, tl=None, ll=None, far=False); fr, D = squirrel(5, T, sc); tufts((9, 92), 32, g, 260); sm = snowman(); dave5(T, fr, sm); ladder_team(T, fr, (70., 137.), (0., 137.), 10.5, .2); parked(np.array([60., 128., .12]), math.pi / 2, g); fan(SMAN)
    if shot == 6: street(-20, 100, 14, .4, trunk=False, limb=False, tl=None, ll=None, far=False); fr, D = squirrel(6, T, sc); stuck(T, fr)
    if shot in (7, 8): street(ROSE[0], FAR + 40, 16, .25, trunk=True, limb=False, rose=0., lights=None, stepsn=0); fr, D = squirrel(shot, T, sc, (peanut(), 1.) if shot == 8 else None); tufts((-30, FAR + 50), 28, g, 200)
    if shot == 7: rose(T, fr)
    if shot == 9: street(6, 40, 20, .4, tl=(3., 44.), ll=(-4., 19.)); limb(g); parked(g=g); fr, D = squirrel(9, T, sc); tree_worker(T, fr, D); switch_off(fr, T, OFF9); light('POINT', (8., 71., 49.), (1., .86, .70), 850., 3.)
    if shot in (10, 11): street(20., 128., 24, .32, lights=None, far=False); limb(g); it = (one_bulb(), .95) if shot == 11 else None; fr, D = squirrel(shot, T, sc, it); house_lights('bulboff', (0, .86), (0, .80)); roof_crew(T, fr); parked(np.array([60., 112., .12]), math.pi / 2, g); tufts((14, 120), 34, g, 200)
    if shot == 12: street(16., 104, 26, .30, trunk=False, limb=False, lights=None, far=False); fr, D = squirrel(12, T, sc); tufts((12, 96), 30, g, 240); sm = snowman(); fixed12(T, fr, sm); tote((3.5, 124., hzz(3.5, 124.)), .5, False); parked(np.array([60., 128., .12]), math.pi / 2, g)
    if shot == 13:
        A.LT['d'] = 1.4; street(*far, 14, .5, trunk=False, limb=False, tl=None, lights=None, rose=9000., on=.35); hollow(True); it = one_bulb('glow1'); fr, D = squirrel(13, T, sc, (it, .85)); light('POINT', C(-.4, .9), (.55, .65, 1.), 9., .5); night_bulb(T, D); porch_on(T, 1.15); N.flakes(C(60.), T, fr, keyed, M4, 3600, 52., 4, (.05, .11), (1.6, -1.2))
        q = light('AREA', D[-1][0].p - D[-1][0].f * .3 + UP * .5, (1., .62, .30), 0.6, 1.)
    sc.frame_end = fr[-1]; return sc
def lip_lights():
    """The string that runs over his front door."""
    a = np.linspace(-.25, math.pi + .25, 60); P = np.stack([C(5.0, 0) + R1 * 1.42 * math.cos(q) + UP * (1.36 * math.sin(q) + .05 * math.sin(q * 5)) for q in a]); P = np.r_[[P[0] - UP * 3 + R1 * .4], P, [P[-1] - UP * 3 - R1 * .4]]; Q = along(P, .82, .3); c = C(4.75); wire(P, .04); bulbs(Q, norm(Q - c) * .4 + F1 * .8, 'lip', 'bulb', .85)
def bury(T, fr, g):
    c = v3(DIG, hzz(*DIG)); L = F.chunks(6); q = np.linspace(-1.3, 1.3, 70); X, Y_ = np.meshgrid(q, q, indexing='ij'); r = np.hypot(X, Y_); z = c[2] + .05 - .30 * np.exp(-(r / .42) ** 4) + .16 * np.exp(-((r - .75) / .22) ** 2) * (1 + noise(X * 4, Y_ * 4, 3.)) + .06 * noise(X * 5, Y_ * 5, 1.) - .7 * np.clip(r - 1.0, 0, 1); put(mesh('soil', np.stack([c[0] + X, c[1] + Y_, z], -1).reshape(-1, 3), grid_faces(70, 70), 'dirt')); N_ = 260
    for i in range(N_):                              # loose earth and snow swept over the acorn with every pat
        a, rr = g.uniform(0, 6.283), g.uniform(.62, 1.0); p0 = c + np.array([rr * math.cos(a), rr * math.sin(a), .16 + .10 * g.random()]); b, rb = g.uniform(0, 6.283), .52 * math.sqrt(g.random()); p1 = c + np.array([rb * math.cos(b), rb * math.sin(b), -.12 + .36 * (i / N_) * (1 - rb)]); t0 = PAT[int(i / N_ * 3.99)] - .10 + g.uniform(0, .08); s = .035 + .10 * g.random() ** 2; R0 = basis(norm(g.normal(size=3))); ax = norm(g.normal(size=3)); keyed(put(F.N.chunk(i % 8, m='dirt' if i % 3 else 'snowc') if i < 16 else LCH[i % 16]), fr, [M4(lerp(p0, p1, (k := ss(t, t0, t0 + .22))) + UP * .22 * math.sin(math.pi * k), rot(ax, 4 * k) @ R0) @ np.diag([s] * 3 + [1]) for t in T]); i < 16 and LCH.append(bpy.data.objects[-1].data if False else last_mesh())
    clods(g, c, 7., 70)
LCH = []
def last_mesh(): return [m for m in bpy.data.meshes if m.name.startswith('chunk')][-1]
def fan(p): o = box((p[0] - 9.6, p[0] - 7.6), (p[1] + 2.4, p[1] + 4.6), (hzz(*p) - .1, hzz(*p) + 2.6), 'black', .3); P = [(p[0] - 8.6, p[1] + 4.6, .8), (p[0] - 12, p[1] + 12, 1.6), (p[0] - 11, p[1] + 25, 1.5), (p[0] - 12, 150, 1.8)]; wire(along(P, .6), .07, 'cord')
def stuck(T, fr):
    """Gary inside the feeder, seed up to his chest, turning his head to see who is looking."""
    f = feeder(); G_ = N.gary(); sw = lambda t: .035 * math.sin(t * 2.7) + .05 * math.exp(-1.6 * max(0, t - 1.6)) * math.sin((t - 1.6) * 9) * (t > 1.6); wire([(HOOK[0], HOOK[1], HOOK[2]), (HOOK[0], HOOK[1] + .2, HOOK[2] + .7), (HOOK[0], HOOK[1] + 1.6, HOOK[2] + 1.2), (HOOK[0], HOOK[1] + 3., HOOK[2] + .2), (HOOK[0], HOOK[1] + 3.2, 0)], .13, 'black'); mm = [M4(HOOK, rot((0, 1, 0), sw(t)) @ rot(UP, -.16 + .10 * math.sin(t * .9))) for t in T]; keyed(f, fr, mm)
    keyed(G_, fr, [M @ M4(np.array([.04 * math.sin(t * 1.3), -.22 - .06 * ss(t, 2.2, 2.6), -2.52 + .10 * ss(t, 1.5, 1.8) + .03 * math.sin(t * 6)]), rot(UP, .75 * (1 - ss(t, .9, 1.35)) - .35 * ss(t, 3.1, 3.4)) @ rot((0, 1, 0), .16 * ss(t, 2.3, 2.6))) for t, M in zip(T, mm)])
def porch_on(T, at):
    """Rose switches her porch light on."""
    o = bpy.data.objects['roselamp']; e = o.data.energy; n = next(n for n in bpy.data.materials['porchl'].node_tree.nodes if n.type == 'EMISSION').inputs['Strength']; v = 60.
    for t in T: k = .02 + .98 * ss(t, at, at + .16); f = round(t * FPS); o.data.energy = e * k; o.data.keyframe_insert('energy', frame=f); n.default_value = v * k; n.keyframe_insert('default_value', frame=f)
def night_bulb(T, D):
    """The bulb is not plugged in. It only catches Rose's light when he holds it in the right place."""
    m = bpy.data.materials['glow1']
    for n in m.node_tree.nodes:
        if n.type == 'EMISSION' and not n.inputs['Strength'].is_linked:
            for t in T: k = ss(t, 2.5, 3.3); n.inputs['Strength'].default_value = .0 + 1.0 * k; n.inputs['Strength'].keyframe_insert('default_value', frame=round(t * FPS))
