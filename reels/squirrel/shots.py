"""The six shots: where the camera, paws, acorn, tail and loose leaves are at any second."""
import bpy, math, numpy as np
from mathutils import Matrix
import geo, world, hero, mats
from geo import norm, noise, basis, rot
from world import lay, ground, path_x, log_x, log_top, LOG_Y, OAK, ACORN, LIB, put
from config import *
ss = lambda t, a, b: (lambda x: x * x * (3 - 2 * x))(min(1., max(0., (t - a) / (b - a))))
lerp = lambda a, b, k: np.asarray(a, float) * (1 - k) + np.asarray(b, float) * k
def wob(t, k, f=1.): return float(noise(t * f + k * 17.3, k * 3.1, .5))
CYC = STEPS_PER_SEC / 2.        # two paws, so two bounds a second
UP = np.array([0, 0, 1.])

class Cam:
    def __init__(s, p, f, up=UP, roll=0., lens=20, focus=3., fstop=2.8):
        s.p = np.asarray(p, float); r, u, f = geo.frame(f, up); R = rot(f, roll); s.r, s.u, s.f = R @ r, R @ u, f; s.lens, s.focus, s.fstop = lens, focus, fstop
    def at(s, r, u, f): return s.p + s.r * r + s.u * u + s.f * f
    def mat(s): return np.stack([s.r, s.u, -s.f], 1)

def gait(t, side, path, v, reach=2.5, near=.55, half=.42, lift=.75):
    """One front paw in a bounding run. path(d) gives (point, normal, forward) d units ahead of the eye."""
    ph = (t * CYC + (.0 if side < 0 else .14)) % 1.; st = .3
    if ph < st: q = ph / st; d = reach + (near - reach) * q; h = 0; pit = -.05 + .5 * max(0, q - .6)
    else: q = (ph - st) / (1 - st); d = lerp(near, reach, ss(q, .1, .92)); h = lift * math.sin(math.pi * q ** 1.25); pit = .7 * (1 - q) - .35 * math.sin(math.pi * q)
    P, N, F = path(d); R = norm(np.cross(F, N)); return P + R * side * half + N * (.10 + h), norm(F * math.cos(pit) - N * math.sin(pit) - R * side * .12), N
def bound(t):
    """Body motion in a run: rises between bounds, dips as the paws land."""
    a = 2 * math.pi * (t * CYC - .12); return math.sin(a), math.cos(a)

# ------------------------------------------------------------------ shots
def s1(t):
    v = 15.; y = -58 + v * t; J = 4.35; up, tilt = bound(t); sh = .02 + .02 * ss(t, 2, 4)
    if t < J:
        x, z = log_x(y) + .12 * math.sin(t * 6.3), log_top(y) + 1.15 + .26 * up; pitch = -.20 + .05 * tilt - .12 * ss(t, 3.7, 4.3)
        z -= .35 * ss(t, 4.05, 4.25) * (1 - ss(t, 4.25, 4.35))                    # crouch before the leap
    else:
        u = t - J; yj = -58 + v * J; y = yj + 19 * u; x = log_x(yj); z = log_top(yj) + 1.15 + 5.5 * u - 26 * u * u / 2; pitch = -.32 - .5 * u
    dx = log_x(y + 2) - log_x(y) if t < J else 0.; f = np.array([dx / 2 + .06 * wob(t, 1, 2), 1, math.tan(pitch)])
    c = Cam((x, y, z), f + np.array([wob(t, 2, 9), 0, wob(t, 3, 9)]) * sh, roll=.05 * math.sin(t * 6.28) + .03 * wob(t, 4, 3), lens=19, focus=6., fstop=2.2)
    def path(d): yy = min(y + d, LOG_Y[1] - .3); return np.array([log_x(yy), yy, log_top(yy) - .06]), UP, np.array([0, 1., 0])
    if t < J: H = [gait(t, s, path, v) for s in (-1, 1)]
    else: k = ss(t, J, J + .3); H = [(c.at(s * .42, -.62 + .12 * k, 1.35 + .3 * k), norm(c.f * .95 - c.u * (.1 + .3 * k)), c.u) for s in (-1, 1)]
    return c, H, None
EYE2 = lambda t: np.array([2.35 + .35 * ss(t, 1.0, 3.2), 18.6 + 1.6 * ss(t, .9, 1.35) + 1.9 * ss(t, 1.9, 2.6) + .85 * ss(t, 2.9, 4.), 0])
def acorn_rest():
    z = ground(*ACORN) + .70; return np.array([*ACORN, z]), basis(norm(np.array([.75, -.35, .25])), .4) @ rot((1, 0, 0), -math.pi / 2)
