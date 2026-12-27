"""The seven shots, matched to the reference: where the camera, paws, acorn and loose leaves are at any second."""
import bpy, math, numpy as np
from mathutils import Matrix, Vector
import geo, world, hero, mats
from geo import norm, noise, basis, rot, tube, Soup
from world import lay, ground, LIB, put, mesh, solo
from config import *
ss = lambda t, a, b: (lambda x: x * x * (3 - 2 * x))(min(1., max(0., (t - a) / (b - a))))
lerp = lambda a, b, k: np.asarray(a, float) * (1 - k) + np.asarray(b, float) * k
def wob(t, k, f=1.): return float(noise(t * f + k * 17.3, k * 3.1, .5))
CYC = STEPS_PER_SEC / 2.; UP = np.array([0, 0, 1.])
class Cam:
    def __init__(s, p, f, up=UP, roll=0., lens=20, focus=3., fstop=2.8):
        s.p = np.asarray(p, float); r, u, f = geo.frame(f, up); R = rot(f, roll); s.r, s.u, s.f = R @ r, R @ u, f; s.lens, s.focus, s.fstop = lens, focus, fstop
    def at(s, r, u, f): return s.p + s.r * r + s.u * u + s.f * f
    def mat(s): return np.stack([s.r, s.u, -s.f], 1)
def gait(t, side, path, reach=2.5, near=.7, half=.40, lift=.6):
    """One front paw in a bounding run. path(d) gives (point, normal, forward) d units ahead of the eye."""
    ph = (t * CYC + (.0 if side < 0 else .12)) % 1.; st = .3
    if ph < st: q = ph / st; d = reach + (near - reach) * q; h = 0; pit = -.05 + .5 * max(0, q - .6)
    else: q = (ph - st) / (1 - st); d = lerp(near, reach, ss(q, .1, .92)); h = lift * math.sin(math.pi * q ** 1.25); pit = .7 * (1 - q) - .35 * math.sin(math.pi * q)
    P, N, F = path(d); R = norm(np.cross(F, N)); return P + R * side * half + N * (.09 + h), norm(F * math.cos(pit) - N * math.sin(pit) - R * side * .12), N
def bound(t): a = 2 * math.pi * (t * CYC - .12); return math.sin(a), math.cos(a)

# ------------------------------------------------------------------ 1: along the branch, a glance, a leap
B0, B1, LIMB = -14., 53., (62., 92.)
def bx(y): return .9 * np.sin(np.asarray(y) / 11.) + .3 * np.sin(np.asarray(y) / 4.3)
def bz(y): return 60 + 1.1 * np.sin(np.asarray(y) / 17. + .5)
def br(y): return np.interp(y, [B0, 20, 44, B1], [1.12, .98, .85, .5])
def lx(y): return 2.2 - (np.asarray(y) - 62) * .012 + .25 * np.sin(np.asarray(y) / 5.)
def lz(y): return 57.4 + (np.asarray(y) - 62) * .05 + .2 * np.sin(np.asarray(y) / 6.)
def lr(y): return np.interp(y, [LIMB[0], 66, 84], [1.2, 1.4, 1.6])
def run1(t): return np.interp(t, [0, 3.0, 3.6, 4.4, 5.2, 6.3, 6.6], [-5, 31, 36.2, 39.0, 41.2, 43.2, 43.0])
def s1(t):
    J, L = 6.6, 7.4; up, tilt = bound(t); go = (1 - ss(t, 3.0, 3.7)); creep = 1 - go
    if t < J:
        y = run1(t); x, z = float(bx(y)), float(bz(y) + br(y)) + 1.12 + go * .22 * up + creep * .03 * math.sin(t * 5) - .45 * ss(t, 6.2, 6.6); f = np.array([(bx(y + 4) - bx(y)) / 4 * .7, 1, -.20 + go * .05 * tilt])
        look = ss(t, 3.15, 3.5) * (1 - ss(t, 4.0, 4.35)); f = lerp(f, [-.75, .72, -.42], look); f = lerp(f, [.08, 1, .03], ss(t, 4.6, 5.0)); f = lerp(f, norm([2.0 - bx(43), 20, -2.6]), ss(t, 5.7, 6.1))
    else:
        u = min(1., (t - J) / (L - J)); a = np.array([bx(43.), 43., bz(43.) + br(43.) + .7]); b = np.array([lx(66.), 66., lz(66.) + 1.7 + .95]); p = lerp(a, b, u) + UP * 3.1 * u * (1 - u) * 1.6; q = ss(t, L, L + .22) * (1 - ss(t, L + .22, L + .6)); x, y, z = p; z -= .4 * q; y += 1.9 * ss(t, L + .5, 8.6); z += .25 * ss(t, L + .3, 8.4); f = lerp([.05, 1, .02 - .3 * u], [-.05, 1, -.20], ss(t, L, L + .35)); f = f + np.array([.20 * ss(t, 8.0, 8.5), 0, -.10 * ss(t, 8.0, 8.5)])
    f = norm(f) + np.array([wob(t, 1, 5), 0, wob(t, 2, 5)]) * (.012 + .03 * go + .05 * (J < t < L + .2)); foc = lerp(lerp(9., 6.5, ss(t, 4.3, 4.8)), 22., ss(t, 5.7, 6.2)); foc = lerp(foc, 3.6, ss(t, L, L + .4))
    c = Cam((x, y, z), f, roll=go * .05 * math.sin(t * 6.28) + .05 * wob(t, 4, 2) + .14 * (ss(t, 3.15, 3.5) - ss(t, 4., 4.35)), lens=20, focus=foc)
    def path(d): yy = min(y + d, B1 - 1); return np.array([bx(yy), yy, bz(yy) + br(yy) + .10]), UP, norm(np.array([(bx(yy + 1) - bx(yy)), 1., 0]))
    def lpath(d): yy = y + d; return np.array([lx(yy), yy, lz(yy) + lr(yy) + .14]), UP, np.array([0, 1., 0])
    if t < J:
        H = [gait(t, s, path) for s in (-1, 1)]; rest = [(lambda q: (q[0] + np.array([s * .42, 0, .12]), norm(np.array([-.1 * s, 1, -.12])), UP))(path(1.55 + .1 * s)) for s in (-1, 1)]; H = [tuple(lerp(a, b, creep) for a, b in zip(h, r)) for h, r in zip(H, rest)]
    else:
        k = ss(t, J, J + .25); d = ss(t, L - .22, L); fly = [(c.at(s * (.5 + .12 * k), -.62 + .15 * k, 1.35 + .4 * k), norm(c.f * .95 + c.u * .1), c.u) for s in (-1, 1)]; land = [(lambda q: (q[0] + np.array([s * .5, 0, .1]), norm(np.array([-.1 * s, 1, -.1])), UP))(lpath((1.75 + .1 * s) if t >= L else 66 + 1.75 - y)) for s in (-1, 1)]; H = [tuple(lerp(a, b, d) for a, b in zip(h, r)) for h, r in zip(fly, land)]
    return c, H, None
# ------------------------------------------------------------------ 2: head first down the pale trunk
TR = 3.3
def trad(z): z = np.maximum(np.asarray(z, float), 0); return TR * (1 - .004 * z) * (1 + .45 * np.exp(-z / 3.2))
def s2(t):
    z = np.interp(t, [0, 1.0, 2.0, 2.7, 3.0], [66, 50, 27, 6, 2.6]); up, tilt = bound(t * 1.3); end = ss(t, 2.45, 3.0); R = float(trad(z)); x = .5 * math.sin(t * 2.1); p = np.array([x, -(R + .75 + .14 * up + .8 * end), z]); f = np.array([.05 * math.sin(t * 2.6) + .03 * wob(t, 1, 6), .33 + .03 * tilt - 1.05 * end, -1.]) + np.array([wob(t, 2, 9), wob(t, 3, 9), 0]) * .03
    c = Cam(p, f, up=(0, -1., .35 * end), roll=.08 * math.sin(t * 5.2), lens=19, focus=lerp(11, 5, ss(t, 1.5, 2.8)))
    def path(d): zz = max(.4, z - d); return np.array([x, -float(trad(zz)) - .05, zz]), np.array([0, -1., 0]), np.array([0, 0, -1.])
    return c, [gait(t * 1.3 + (.17 if s > 0 else 0), s, path, 1.12, -.1, .32, .34) for s in (-1, 1)], None   # the paws take turns
# ------------------------------------------------------------------ 3 and 4: the acorn
AZ = .50
def acorn_rest(): return np.array([.02, 0, ground(0, 0) + AZ]), basis(norm(np.array([-.80, -.42, -.05])), .4) @ rot((1, 0, 0), -math.pi / 2)
E3 = lambda t: np.array([-.10 + .10 * ss(t, 1.6, 4.4), lerp(-2.95, -1.95, .55 * ss(t, .9, 1.9) + .45 * ss(t, 2.4, 4.0)), 0])
def s3(t):
    e = E3(t); h = 1.42 - .34 * ss(t, 1., 4.) - .30 * math.exp(-t * 6) * math.cos(t * 10) + .015 * math.sin(t * 20) * ss(t, 2.0, 2.2) * (1 - ss(t, 3.1, 3.4)); A, _ = acorn_rest(); p = np.array([e[0], e[1], ground(*e[:2]) + h]); look = lerp(p + [.12, 5, -1.55], A + [-.06, 0, -.40], ss(t, .6, 2.0))
    c = Cam(p, look - p + np.array([wob(t, 1, 1.4), 0, wob(t, 2, 1.4)]) * .05, roll=.05 * wob(t, 3, .8), lens=25, focus=float(np.linalg.norm(A - p)), fstop=2.); H = []; grab = ss(t, 4.35, 5.0)
    for s in (-1, 1):
        st = ss(t, 1.0 + .25 * (s > 0), 1.35 + .25 * (s > 0)) * .45 + ss(t, 2.7 + .3 * (s > 0), 3.05 + .3 * (s > 0)) * .40; li = .16 * sum(math.sin(math.pi * ss(t, a + b * (s > 0), a + .35 + b * (s > 0))) for a, b in ((1.0, .25), (2.7, .3)))
        q = np.array([s * .36 + .08 + .12 * (s > 0), -1.35 + st * .72, 0]); q[2] = ground(*q[:2]) + (.40 if s < 0 else .27) + li; d = norm(np.array([-.08 * s + .06 * math.sin(t * 1.3 + s), 1, -.10])); H.append((lerp(q, A + [s * .27, -.10, .02], grab), norm(lerp(d, [-s * .35, .9, -.1], grab)), norm(lerp(UP, [s * .6, 0, .8], grab))))
    return c, H, acorn_rest()
def s4(t):
    e = E3(5.); A, R0 = acorn_rest(); k = ss(t, 0, .75); p = np.array([e[0], e[1] - .25 * k, ground(*e[:2]) + 1.08 + .34 * k + .012 * math.sin(t * 2.6)]); f = lerp(norm(A + [-.06, 0, -.40] - p), norm(np.array([.02, 1, -.30 + .02 * wob(t, 2)])), k); w = ss(t, 3.62, 4.05); f = norm(lerp(f, [.12, .8, .75], w))
    bg = ss(t, 2.75, 3.15); c = Cam(p, f, roll=.04 * wob(t, 5, .8) + .12 * w, lens=25, focus=lerp(1.24, 7.2, bg), fstop=1.9); held = Cam(p, norm(np.array([.02, 1, -.30])), lens=25); turn = 1.15 * ss(t, 1.0, 1.35) + 1.2 * ss(t, 1.7, 2.1) + .5 * ss(t, 2.4, 2.7)
    pos = lerp(A, held.at(.0 + .015 * wob(t, 6, 2), -.05 + .015 * math.sin(t * 2.2), 1.22), k) - UP * .5 * w; tip = norm(held.u * .98 + held.f * .10 + held.r * .10 * math.sin(t * 1.4)); r, u2, _ = geo.frame(tip, held.f); RA = np.stack([-r, u2, tip], 1) @ rot((0, 0, 1), turn); RA = np.array(Matrix(R0.tolist()).to_quaternion().slerp(Matrix(RA.tolist()).to_quaternion(), k).to_matrix()); H = []
    for s in (-1, 1): wig = .05 * math.sin(t * 9 + s) * (ss(t, .95, 1.05) - ss(t, 2.6, 2.75)); H.append((lerp(A + [s * .27, -.10, .02], pos + held.r * s * .43 + held.u * (.05 + wig) - held.f * .10, k), norm(-held.r * s * .80 + held.f * .42 + held.u * .22), norm(held.u * .85 + held.r * s * .5 - held.f * .1)))
    return c, H, (pos, RA)