def s2(t):
    e = EYE2(t); hop = math.sin(math.pi * ss(t, .9, 1.35)) * .28 + math.sin(math.pi * ss(t, 1.9, 2.6)) * .16; dip = -.55 * math.exp(-t * 5) * math.cos(t * 11)
    sniff = .02 * math.sin(t * 22) * ss(t, 2.6, 2.8) * (1 - ss(t, 3.5, 3.8)); A, _ = acorn_rest()
    p = np.array([e[0], e[1], ground(e[0], e[1]) + 1.35 + hop + dip + sniff]); look = lerp(p + [.8, 9, -.6 + 1.6 * dip], A + [0, 0, .12], ss(t, .5, 1.3))
    c = Cam(p, look - p + np.array([wob(t, 1, 1.2), 0, wob(t, 2, 1.2)]) * .05, roll=.04 * wob(t, 3) + .1 * math.exp(-t * 6), lens=26, focus=lerp(9, np.linalg.norm(A - p), ss(t, .5, 1.2)), fstop=1.6); H = []
    for s in (-1, 1):
        lag = .10 * (s > 0); q = EYE2(max(0, t - lag)) ; hh = .28 * math.sin(math.pi * ss(t - lag, .9, 1.35)) + .25 * math.sin(math.pi * ss(t - lag, 1.9, 2.6)); P = np.array([q[0] + s * .62 + .1, q[1] + 1.95, 0]); P[2] = ground(P[0], P[1]) + .34 + hh; H.append((P, norm(np.array([-.12 * s, 1, -.12 - .3 * hh])), UP))
    return c, H, acorn_rest()
def s3(t):
    p0 = EYE2(4.); up = ss(t, 0, .9); p = np.array([p0[0], p0[1] - .15, ground(p0[0], p0[1]) + 1.35 + .28 * up + .01 * math.sin(t * 3)]); A, R0 = acorn_rest()
    go = ss(t, 3.35, 3.95); f = lerp(A - p, np.array([-.42, 1, -.10 + .03 * wob(t, 2)]), ss(t, .15, 1.1)); f = lerp(norm(f), norm(np.array([-.12, 1, .06])), ss(t, 3.2, 3.9))
    held = lambda k: Cam(p, f, lens=24)
    c = Cam(p, f, roll=.05 * wob(t, 5, .8), lens=24, focus=lerp(lerp(np.linalg.norm(A - p), 1.08, ss(t, .25, .95)), 45., ss(t, 3.3, 3.8)), fstop=1.9)
    spin = .5 + 2.6 * ss(t, 1.0, 3.1) + .1 * math.sin(t * 5); pos = lerp(A, c.at(.0 + .02 * wob(t, 6, 2), -.10 + .03 * math.sin(t * 2.2), 1.12), ss(t, .2, 1.05)); pos = lerp(pos, c.at(0, -.95, .55), go)
    tilt = norm(c.u * .95 - c.f * .22 + c.r * .18 * math.sin(t * 1.7)); r, u2, _ = geo.frame(tilt, c.f); RA = np.stack([r, u2, tilt], 1) @ rot((0, 0, 1), spin); k = ss(t, .1, .95); RA = np.array(Matrix(R0.tolist()).to_quaternion().slerp(Matrix(RA.tolist()).to_quaternion(), k).to_matrix())
    H = []
    for s in (-1, 1):
        reach = lerp(pos + np.array([s * .55, -.5, .1]), pos + c.r * s * .27 - c.u * .15 - c.f * .05, ss(t, .0, .28)); H.append((reach, norm(-c.r * s * .38 + c.f * .12 + c.u * .85), norm(c.r * s * .85 + c.u * .3 - c.f * .35)))
    return c, H, (pos, RA)
V4 = lambda t: 26.5 + 9 * t + 4.6 * t ** 2 * .72 + 0.
def s4(t):
    y = V4(t); v = 9 + 2 * 4.6 * .72 * t; x = path_x(y) + 2.4 * (1 - ss(y, 26, 60)); up, tilt = bound(t); sh = .02 + .05 * ss(t, 1, 5)
    end = ss(t, 4.7, 5.5); z = ground(x, y) + 1.55 + .34 * up; dx = (path_x(y + 3) - path_x(y)) / 3
    f = np.array([dx + wob(t, 2, 9) * sh, 1, -.17 + .05 * tilt + wob(t, 3, 9) * sh + .75 * end]); c = Cam((x, y, z), f, roll=-.35 * (path_x(y + 6) - 2 * path_x(y + 3) + path_x(y)) + .05 * math.sin(t * 6.28), lens=18, focus=7., fstop=2.2)
    def path(d): yy = y + d; xx = x + dx * d; return np.array([xx, yy, ground(xx, yy) + .22]), UP, norm(np.array([dx, 1., 0]))
    return c, [gait(t, s, path, v, 2.6) for s in (-1, 1)], None