# ------------------------------------------------------------------ 5: the hawk
def s5(t):
    f = norm(lerp([.0, 1, .62], [.03, 1, .74], ss(t, -.1, .35)) + np.array([wob(t, 1, 1.5), 0, wob(t, 2, 1.5)]) * .03); return Cam((0, 0, ground(0, 0) + 1.6), f, roll=.05 * wob(t, 3) + .10 * (1 - ss(t, -.1, .4)), lens=17, focus=60.), [], None
def hawk_at(t): return np.array([-6.5 + 5. * t, 33 - 2 * t, 29.5 + .6 * math.sin(t * 2)])
# ------------------------------------------------------------------ 6 and 7: the den
HOLE = np.array([0, 5.2, 4.4]); PILE = np.array([.95, .55, 0.]); T6 = np.array([.30, .05, .20])
CUT = 3.4                                                                # second in shot 6 when the head whips round to the hole
def den_down(t):
    a = 1 - ss(t, -.1, .35); p = np.array([.0, -1.95 - .2 * ss(t, .3, 3), 2.10 + .02 * math.sin(t * 3)]); f = norm(lerp(np.array([.36, .25, .05]) - p, [-.5, .9, -.25], a)); return p, f
def den_out(t):
    q = max(0., t - CUT); p = np.array([-.10, -.75 - 1.75 * ss(q, .3, 3.3), 3.35 - .35 * ss(q, .3, 3.1)]); return p, norm(HOLE + [.35, 0, -.35] - p)
def s6(t):
    p, f = den_down(t); p2, f2 = den_out(t); w = ss(t, CUT - .22, CUT + .22); m = ss(t, CUT - .5, CUT + .45); c = Cam(lerp(p, p2, m), norm(lerp(f, f2, w) + np.array([.25, 0, 0]) * math.sin(math.pi * w)) + np.array([wob(t, 1, 1.2), 0, wob(t, 2, 1.2)]) * .035, roll=.05 * wob(t, 3) - .15 * (1 - ss(t, -.1, .35)) + .22 * math.sin(math.pi * w), lens=23, focus=lerp(2.55, 6.3, w), fstop=2.)
    d = ss(t, .75, 1.35); pos = lerp(T6 + [-.35, -.55, .62], T6, d); ax = norm(lerp([.15, .2, -1.], [-.35, -.35, -.86], d)); r, u, _ = geo.frame(ax, (0, 1, 0)); R = np.stack([-r, u, ax], 1) @ rot((0, 0, 1), .6 + .4 * d); H = []; aw = ss(t, 1.75, 2.5); pat = .09 * abs(math.sin((t - 1.4) * 10)) * (1.4 < t < 1.9); r0, u0, f0 = geo.frame(f); gone = 3. * ss(t, CUT - .5, CUT)
    for s in (-1, 1): H.append((pos + r0 * s * (.27 + .08 * aw) - f0 * (.10 + .9 * aw + gone) + UP * (.10 + pat - .1 * aw), norm(-r0 * s * .5 + f0 * .8 + u0 * .1), norm(r0 * s * .55 + u0 * .8)))
    return c, H, (pos, R)
SHOT = {1: s1, 2: s2, 3: s3, 4: s4, 5: s5, 6: s6}

# ------------------------------------------------------------------ building
def far_floor(z=0.): X, Y = np.meshgrid(np.arange(-420, 421, 6.), np.arange(-120, 620, 6.), indexing='ij'); put(mesh('far', np.stack([X, Y, ground(X, Y) + z], -1).reshape(-1, 3), geo.grid_faces(X.shape[0], X.shape[1]), 'duff'))
def near_floor(b): xs, ys = np.arange(b[0], b[1], .1), np.arange(b[2], b[3], .1); X, Y = np.meshgrid(xs, ys, indexing='ij'); put(mesh('near', np.stack([X, Y, ground(X, Y) + .06 * geo.fbm(X / 1.1, Y / 1.1, 0, 4)], -1).reshape(-1, 3), geo.grid_faces(len(xs), len(ys)), 'soil'))
def mossy(P, r, z, name, g, bark='bark', dens=120, cover=-.12, below=-.2):
    """A limb along points P with radius r, cracked bark, and live moss over most of its upper side."""
    def d(th, s, rr): return r.max() * (.10 * geo.fbm(np.cos(th) * 1.4, s * .28, np.sin(th) * 1.4, 4, True) - .05 + .20 * noise(np.cos(th) * .8, s * .20, np.sin(th) * .8) + .10 * noise(np.cos(th), s * .7, np.sin(th)))
    v, f, uv = tube(P, r, 90, d); put(mesh(name, v, f, bark, uv)); V = v.reshape(len(P), 90, 3); n = int(np.linalg.norm(np.diff(P, axis=0), axis=1).sum() * dens); i, j = g.integers(1, len(P) - 1, n), g.integers(0, 90, n)
    for q, w in zip(i, j):
        p = V[q, w]; N = norm(p - P[q]); m = noise(p[0] * .5, p[1] * .33, p[2] * .5 + 3) + .35 * noise(p[0] * 1.6, p[1] * 1.2, 7.)
        if N[2] < below or m + .45 * N[2] < cover: continue
        th = .5 + .8 * max(0, noise(p[0] * .9, p[1] * .55, 1.)); put(LIB['moss'][g.integers(8)], p + g.normal(0, .04, 3) * [1, 1, 0] - N * .02, lay(N * .75 + [0, 0, .25], g.uniform(0, 6.28)), g.uniform(.7, 1.15) * (.6 + th * .6))
    return V
def moss_mound(x, y, rad, hgt, n, g, top=None):
    for _ in range(n):
        a, r = g.uniform(0, 6.28), rad * g.random() ** .5; px, py = x + r * math.cos(a), y + r * math.sin(a); q = r / rad; e = hgt * (1 - q * q) + .10 * noise(px * 1.7, py * 1.7); N = norm(np.array([math.cos(a) * q * hgt / rad * 2, math.sin(a) * q * hgt / rad * 2, 1])); put(LIB['moss'][g.integers(8)], (px, py, ground(px, py) + max(0, e) - .05), lay(N, g.uniform(0, 6.28)), g.uniform(.5, .95))
def litter(n, box, g, keep=None, s=(.55, 1.1), lift=.0, orange=0.):
    for x, y in zip(g.uniform(box[0], box[1], n), g.uniform(box[2], box[3], n)):
        if keep and not keep(x, y): continue
        up = g.random(); N = norm(UP + g.normal(0, .18 + .5 * up ** 2, 3)); R = lay(N, g.uniform(0, 6.28)); R = R @ np.diag([1, -1, -1]) if g.random() < .4 else R; k = g.random() < orange; put(LIB['orange'][g.integers(6)] if k else LIB['leaf'][g.integers(16)], (x, y, ground(x, y) + .06 + .22 * up + lift), R, g.uniform(*s) * (.8 if k else 1))

def build_canopy(sc, g):
    ys = np.arange(B0, B1, .25); P = np.c_[bx(ys), ys, bz(ys)]; mossy(P, br(ys), ys, 'branch', g, dens=110, cover=.27); ys = np.arange(LIMB[0], 86, .25); P = np.c_[lx(ys), ys, lz(ys)]; r = lr(ys) * np.clip((ys - LIMB[0]) / .8, .05, 1) ** .5; mossy(P, r, ys, 'limb', g, dens=230, cover=-.42, below=-.5)
    z = np.arange(-2, 150, 1.); T = np.c_[2.3 + .02 * z * 0 + .6 * np.sin(z / 40), np.full(len(z), 87.), z]; v, f, uv = tube(T, 2.5 * (1 - .004 * z), 60, lambda th, s, r: .22 * geo.fbm(np.cos(th) * 2, np.sin(th) * 2, s * .12, 4, True) - .1); put(mesh('trunk2', v, f, 'bark', uv))
    S = LIB['shoot']; k = 0
    eye = np.array([s1(t)[0].p for t in np.arange(0, 9, .06)]); pts = [np.array([v.co[:] for v in m.vertices])[::25] for m in S]
    def shoot(p, d, s, roll=None):
        """A twig, unless it would brush against the lens."""
        i = g.integers(7); R = basis(norm(np.asarray(d, float)), g.uniform(-.6, .6) if roll is None else roll); V = pts[i] @ R.T * s + np.asarray(p)
        if min(((V - e) ** 2).sum(1).min() for e in eye[::3]) > (1.9 if roll is None else .8) ** 2: put(S[i], p, R, s)
    for y in np.arange(1, 52, 2.2):                                     # shoots growing from our branch
        sd = -1 if k % 2 else 1; k += 1; shoot((bx(y) + sd * br(y) * .9, y, bz(y) + .1), (sd * 1.0, .30, g.uniform(-.05, .22)), g.uniform(.75, 1.15))
    for y in np.arange(18, 84, 5.6):                                    # branches of the neighbours, left, right and above
        for sd in (-1, 1): shoot((sd * g.uniform(9, 17), y + g.uniform(-2, 2), 60 + g.uniform(0, 9)), (-sd * .8, g.uniform(-.7, .5), g.uniform(-.25, .25)), g.uniform(.9, 1.5))
    for x, y, z_ in ((-2.5, 50, 65.5), (3.2, 53, 66.5), (-6, 56, 64), (7, 58, 62), (0, 62, 68), (-3, 76, 64), (7, 78, 62), (9, 72, 57), (-3.4, 80, 60), (8, 84, 67), (-5, 86, 68), (5.5, 74, 54.5), (-2.5, 72, 54)): shoot((x, y, z_), (-np.sign(x - 2) * .9 + .1, -.4, g.uniform(-.3, .3)), g.uniform(.9, 1.4))
    for y, a in ((86, -.9), (85.5, .8), (87, -.3), (86, 1.6), (86, -1.8)):    # limbs on the next tree
        for z_ in (64, 74): q = np.array([2.3 + 2 * math.sin(a), y - 1, z_ + g.uniform(-2, 2)]); shoot(q, (math.sin(a + g.normal(0, .3)), -math.cos(a) * .6, g.uniform(0, .5)), g.uniform(1.2, 1.8))
    e = s1(5.0)[0]
    for r_, u_, f_, dr, s in ((-3.6, 1.15, 3.6, (1, .25, .02), .92), (-3.7, .15, 4.3, (1, .2, -.05), .8), (3.9, .9, 5.2, (-1, .3, .1), .8), (-2.8, 2.3, 4.6, (1, .3, -.12), .8)): shoot(e.at(r_, u_, f_), dr, s, .5)
    old = set(bpy.data.objects); far_floor(); world.forest(np.random.default_rng(SEED), lambda x, y: y > 62 and np.hypot(x - 2, y - 72) > 34 and np.hypot(x - 2, y - 87) > 26 and abs(x) < 40 + y * 1.1 and not (x < -12 and y < 130 and x > -80), (-420, 421, 60, 470), 21., 1.)
    world.forest(np.random.default_rng(SEED + 1), lambda x, y: x < -26 and y < 62, (-190, -26, -10, 62), 24., .8)
    for o in set(bpy.data.objects) - old: o.visible_shadow = math.hypot(o.matrix_world.translation.x - 2, o.matrix_world.translation.y - 60) > 80