BASE5 = float(ground(0, 146)); FRONT = [None]
def front_y(x, z):
    """How far out the bark is at this place on the climbing side."""
    v = FRONT[0]; i = np.argsort((v[:, 0] - x) ** 2 + (v[:, 2] - z) ** 2)[:6]; return float(v[i, 1].mean())
def s5(t):
    z0 = BASE5 + 5.5 + 31.0 * (.55 * t / 4 + .45 * ss(t, -.6, 3.5)); inn = ss(t, 3.35, 4.); x = OAK[0] + .55 + .5 * math.sin(t * 1.7) * (1 - inn); up, tilt = bound(t * 1.25); y = OAK[1] - 7.1 - 1.25 - .16 * up
    hc = HC[0]; p = np.array([x, y, z0]); p = lerp(p, [hc[0], OAK[1] - 6.6, hc[2] + .1], inn); f = lerp(np.array([.03 * wob(t, 1, 3), .10 + .03 * tilt, 1.]), np.array([0, 1., .02]), ss(t, 3.2, 3.8))
    c = Cam(p, f, up=lerp([0, -1., 0], [0, -.1, 1.], ss(t, 3.2, 3.8)), roll=.10 * math.sin(t * CYC * 1.25 * 3.14) * (1 - inn), lens=18, focus=5., fstop=2.8)
    def path(d): zz = p[2] + d; return np.array([x, front_y(x, zz) + .0, zz]), np.array([0, -1., 0]), UP
    return c, [gait(t * 1.25, s, path, 9, 2.4, .7, .45, .5) for s in (-1, 1)] if t < 3.4 else [(c.at(s * .5, -.7, 1.1), c.f, c.u) for s in (-1, 1)], None
HC = [None]
def pile(): h = HC[0]; return np.array([h[0] - .25, h[1] - 2.0, h[2] - 2.05])
def s6(t):
    h = HC[0]; e = np.array([h[0] + .25, h[1] + 2.6, h[2] - .1]); Q = pile(); br = .02 * math.sin(t * 2.4); T = Q + [.55, .55, .55]
    p = lerp(e + [0, -1.75, -.1], e + [0, -.9, .05], ss(t, 2.4, 4.6)) + [0, 0, br]; k = ss(t, 3.3, 4.8)
    f = lerp(norm(T + [0, 0, .1] - p), norm(h + [-.1, -7, -1.35] - p), k); f = norm(f + np.array([wob(t, 1, .7), 0, wob(t, 2, .7)]) * .03)
    c = Cam(p, f, roll=.04 * wob(t, 3, .6), lens=23, focus=lerp(np.linalg.norm(T - p), 26., ss(t, 4.2, 5.4)), fstop=1.8)
    d = ss(t, .5, 1.45); pos = lerp(T + [.0, .55, .75], T, d); axis = norm(np.array([.35, -.3, .85])); r, u2, _ = geo.frame(axis, (0, 1, 0)); R = np.stack([r, u2, axis], 1) @ rot((0, 0, 1), 1. + .5 * ss(t, .4, 1.5))
    H = []; away = ss(t, 1.75, 2.5); pat = .10 * abs(math.sin((t - 1.5) * 9)) * (1.45 < t < 2.0)
    for s in (-1, 1): g = pos + c.r * s * (.23 + .1 * away) - c.f * (.14 + 1.3 * away) + UP * (.02 + pat - 1.25 * away); H.append((g, norm(-c.r * s * .4 + c.f * .85 - UP * .15), norm(c.r * s * .7 + UP * .6 - c.f * .2)))
    return c, H, (pos, R)
SHOT = {1: s1, 2: s2, 3: s3, 4: s4, 5: s5, 6: s6}

# ------------------------------------------------------------------ building
def near_line(pts, r): 
    P = np.asarray(pts, float); return lambda x, y, m: np.min(np.hypot(P[:, 0] - x, P[:, 1] - y)) < r + m
def sun_clear(x0, y0, width=13., far=330.):
    s = np.array(mats.SUN[:2]); s /= np.linalg.norm(s); return lambda x, y: (lambda a, b: 0 < a < far and abs(b) < (width if a < 60 else 34))((x - x0) * s[0] + (y - y0) * s[1], (x - x0) * s[1] - (y - y0) * s[0])