def build_trunk(sc, g):
    zs = np.arange(-1, 88, .13); P = np.c_[0 * zs, 0 * zs, zs]; k = 380
    def d(th, s, r): X, Y = np.cos(th) * 3, np.sin(th) * 3; w = .5 * geo.fbm(X * .4, Y * .4, s * .12, 3); pl = noise(X * .7 + w, Y * .7, s * .30); return .17 * np.round(pl * 3) / 3 + .10 * pl + .05 * geo.fbm(X * 2, Y * 2, s * .9, 3) + .55 * np.exp(-s / 3) * np.maximum(0, np.cos(th * 5 + .6))
    v, f, uv = tube(P, trad(zs), k, d); put(mesh('pale', v, f, 'pale', uv)); near_floor((-12, 12, -14, 10)); far_floor(-.3); off = lambda x, y: np.hypot(x, y) > 3.6
    litter(5200, (-13, 13, -15, 11), g, off); litter(5200, (-42, 42, -46, 30), g, lambda x, y: off(x, y) and (abs(x) > 12 or y < -14 or y > 9), (.9, 1.5)); world.scatter('fern', 26, (-22, 22, -26, 6), g, (.5, .95), -.1, lambda x, y: np.hypot(x, y + 3) > 6.5 and abs(x) > 5); world.scatter('broad', 150, (-14, 14, -18, 6), g, (.7, 1.4), .05, lambda x, y: off(x, y) and noise(x / 4, y / 4, 3) > .1)
    for x, y, r in ((4.8, -5.5, 2.), (-5.4, -4.2, 2.2), (3.4, -10.5, 1.7), (-2.4, -9.5, 1.3), (0, -4.1, 1.2)): moss_mound(x, y, r, .4, int(80 * r * r), g)
    for x, y, s in ((-7.4, -5.5, .85), (-6.2, -8.6, .8), (5.6, -9.8, .75), (8.2, -4, .8), (-1.8, -13, .8)): put(LIB['fern'][g.integers(4)], (x, y, ground(x, y)), rot(UP, g.uniform(0, 6)), s)
    for x, y, k in ((-9, -8, 1.7), (-12, -3, 1.6), (8.5, -9.5, 1.5), (12, -4, 1.6), (-6, -15, 1.4), (3, -17, 1.4)): put(LIB['fern'][g.integers(4)], (x, y, ground(x, y)), rot(UP, g.uniform(0, 6)), k)
    S = Soup()                                                           # grass at the foot of the tree
    for _ in range(420):
        a = g.uniform(-3.0, .1); r = 3.9 + abs(g.normal(0, .8)); b = np.array([r * math.cos(a), r * math.sin(a), 0]); b[2] = ground(b[0], b[1]); q = norm(np.array([math.cos(a), math.sin(a), 1.3]) + g.normal(0, .35, 3)); l = g.uniform(1.2, 2.8); s = np.linspace(0, 1, 7); S.add(*tube(b + q * (s * l)[:, None] - np.outer(s ** 2 * l * .45, UP), np.linspace(.022, .003, 7), 4), g.random())
    put(solo('grass', S.get(), 'moss')); world.forest(np.random.default_rng(4), lambda x, y: np.hypot(x, y) > 24 and not (-10 < x + (y + 0) * .7 < 10), (-90, 90, -90, 90), 26., .3)
def build_floor(sc, g, sky=False):
    near_floor((-10, 11, -5, 16)); far_floor(-.25); A = np.zeros(2); bare = lambda x, y: ((x - .55) / .62) ** 2 + ((y + .42) / .75) ** 2 < 1; mnd = lambda x, y: np.hypot(x + 1.0, y + .35) < 1.25; clear = lambda x, y: not bare(x, y) and not mnd(x, y) and not (abs(x) < .9 and y < -.7) and np.hypot(x, y) > .8
    if sky: clear = lambda x, y: True
    litter(2100, (-8, 9, -3, 14), g, clear, (.38, .72), 0., .34); litter(2600, (-30, 30, 13, 56), g, None, (.8, 1.3), 0., .3); 
    if sky:
        world.scatter('fern', 16, (-13, 13, 6, 12), g, (.5, .8), -.1); far(g, True); return
    moss_mound(-1.0, -.35, 1.25, .30, 330, g); moss_mound(-.75, -1.55, .60, .10, 90, g); moss_mound(1.9, .3, .8, .22, 90, g); moss_mound(-3.6, 1.2, 1.3, .35, 160, g); moss_mound(2.6, -1.0, .8, .2, 80, g)
    for x, y in zip(g.normal(.55, .30, 26), g.normal(-.42, .36, 26)): put(LIB['crumb'][g.integers(5)], (x, y, ground(x, y) + .02), rot(UP, g.uniform(0, 6)), g.uniform(.6, 1.))
    B = LIB['big']; z0 = float(ground(0, 0))
    for i, x, y, z, yaw, pit, rol, s in ((0, .30, .42, .34, 2.75, -.55, .35, 1.0), (1, .62, -.62, .16, -.12, .30, .1, .62), (2, -1.55, -1.25, .30, .55, .95, .5, .95), (3, 1.62, -.75, .10, -.35, 1.05, -.3, 1.05), (4, -.55, 1.05, .30, .7, .75, .2, .85), (5, 1.05, 1.15, .25, -.5, 1.0, .1, .95), (6, 1.75, 1.7, .25, .3, 1.15, .3, 1.), (7, -1.9, .9, .35, -.7, .8, 0, .9), (2, .3, 1.9, .2, .1, .9, -.4, .9), (0, -1.2, 2.2, .3, 1.2, .7, .3, .9), (5, 2.6, .8, .2, -.9, .8, .5, .95), (1, -2.5, -.4, .3, 2.2, .5, .3, .9), (6, .9, 2.6, .3, -.3, .9, .2, .95), (3, -.35, .62, .22, 2.0, .3, .5, .8), (0, .42, -1.05, .20, .10, .14, -.1, .66), (4, .98, -1.35, .22, .4, .25, .2, .7), (1, -.95, -1.32, .42, .35, .75, -.6, .85), (2, .95, .55, .30, .6, .6, .2, .8), (6, -.2, 1.5, .3, -.6, .8, .1, .9)): put((LIB['orange'][i % 6] if (i, x) in ((1, -.95), (3, 1.62), (7, -1.9), (5, 1.05)) else B[i]), (x, y, z0 + z), rot(UP, yaw) @ rot((1, 0, 0), pit * (.7 if y > .8 else 1)) @ rot((0, 1, 0), rol), s * (.68 if y > .8 else 1))
    for x, y, s, a in ((-1.7, 5.8, .50, .3), (2.2, 6.4, .48, 2.1), (.4, 9.5, .6, 1.), (-6, 8.5, .55, 4.), (6.8, 9.5, .6, 5.), (-3.8, 12, .6, 2.)): put(LIB['fern'][g.integers(4)], (x, y, ground(x, y)), rot(UP, a), s)
    world.scatter('broad', 120, (1.0, 8, 2.2, 11), g, (.32, .62), .02, lambda x, y: x + y * .25 > 1.9); world.scatter('broad', 40, (-9, 0, 5, 12), g, (.35, .65), .02)
    for x, y, s in ((-1.35, 3.0, .5), (-1.1, 3.25, .42), (-1.6, 3.5, .55), (-.4, 4.0, .4), (1.15, 4.9, .62), (1.45, 4.5, .4), (-2.2, 2.7, .4), (-.75, 3.5, .38)): put(LIB['shroom'][g.integers(4)], (x, y, ground(x, y) + .05), rot((1, 0, 0), g.normal(0, .15)), s)
    for x, y, a, s in ((-1.4, -.9, -.5, .55), (1.3, .2, .9, .5), (-.8, 1.6, 1.4, .6)): put(LIB['stick'][g.integers(5)], (x, y, ground(x, y) + .4), rot(UP, a) @ rot((1, 0, 0), .2), s)
    far(g)
def far(g, sky=False):
    if sky:
        for i, x, y, s, tl in ((0, -13, 17, .42, .05), (2, -20, 24, .55, .07), (1, -14, 36, .46, .02), (3, 17, 16, .55, -.13), (1, 23, 23, .6, -.1), (0, 24, 32, .7, -.05), (2, 13, 46, .30, 0), (3, -30, 14, .7, .10), (2, 33, 20, .8, -.1), (0, 9, 70, .27, 0), (3, -19, 56, .34, 0), (2, 22, 62, .36, 0)): put(LIB['tree'][i], (x, y, 0), rot((0, 1, 0), tl) @ rot(UP, i * 2. + x), s)
        world.forest(np.random.default_rng(3), lambda x, y: np.hypot(x, y) > 70 and abs(x) > 8, (-190, 190, 60, 300), 20., .8, (.20, .36))
    else:
        old = set(bpy.data.objects); world.forest(np.random.default_rng(3), lambda x, y: y > 26 and abs(x) > (4 if y < 60 else 0), (-190, 190, 26, 330), 17., .35, (.45, .8))
        for o in set(bpy.data.objects) - old: o.visible_shadow = False
def build_den(sc, g, outside):
    H = HOLE; th = np.linspace(0, 2 * np.pi, 520, endpoint=False); u = np.linspace(0, 1, 230); A, U = np.meshgrid(th, u); Z = -.6 + 9.6 * U; R = 5.2 * np.sqrt(np.clip(1 - (np.clip(Z - 4.5, 0, 9) / 4.8) ** 2, .0, 1)) + .02; R = R * (1 + .075 * geo.fbm(np.cos(A) * 3, np.sin(A) * 3, Z * .10, 4, True) + .03 * noise(np.cos(A) * 14, np.sin(A) * 14, Z * .35))
    V = np.stack([R * np.cos(A), R * np.sin(A), Z], -1).reshape(-1, 3); F = geo.grid_faces(230, 520, True); a0, b0 = 1.50, 1.90; edge = lambda a: 1 + .11 * noise(np.cos(a) * 1.6, np.sin(a) * 1.6, 3.) + .05 * noise(np.cos(a) * 6, np.sin(a) * 6, 1.); C = V[F].mean(1); dx, dz = C[:, 0] / a0, (C[:, 2] - H[2]) / b0; F = F[~((C[:, 1] > 0) & (np.hypot(dx, dz) / edge(np.arctan2(dz, dx)) < 1.10))]; put(mesh('hollow', V, F, 'earth'))
    a = np.linspace(0, 2 * np.pi, 260, endpoint=False); K, Aa = np.meshgrid(np.linspace(0, 1, 30), a, indexing='ij'); s = edge(Aa) * (1.0 + .32 * (1 - np.clip(K * 3, 0, 1)) ** 2 + .10 * np.clip(K * 2 - 1, 0, 1) ** 2) + .06 * noise(np.cos(Aa) * 5, np.sin(Aa) * 5, K * 4); put(mesh('mouth', np.stack([a0 * s * np.cos(Aa), 4.55 + K * 1.7, H[2] + b0 * s * np.sin(Aa)], -1).reshape(-1, 3), geo.grid_faces(30, 260, True), 'earth'))
    fl = lambda x, y: .16 * noise(np.asarray(x) * .8, np.asarray(y) * .8, 2) + .06 * geo.fbm(np.asarray(x) * 3, np.asarray(y) * 3, 2, 4) + .02 * (np.asarray(x) ** 2 + np.asarray(y) ** 2); xs = np.arange(-5.6, 5.6, .045); X, Y = np.meshgrid(xs, xs, indexing='ij'); put(mesh('bed', np.stack([X, Y, fl(X, Y)], -1).reshape(-1, 3), geo.grid_faces(len(xs), len(xs)), 'earth')); S = Soup()
    for _ in range(520):                                              # shavings and dry grass
        q = np.r_[g.normal(0, 2.0), g.normal(.3, 2.0)]; an = g.uniform(0, 6.28); d = np.array([math.cos(an), math.sin(an), g.normal(0, .10)]); n = 7; w = np.linspace(-.5, .5, n); ln = g.uniform(.15, .75); sd = np.array([-d[1], d[0], 0]); P = np.r_[q, float(fl(*q)) + g.uniform(.01, .12)] + d * (w * ln)[:, None] + sd * (g.normal(0, .8) * w ** 2 * ln)[:, None] + UP * (g.uniform(0, .5) * w ** 2)[:, None]; S.add(*tube(P, np.full(n, g.uniform(.005, .013)), 4), g.random())
    put(solo('straw', S.get(), 'straw'))
    for x, y in ((2.2, .2), (1.7, 1.9), (-2.6, 2.4), (-.6, 3.4), (.9, 3.7), (2.4, 3.1), (-1.5, 3.6), (1.8, -.6)): put(LIB['leaf'][g.integers(16)], (x, y, float(fl(x, y)) + .12), lay(norm(g.normal(0, .35, 3) + UP), g.uniform(0, 6)), g.uniform(.5, .8))
    N = hero.acorn()
    for x, y, z, tx, ty in ((.86, .42, .21, -.2, -.5), (1.16, .72, .22, .4, -.2), (.80, .92, .21, -.4, .3), (1.42, .36, .21, .5, -.4), (1.32, 1.12, .22, .2, .5), (1.04, .56, .52, .1, -.5), (1.70, 1.35, .21, .6, .1), (1.62, .85, .22, .3, .3), (.62, -.14, .20, .9, -.5)): ax = norm(np.array([-tx * .8, -.35 - .8 * abs(ty), -.8])); r, u_, _ = geo.frame(ax, (0, 1, 0)); setm(hero.group(N, 'store'), np.array([x, y, z + float(fl(x, y))]), np.stack([-r, u_, ax], 1) * 1.15)
    l = bpy.data.lights.new('fill', 'POINT'); l.energy = 190; l.color = (1, .80, .62); l.shadow_soft_size = 1.5; o = bpy.data.objects.new('fill', l); sc.collection.objects.link(o); o.location = (-1.5, -2.5, 5.2); o.visible_camera = False
    s = np.array(mats.SUN); side = norm(np.cross(s, [0, .2, 1.])); up = norm(np.cross(side, s)); S = Soup()                      # dust in the beam
    for q in np.linspace(-1.2, 1.2, 9): c0 = H + [0, .4, 0] + up * q * 1.05; w = 1.25 * math.sqrt(1 - (q / 1.4) ** 2); S.add(np.array([[c0 - s * 8.5 * i + side * w * k for k in (-1, 0, 1)] for i in np.linspace(0, 1, 6)]).reshape(-1, 3), geo.grid_faces(6, 3), [[i * .9 + .1, k] for i in np.linspace(0, 1, 6) for k in (0, .5, 1)])
    d2 = norm(np.array([.80, -.30, -.42])); a2 = np.array([.30, 0, .95])                                                      # the slanting beam beside the hole
    for q in np.linspace(-.3, .3, 4): c0 = H + [.6, -.75 + q, .1]; S.add(np.array([[c0 + d2 * 5.5 * i + a2 * (1.1 + .5 * i) * k for k in (-1, 0, 1)] for i in np.linspace(0, 1, 6)]).reshape(-1, 3), geo.grid_faces(6, 3), [[i * .55 + .3, k] for i in np.linspace(0, 1, 6) for k in (0, .5, 1)])
    o = put(solo('shafts', S.get(), 'shaft')); o.visible_shadow = o.visible_diffuse = o.visible_glossy = o.visible_transmission = False
    old = set(bpy.data.objects)
    if outside:
        l = bpy.data.lights.new('rim', 'AREA'); l.energy = 900; l.color = (1, .95, .84); l.size = 3.; o = bpy.data.objects.new('rim', l); sc.collection.objects.link(o); o.location = (.6, 8.6, 7.0); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Vector((.6, 3.6, 3.0)).to_track_quat('Z', 'Y'); o.visible_camera = False
        far_floor(-42); q = np.arange(-9, 9, .25); mossy(np.c_[q, 9.5 + .4 * np.sin(q / 2), 2.0 + .3 * np.sin(q / 1.7)], .8 + 0 * q, q, 'ledge', g, dens=110, cover=-.3)
        for x, y, z, d, k in ((-6, 17, 3.5, (1, .1, .1), 1.2), (6.5, 19, 6.5, (-1, .2, -.1), 1.3), (-8, 24, 8, (1, .3, 0), 1.6), (3, 22, -1.5, (-.6, .6, .5), 1.3), (-4, 26, -2, (.6, .4, .5), 1.5), (8, 30, 2, (-1, .1, .2), 1.8)): put(LIB['shoot'][g.integers(7)], (x, y, z), basis(norm(np.array(d, float)), g.uniform(-.5, .5)), k)
        for x in np.arange(-190, 191, 17.):
            for y in np.arange(38, 260, 17.): q = np.array([x, y]) + g.uniform(-7, 7, 2); (abs(q[0]) < 14 + q[1] * .75) and put(LIB['tree'][g.integers(4)], (*q, -42), rot(UP, g.uniform(0, 6)), g.uniform(.6, 1.))
    for o in set(bpy.data.objects) - old: o.visible_shadow = o.type != 'MESH'     # the sun reaches the hole