def build(shot):
    az, el = {5: (-128, 34), 6: (190, 34)}.get(shot, (SUN_AZ, SUN_EL)); a, e = math.radians(az), math.radians(el); mats.SUN = (math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e))
    sc = world.reset(shot); g = np.random.default_rng(SEED + shot); f0, f1 = 0, int(SHOTS[shot][1] * FPS); T = [i / FPS for i in range(f0 - 1, f1 + 2)]
    ys = np.arange(-90, 160, 4.); line = np.c_[np.where(ys < 12, log_x(ys), path_x(ys)), ys]; cor = near_line(line, 4.)
    lanes = {2: [(3, 25)], 3: [(3, 25)], 1: [(2, y) for y in (-44, -14, 6)], 4: [(0, y) for y in (40, 75, 105, 140)], 5: [(0, 150)], 6: [(OAK[0], OAK[1] - 6)]}[shot]; L = [sun_clear(x, y) for x, y in lanes]
    def corridor(x, y, m): return cor(x, y, m) or any(q(x, y) for q in L) or (shot == 6 and y < OAK[1] and abs((x - OAK[0]) - (y - OAK[1]) * math.tan(math.radians(10))) < 11 and m > 7)
    if shot in (4, 5, 6): HC[0] = np.array([OAK[0], OAK[1], world.HOLE_Z + BASE5])
    if shot == 5: v, f, uv, hc, P = oak = world.oak_with_hole(); HC[0] = hc; FRONT[0] = v[(v[:, 1] < OAK[1] - 3) & (abs(v[:, 0] - OAK[0]) < 2.5)]
    views = [(c.p[:2], c.f[:2]) for c in (SHOT[shot](t)[0] for t in T[1:-1:4])]; S2 = norm(np.array(mats.SUN[:2]))
    def eyes(p):
        best, seen = 1e9, shot == 5
        for q, f in views:
            d = p - q; r = np.hypot(*d); best = min(best, r); a = d @ S2
            seen |= (d @ norm(f) > r * .62 and r < 380) or r < 40 or (0 < a < 210 and abs(d[0] * S2[1] - d[1] * S2[0]) < 45)
        return best, seen
    world.forest(np.random.default_rng(SEED), corridor, eyes); wide = lambda x, y: abs(x - path_x(y)) > 5
    if shot in (1, 2, 3, 4):
        yr = {1: (-64, 40), 2: (12, 80), 3: (14, 80), 4: (18, 172)}[shot]; world.build_ground(*yr); clear = (lambda x, y: np.hypot(x - ACORN[0], y - ACORN[1]) < .62 or (abs(x - 2.9) < 1.5 and 19 < y < 24.7)) if shot in (2, 3) else None
        if shot == 1: world.litter(lambda y: 2 + 0 * y, *yr, 22, 1.0, g, None, 1.15)
        else: world.litter(lambda y: path_x(y) + 2 * (y < 50), yr[0], min(yr[1], 60) if shot < 4 else yr[1], 9, 2.4 if shot < 4 else 1.7, g, clear); world.litter(lambda y: 0 * y, *yr, 34, .45, g, clear, 1.2)
        off = lambda x, y: abs(x - path_x(y)) > 3.2 and np.hypot(x - 3, y - 23) > 3.6 and np.hypot(x - OAK[0], y - OAK[1]) > 9
        sl = sun_clear(3.6, 22.5, 4.2, 17); L1 = lambda x, y: not (shot in (2, 3) and sl(x, y)) and off(x, y) and not (y < 11 and abs(x - log_x(y)) < 3.5); n = (yr[1] - yr[0]) / 100
        world.scatter('fern', int(130 * n), (-30, 30, *yr), g, (.55, 1.05), -.1, L1, .12); world.scatter('clover', int(420 * n), (-14, 16, *yr), g, (.7, 1.25), .1, L1); world.scatter('stick', int(300 * n), (-14, 16, *yr), g, (.5, 1.4), .2, None if shot != 2 else L1); world.scatter('shroom', int(70 * n), (-12, 14, *yr), g, (.45, .9), .05, L1)
        for _ in range(int(26 * n)):                      # mossy cushions on the ground
            x, y = g.uniform(-13, 15), g.uniform(*yr)
            if L1(x, y): moss_patch(x, y, g.uniform(.6, 1.7), 70, g)
        if shot in (1, 4): world.scatter('fern', 150, (-75, -26, yr[0], yr[1] + 40), g, (.8, 1.4), -.1); world.scatter('fern', 70, (26, 60, yr[0], yr[1] + 40), g, (.8, 1.4), -.1)
    if shot in (2, 3):
        moss_patch(*(ACORN + [-.15, .15]), 1.15, 190, g, .16); moss_patch(1.2, 22.4, 1.2, 150, g, .12); moss_patch(4.6, 27.5, 1.3, 120, g)
        for x, y, s in ((4.4, 31.5, .62), (7.6, 30.5, .72), (-3.6, 25, .45), (9.2, 28, .6), (3.2, 37, .8)): put(LIB['fern'][g.integers(4)], (x, y, ground(x, y)), rot(UP, g.uniform(0, 6)), s)
        for x, y, s in ((4.5, 26.4, .62), (4.95, 26.9, .42), (6.3, 27.6, .7), (5.9, 25.2, .4)): put(LIB['shroom'][g.integers(3)], (x, y, ground(x, y) + .1), rot((1, 0, 0), .08), s)
        for x, y in ((4.3, 24.2), (5., 25.7), (5.4, 27.4)): put(LIB['clover'][g.integers(4)], (x, y, ground(x, y) + .15), rot(UP, g.uniform(0, 6)), .8)
        for x, y, z, a, b in ((4.15, 23.0, .45, -.7, 1.0), (3.75, 25.6, .4, -.2, .8), (2.0, 25.9, .45, .6, .9)): put(LIB['leaf'][g.integers(14)], (x, y, ground(x, y) + z * .55), rot(UP, a) @ rot((1, 0, 0), b), 1.05)
    if shot in (1, 2, 3):
        y_, V = world.build_log()
        if shot == 1:
            world.log_moss(V, y_, -60, 9, 95, g)
            for y in np.arange(-58, 6, 1.0):              # a few leaves stuck to the log
                j = int(g.normal(30, 9)) % 120; q = V[np.searchsorted(y_, y), j]; N = norm(q - [log_x(y), y, world.log_z(y)]); put(LIB['leaf'][g.integers(14)], q + N * .2, lay(N + g.normal(0, .3, 3), g.uniform(0, 6)), g.uniform(.6, 1.))
            for y, sd, h, s in ((-41, -1, 2.6, 1.), (-30, 1, 2.2, 1.), (-18, -1, 3.0, 1.1), (-8, 1, 2.4, 1.), (0, -1, 2.0, .9), (-52, 1, 2.3, 1.)): put(LIB['spray'][g.integers(3)], (log_x(y) + sd * 8.7, y, log_top(y) + h + .5), basis(norm(np.array([-sd, .1, -.12])), g.uniform(-.3, .3)), s)
    if shot in (4, 5):
        v, f, uv, hc, P = oak if shot == 5 else world.oak_with_hole(); put(world.mesh('oak', v, f, 'oak', uv)); HC[0] = hc; FRONT[0] = v[(v[:, 1] < OAK[1] - 3) & (abs(v[:, 0] - OAK[0]) < 2.5)]; crown(g, P)
        k = 0
        if shot == 5:
            y0 = v[:, 1] < OAK[1] - 2; idx = np.flatnonzero(y0 & (v[:, 2] > BASE5) & (v[:, 2] < BASE5 + 60)); N0 = np.array([0, -1, 0.])
            for i in g.choice(idx, 9000):
                p = v[i]; e = np.hypot((p[0] - hc[0]) / 2.6, (p[2] - hc[2]) / 3.4)
                if noise(p[0] * .3, p[2] * .11, 4) + .25 * noise(p[0], p[2] * .5, 9) < .16 or e < 1.35: continue
                N = norm(np.array([p[0] - OAK[0], p[1] - OAK[1], 0])); put(LIB['moss'][g.integers(8)], p, lay(N * .8 + [0, 0, .35], g.uniform(0, 6)), g.uniform(.5, 1.05))
            world.build_ground(130, 170)
            for z, sd in ((16, -1), (22, 1), (30, -1), (34, 1.1), (46, -.9)): put(LIB['spray'][g.integers(3)], (OAK[0] + sd * 6.4, OAK[1] - 8.6, BASE5 + z), basis(norm(np.array([-sd * .8, -.1, .35]))), .95)
    if shot == 6: build_hollow(sc, g)
    if shot in (1, 2, 4): world.shafts(g, 16, {1: (-34, 6, -40, 60), 2: (-20, 10, 34, 70), 4: (-34, 10, 45, 150)}[shot])
    actors(shot, T, sc, g); return sc

def crown(g, P):
    """Branches and leaves above the climb."""
    wood, tips = geo.tree(77, 150, 6., .42, 700); a, b, c, r = wood.get(); keep = np.hypot(a[:, 0], a[:, 1]) > 0; tws = [geo.twig(700 + k, 13, 5) for k in range(6)]; lv = geo.Soup()
    for p, d in tips:
        w, l = tws[g.integers(6)]; B = basis(d, g.uniform(0, 6.28)).T; q = l.get(); lv.add(q[0] @ B * 1.2 + p, q[1], q[2], np.modf(q[3] + g.random() * .3)[0])
    o = [OAK[0], OAK[1], BASE5 - 2]; put(world.mesh('crownw', a * [.93, .93, 1], b, 'bark', c), o); a, b, c, r = lv.get(); put(world.mesh('crownl', a, b, 'canopy', c, r), o)

def moss_patch(x, y, rad, n, g, lift=.0):
    for _ in range(n):
        a, r = g.uniform(0, 6.28), rad * g.random() ** .5; px, py = x + r * math.cos(a), y + r * math.sin(a); d = (1 - (r / rad) ** 2) * .3; N = norm(np.array([math.cos(a) * r / rad * .5, math.sin(a) * r / rad * .5, 1]))
        put(LIB['moss'][g.integers(8)], (px, py, ground(px, py) + d + lift - .06), lay(N, g.uniform(0, 6.28)), g.uniform(.75, 1.3))