def build(shot):
    az, el = {2: (-150, 48), 3: (-48, 38), 4: (-48, 38), 5: (3, 27), 6: (4, 43)}.get(shot, (SUN_AZ, SUN_EL)); mats.FOGK = {1: .75, 5: .30}.get(shot, 1.); mats.FURK = {2: .50}.get(shot, 1.); a, e = math.radians(az), math.radians(el); mats.SUN = (math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)); g = np.random.default_rng(SEED + (3 if shot == 4 else shot)); T = [i / FPS for i in range(-1, int(SHOTS[shot][1] * FPS) + 2)]
    sc = world.reset(shot, {1: ('shoot', 'moss'), 6: ('ground', 'shoot')}.get(shot, ('ground',)), {1: 9., 2: 7.5, 3: 13., 4: 12., 5: 8., 6: 30.}[shot])
    {1: build_canopy, 2: build_trunk, 3: build_floor, 4: build_floor, 5: lambda s, q: build_floor(s, q, True), 6: lambda s, q: build_den(s, q, True)}[shot](sc, g); actors(shot, T, sc, g); return sc

# ------------------------------------------------------------------ animation
def setm(o, loc, R): m = np.eye(4); m[:3, :3] = R; m[:3, 3] = loc; o.matrix_world = Matrix(m.tolist())
def keyed(o, frames, Ms):
    """Writes one position, turn and size per frame."""
    o.rotation_mode = 'QUATERNION'; act = bpy.data.actions.new(o.name); o.animation_data_create().action = act; last = None; L, Q = [], []
    for M in Ms:
        l, q, s = Matrix(M.tolist()).decompose()
        if last is not None: q.make_compatible(last)
        last = q; L.append(l[:]); Q.append(q[:])
    o.scale = s; L, Q = np.array(L), np.array(Q); fr = np.array(frames, float)
    for path, D in (('location', L), ('rotation_quaternion', Q)):
        for i in range(D.shape[1]):
            fc = act.fcurve_ensure_for_datablock(o, path, index=i); fc.keyframe_points.add(len(fr)); fc.keyframe_points.foreach_set('co', np.c_[fr, D[:, i]].ravel()); fc.keyframe_points.foreach_set('interpolation', np.full(len(fr), 1, np.int32)); fc.update()