def build_hollow(sc, g):
    """Inside of the oak: rough walls, the hole, a bed of leaves and the winter store."""
    HC[0] = np.array([OAK[0], OAK[1], world.HOLE_Z + BASE5]); h = HC[0]; world.build_ground(60, 150)
    th = np.linspace(0, 2 * np.pi, 460, endpoint=False); zs = np.arange(-5, 11, .07); A, Z = np.meshgrid(th, zs); R = 5.0 + .5 * geo.fbm(np.cos(A) * 2, np.sin(A) * 2, Z * .12, 4, True) + .25 * noise(np.cos(A) * 5, np.sin(A) * 5, Z * .3) - .02 * (Z - 1) ** 2 * (Z > 1)
    V = np.stack([h[0] + R * np.cos(A), h[1] + R * np.sin(A), h[2] + Z], -1).reshape(-1, 3); F = geo.grid_faces(len(zs), 460, True)
    edge = lambda a: 1 + .13 * noise(np.cos(a) * 1.6, np.sin(a) * 1.6, 3.) + .05 * noise(np.cos(a) * 6, np.sin(a) * 6, 1.)
    C = V[F].mean(1); dx, dz = (C[:, 0] - h[0]) / 1.75, (C[:, 2] - h[2] - .1) / 2.35; e = np.hypot(dx, dz) / edge(np.arctan2(dz, dx)); F = F[~((C[:, 1] < h[1]) & (e < 1.12))]
    put(world.mesh('hollow', V, F, 'rotwood'))
    a = np.linspace(0, 2 * np.pi, 220, endpoint=False); k = np.linspace(0, 1, 26); K, Aa = np.meshgrid(k, a, indexing='ij'); s = edge(Aa) * (1 + .30 * (1 - np.clip(K * 3.3, 0, 1)) ** 2 + .22 * np.clip(K * 3 - 2, 0, 1) ** 2) + .05 * noise(np.cos(Aa) * 4, np.sin(Aa) * 4, K * 3)
    put(world.mesh('mouth', np.stack([h[0] + 1.75 * s * np.cos(Aa), h[1] - 4.5 - K * 2.6 + .1 * noise(np.cos(Aa) * 3, np.sin(Aa) * 3, 5.), h[2] + .1 + 2.35 * s * np.sin(Aa)], -1).reshape(-1, 3), geo.grid_faces(26, 220, True), 'rotwood'))
    r = np.linspace(0, 5.6, 60); Rr, Aa = np.meshgrid(r, a, indexing='ij'); X, Y = h[0] + Rr * np.cos(Aa), h[1] + Rr * np.sin(Aa); fl = lambda x, y: h[2] - 2.35 + .22 * noise(x * .9, y * .9, 2) + .05 * noise(x * 5, y * 5, 2) + .02 * np.hypot(x - h[0], y - h[1]) ** 2
    put(world.mesh('bed', np.stack([X, Y, fl(X, Y)], -1).reshape(-1, 3), geo.grid_faces(60, 220, True), 'rotwood'))
    # dry grass and shredded bark
    S = geo.Soup()
    for _ in range(2600):
        q = np.r_[h[0] + g.normal(0, 2.1), h[1] - 1.2 + g.normal(0, 2.2)]; an = g.uniform(0, 6.28); d = np.array([math.cos(an), math.sin(an), g.normal(0, .12)]); n = 7; u = np.linspace(-.5, .5, n); ln = g.uniform(.4, 1.5); cv = g.normal(0, .5); sd = np.array([-d[1], d[0], 0])
        P = np.r_[q, fl(*q) + g.uniform(.02, .24)] + d * (u * ln)[:, None] + sd * (cv * u ** 2 * ln)[:, None] + np.array([0, 0, 1]) * (g.uniform(-.1, .4) * u ** 2)[:, None]; S.add(*geo.tube(P, np.full(n, g.uniform(.008, .022)), 4), g.random())
    a_, b_, c_, r_ = S.get(); put(world.mesh('straw', a_, b_, 'straw', c_, r_))
    for _ in range(60): x, y = h[0] + g.normal(0, 2.4), h[1] - .6 + g.normal(0, 2.3); put(LIB['leaf'][g.integers(14)], (x, y, fl(x, y) + .12), lay(norm(g.normal(0, .3, 3) + [0, 0, 1]), g.uniform(0, 6)), g.uniform(.6, 1.)) if np.hypot(x - pile()[0], y - pile()[1]) > .9 else None
    Q = pile(); done = []; A_ = hero.acorn(); T = Q + [.55, .55, .55]
    for lay_, (n, rad) in enumerate(((11, .82), (6, .48), (2, .2))):
        for i in range(n):
            an = i * 6.283 / n + lay_ * .5 + g.normal(0, .1); p = Q + [rad * math.cos(an), rad * math.sin(an), .02 + .27 * lay_]; ax = norm(g.normal(size=3) * [1, 1, .4])
            r1, u1, _ = geo.frame(ax); m = hero.group(A_, 'store'); setm(m, p, np.stack([r1, u1, ax], 1) * 1.25)
    for x, y, z, dx, dz, s_ in ((-5.2, -13, 4.2, 1, -.25, 1.), (5.6, -15, 4.6, -1, -.3, 1.), (-7, -22, -1.5, 1, .25, 1.2), (8, -26, -2.5, -1, .3, 1.3), (-2, -30, 9.5, .3, -.9, 1.3), (5, -36, 3., -1, .1, 1.5)):
        put(LIB['spray'][g.integers(3)], h + [x, y, z], basis(norm(np.array([dx, .1, dz])), g.uniform(-.4, .4)), s_)
    A = sc.objects['sun']; A.data.energy = 34; A.data.angle = .03; l = bpy.data.lights.new('bounce', 'POINT'); l.energy = 950; l.color = (1, .82, .62); l.shadow_soft_size = 1.6; o = bpy.data.objects.new('bounce', l); sc.collection.objects.link(o); o.location = h + [.6, .5, 3.6]; o.visible_camera = o.visible_glossy = False
    for w in (Q + [.6, .4, 0],): pass
    b = h + np.array([0, -4.6, .2]); s = np.array(mats.SUN); side = norm(np.cross(s, [0, .2, 1.])); S = geo.Soup()   # the beam through the hole
    for q in np.linspace(-1.2, 1.2, 9):
        up = norm(np.cross(side, s)); c0 = b + up * q * 1.4; w = 1.5 * math.sqrt(1 - (q / 1.45) ** 2); u = np.linspace(0, 1, 6); VV = np.array([[c0 + s * 1. - s * 8.5 * i + side * w * k for k in (-1, 0, 1)] for i in u]).reshape(-1, 3); S.add(VV, geo.grid_faces(6, 3), [[i * .9 + .1, k] for i in u for k in (0, .5, 1)])
    a_, b_, c_, r_ = S.get(); o = put(world.mesh('shafts', a_, b_, 'shaft', c_)); o.visible_shadow = o.visible_diffuse = o.visible_glossy = o.visible_transmission = False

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

def actors(shot, T, sc, g):
    fn = SHOT[shot]; fr = [round(t * FPS) for t in T]; D = [fn(max(0., t) if t < 0 else t) for t in T]
    cd = bpy.data.cameras.new('cam'); cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); sc.camera = cam; cd.sensor_width = 36; cd.lens = D[0][0].lens; cd.clip_start, cd.clip_end = .02, 3000; keyed(cam, fr, [M4(c.p, c.mat()) for c, _, _ in D])
    cd.dof.use_dof = True; cd.dof.aperture_blades = 7
    for f, (c, _, _) in zip(fr, D): cd.dof.focus_distance = float(c.focus); cd.dof.keyframe_insert('focus_distance', frame=f)
    cd.dof.aperture_fstop = D[0][0].fstop * {1: .16, 2: .3, 3: .4, 4: .2, 5: .2, 6: .35}[shot]          # lens iris scaled to a squirrel's eye
    grip = shot in (3, 6); k = 1.
    for i, s in enumerate((-1, 1)):
        h, f = hero.group(hero.paw(s, grip), 'hand'), hero.group(hero.forearm(s), 'arm'); mh, mf = [], []
        for c, H, _ in D:
            p, d, n = H[i]; mh.append(M4(p, basis(d, 0, n)))
            sh = {3: c.at(s * .8, -1.7, .25), 5: c.at(s * .5, -.9, -.4), 6: c.at(s * .85, -1.35, .0)}.get(shot, c.at(s * .52, -.95, -.35)); mf.append(M4(p, basis(norm(p - sh), 0, n)))
        z = .8 if grip else 1.; keyed(h, fr, [m @ np.diag([z * 1.12] * 3 + [1]) for m in mh]); keyed(f, fr, [m @ np.diag([z * .8, z, z * .8, 1]) for m in mf])
    if D[0][2] is not None: a = hero.group(hero.acorn(), 'acorn'); keyed(a, fr, [M4(*x[2]) @ np.diag([1.18] * 3 + [1]) for x in D])
    if shot == 6:
        tl = hero.group(hero.tail(), 'tail'); Q = pile(); ms = []
        for t in T: k = ss(t, 2.0, 3.7); ms.append(M4(Q + lerp([6.5, 2.6, -.1], [.15, -.3, -.22], k), rot(UP, 1.2 - 1.25 * k + .05 * math.sin(t * 2)) @ rot((1, 0, 0), .15)) @ np.diag([.62] * 3 + [1]))
        keyed(tl, fr, ms)
    loose(shot, T, fr, g, D)