def M4(p, R): m = np.eye(4); m[:3, :3] = R; m[:3, 3] = p; return m
IRIS = {1: .30, 2: 1.1, 3: .34, 4: .60, 5: 4., 6: .32}
def actors(shot, T, sc, g):
    fn = SHOT[shot]; fr = [round(t * FPS) for t in T]; D = [fn(max(0., t)) for t in T]; cd = bpy.data.cameras.new('cam'); cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); sc.camera = cam; cd.sensor_width = 36; cd.lens = D[0][0].lens; cd.clip_start, cd.clip_end = .02, 3000; keyed(cam, fr, [M4(c.p, c.mat()) for c, _, _ in D]); cd.dof.use_dof = True; cd.dof.aperture_blades = 7
    for f, (c, _, _) in zip(fr, D): cd.dof.focus_distance = float(c.focus); cd.dof.keyframe_insert('focus_distance', frame=f)
    cd.dof.aperture_fstop = IRIS[shot]
    if D[0][1]:
        grip = shot in (4, 6)
        for i, s in enumerate((-1, 1)):
            h, f = hero.group(hero.paw(s, grip), 'hand'), hero.group(hero.forearm(s), 'arm'); mh, mf = [], []
            for t, (c, H, _) in zip(T, D): p, d, n = H[i]; mh.append(M4(p, basis(d, 0, n))); sh = {3: c.at(s * .42, -1.15, .25), 4: lerp(c.at(s * .42, -1.15, .25), c.at(s * .95, -1.35, .55), ss(t, .1, .8)), 6: c.at(s * .62, -1.30, .2)}.get(shot, c.at(s * .55, -1.05, -.2)); mf.append(M4(p, basis(norm(p - sh), 0, n)))
            z = .92 if grip else .62 if shot == 2 else 1.1; keyed(h, fr, [m @ np.diag([z] * 3 + [1]) for m in mh]); keyed(f, fr, [m @ np.diag([z, 1.05, z, 1]) for m in mf])
    if D[0][2] is not None: keyed(hero.group(hero.acorn(), 'acorn'), fr, [M4(*x[2]) @ np.diag([1.15] * 3 + [1]) for x in D])
    if shot == 6:                                                        # the bushy tail curls in beside the pile, then slips away
        ms = [M4([-1.55 - 3.2 * (1 - ss(t, 1.5, 2.7)), -1.75 + .06 * math.sin(t * 2.2), .55], rot(UP, .10 + .5 * (1 - ss(t, 1.5, 2.9)) + .05 * math.sin(t * 2.6)) @ rot((1, 0, 0), .12)) @ np.diag([.56] * 3 + [1]) for t in T]; keyed(hero.group(hero.tail(), 'tail'), fr, ms)
    if shot == 5:
        S = Soup(); w = np.linspace(0, 1, 12); hawk = []
        for sd in (-1, 1):
            ch = np.interp(w, [0, .3, .7, 1], [1.5, 1.75, 1.5, .25]); le = np.interp(w, [0, .4, 1], [.5, .95, .1]); V = np.r_[np.c_[sd * w * 5, le, .0 * w], np.c_[sd * w * 5, le - ch, 0 * w]]; q = np.arange(11); F = np.c_[q, q + 1, q + 13, q + 12]; W = Soup(); W.add(V, F)
            for i in range(5): x0 = sd * (3.7 + .28 * i); W.add([[x0, .1 - .1 * i, 0], [x0 + sd * .24, .1 - .1 * i, 0], [x0 + sd * (.55 + .1 * i), -1.4 + .28 * i, 0], [x0 + sd * (.3 + .1 * i), -1.5 + .28 * i, 0]], [[0, 1, 2, 3]])
            hawk.append((sd, put(solo('wing', W.get(), 'bird'))))
        P = np.array([[0, 1.5, 0], [0, 1.1, .05], [0, .2, .05], [0, -1.2, 0], [0, -1.9, 0]]); S.add(*tube(P, [.08, .32, .48, .25, .1], 12)); S.add([[-.25, -1.3, 0], [.25, -1.3, 0], [.85, -3., 0], [0, -3.2, 0], [-.85, -3., 0]], [[0, 1, 2, 3], [0, 3, 4, 4]]); body = put(solo('body', S.get(), 'bird')); hd = [norm(hawk_at(t + .05) - hawk_at(t - .05)) for t in T]; R = [basis(d, .12 * math.sin(t * 1.7)) for d, t in zip(hd, T)]; keyed(body, fr, [M4(hawk_at(t), r) @ np.diag([.85] * 3 + [1]) for t, r in zip(T, R)])
        for sd, o in hawk: keyed(o, fr, [M4(hawk_at(t), r @ rot((0, 1, 0), -sd * (.12 + .42 * math.sin(t * 9) * (1 - ss(t, 1.3, 1.7))))) @ np.diag([.85] * 3 + [1]) for t, r in zip(T, R)])
    loose(shot, T, fr, g, D)
def loose(shot, T, fr, g, D):
    """Leaves drifting down through the light."""
    n = {1: 26, 2: 4, 3: 5, 4: 5, 5: 4, 6: 0}[shot]; LN = SHOTS[shot][1]
    for i in range(n):
        t0 = g.uniform(0, LN); c = D[min(len(D) - 1, int(t0 * FPS) + 1)][0]; q = c.p + c.f * g.uniform(6, 30) + c.r * g.uniform(-9, 9) + UP * g.uniform(-1, 6); red = shot == 5 and i == 0
        if red: t0 = .9; q = np.array([1.5, 17., 17.])
        w = g.uniform(1.5, 3.); ph = g.uniform(0, 6); ax = norm(g.normal(size=3)); vz = g.uniform(2.2, 4.); R0 = basis(norm(g.normal(size=3))); ms = [M4(q + [1.1 * math.sin(w * t + ph) + .8 * (t - t0), .6 * math.cos(w * t * .8 + ph), -vz * (t - t0)], rot(ax, w * 1.3 * t + math.sin(w * t)) @ R0) @ np.diag([.85] * 3 + [1]) for t in T]
        if min(np.linalg.norm(m[:3, 3] - d[0].p) for m, d in zip(ms, D)) > (12 if shot == 5 else 2.6): me = LIB['leaf'][g.integers(16)]; me = me.copy() if red else me; red and (me.materials.clear(), me.materials.append(world.MAT['red'])); keyed(put(me), fr, ms)