def loose(shot, T, fr, g, D):
    """Falling leaves everywhere, and leaves kicked up by the paws in the dash."""
    n = {1: 34, 2: 9, 3: 9, 4: 30, 5: 14, 6: 8}[shot]; L = SHOTS[shot][1]
    for i in range(n):
        t0 = g.uniform(0, L); c = D[min(len(D) - 1, int(t0 * FPS) + 1)][0]; q = c.p + c.f * g.uniform(5, 26) * [1, 1, 0 if shot != 5 else 1] + c.r * g.uniform(-9, 9) + UP * g.uniform(-1, 6)
        if shot == 6: q = HC[0] + [g.uniform(-3, 3), -g.uniform(14, 26), g.uniform(0, 6)]
        w = g.uniform(1.5, 3.5); ph = g.uniform(0, 6); ax = norm(g.normal(size=3)); vz = g.uniform(2.2, 4.); R0 = basis(norm(g.normal(size=3))); 
        ms = [M4(q + [1.1 * math.sin(w * t + ph) + .8 * (t - t0), .6 * math.cos(w * t * .8 + ph), -vz * (t - t0)], rot(ax, w * 1.3 * t + math.sin(w * t)) @ R0) * np.array([[.85] * 3 + [1]] * 3 + [[1] * 4]) for t in T]
        if min(np.linalg.norm(m[:3, 3] - d[0].p) for m, d in zip(ms, D)) > 2.6: keyed(put(LIB['leaf' if i % 3 else 'hero'][g.integers(5)]), fr, ms)   # none may cover the lens
    if shot != 4: return
    for b in range(int(L * CYC)):
        for s in (-1, 1):
            tl = (b + (0 if s < 0 else -.14)) / CYC
            if tl < .1: continue
            c = s4(tl)[0]; sp = 9 + 6.6 * tl
            for _ in range(7):
                p0 = c.p + [s * .8 + g.normal(0, .35), g.uniform(1.8, 3.6), 0]; p0[2] = ground(p0[0], p0[1]) + .2; v0 = np.array([s * g.uniform(2, 7), sp * g.uniform(.55, 1.15), g.uniform(2.5, 8)]); ax = norm(g.normal(size=3)); w = g.uniform(5, 16); R0 = lay(norm(g.normal(0, .4, 3) + UP), g.uniform(0, 6)); s_ = g.uniform(.45, .95); ms = []
                for t in T:
                    u = max(0., t - tl - .04); dr = 2.6; e = (1 - math.exp(-dr * u)) / dr; q = p0 + v0 * e; q[2] = p0[2] + v0[2] * e - 3.4 * (u - e); floor = ground(q[0], q[1]) + .2; q[2] = max(q[2], floor); ms.append(M4(q, rot(ax, w * e * 1.6) @ R0 * s_))
                keyed(put(LIB['leaf'][g.integers(14)]), fr, ms)
