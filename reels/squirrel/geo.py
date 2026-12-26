"""Shapes made from numbers: noise, tubes, leaves, ferns, moss, bark."""
import numpy as np, math
from config import SEED
R = np.random.default_rng(SEED)
_p = np.random.default_rng(3).permutation(256); _p = np.concatenate([_p, _p, _p])
_g = np.random.default_rng(4).normal(size=(256, 3)); _g /= np.linalg.norm(_g, axis=1)[:, None]

def noise(x, y, z=0.0):
    x, y, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float), np.asarray(z, float))
    xi, yi, zi = np.floor(x).astype(int), np.floor(y).astype(int), np.floor(z).astype(int)
    xf, yf, zf = x - xi, y - yi, z - zi
    f = lambda t: t * t * t * (t * (t * 6 - 15) + 10)
    u, v, w = f(xf), f(yf), f(zf)
    def g(a, b, c):
        h = _g[_p[_p[_p[(xi + a) & 255] + ((yi + b) & 255)] + ((zi + c) & 255)]]
        return h[..., 0] * (xf - a) + h[..., 1] * (yf - b) + h[..., 2] * (zf - c)
    l = lambda a, b, t: a + (b - a) * t
    return l(l(l(g(0,0,0), g(1,0,0), u), l(g(0,1,0), g(1,1,0), u), v),
             l(l(g(0,0,1), g(1,0,1), u), l(g(0,1,1), g(1,1,1), u), v), w) * 1.6

def fbm(x, y, z=0.0, o=4, ridge=False):
    s, a, k = 0, 1.0, 1.0
    for i in range(o):
        n = noise(np.asarray(x) * k + 9.1 * i, np.asarray(y) * k - 3.7 * i, np.asarray(z) * k + 5.3 * i)
        s = s + a * ((1 - 2 * np.abs(n)) if ridge else n)
        a *= .5; k *= 2.03
    return s

def norm(v):
    v = np.asarray(v, float); return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)

def frame(d, up=(0, 0, 1)):
    """right, up, forward for a direction"""
    d = norm(d); up = np.asarray(up, float)
    if abs(d @ up) > .98: up = np.array([0, 1., 0]) if abs(d[1]) < .9 else np.array([1., 0, 0])
    r = norm(np.cross(d, up)); return r, np.cross(r, d), d

class Soup:
    """Collects many pieces into one mesh, with a per-piece random value and uv."""
    def __init__(s): s.v, s.f, s.uv, s.r, s.n = [], [], [], [], 0
    def add(s, v, f, uv=None, r=0.5):
        v = np.asarray(v, float); f = np.asarray(f, int)
        if f.shape[1] == 3: f = np.c_[f, f[:, 2]]
        s.v.append(v); s.f.append(f + s.n); s.n += len(v)
        s.uv.append(np.zeros((len(v), 2)) if uv is None else np.asarray(uv, float))
        s.r.append(np.full(len(v), r) if np.isscalar(r) else np.asarray(r))
    def get(s): return np.concatenate(s.v), np.concatenate(s.f), np.concatenate(s.uv), np.concatenate(s.r)

def grid_faces(nu, nv, wrap=False):
    i, j = np.meshgrid(np.arange(nu - 1), np.arange(nv if wrap else nv - 1), indexing='ij')
    a = i * nv + j; b = i * nv + (j + 1) % nv
    return np.stack([a, b, b + nv, a + nv], -1).reshape(-1, 4)

def tube(P, rad, seg=8, disp=None):
    """Tube along points P. disp(theta, dist) adds to the radius."""
    P = np.asarray(P, float); n = len(P); rad = np.broadcast_to(rad, n)
    T = norm(np.gradient(P, axis=0)); r, u, _ = frame(T[0]); Rr, Uu = [], []
    for t in T:
        r = norm(r - t * (r @ t)); Rr.append(r); Uu.append(np.cross(t, r))
    Rr, Uu = np.array(Rr), np.array(Uu)
    th = np.linspace(0, 2 * np.pi, seg, endpoint=False)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    TH, SS = np.meshgrid(th, s); rr = rad[:, None] * np.ones_like(TH)
    if disp is not None: rr = rr + disp(TH, SS, rr)
    V = P[:, None] + rr[..., None] * (np.cos(TH)[..., None] * Rr[:, None] + np.sin(TH)[..., None] * Uu[:, None])
    return V.reshape(-1, 3), grid_faces(n, seg, True), np.stack([TH / 6.283, SS], -1).reshape(-1, 2)

def oak_leaf(L=1.2, W=.42, lobes=3.6, rows=60, cols=9, seed=0, curl=.5, bend=.4, wrinkle=.05):
    """An oak leaf: a grid from stalk to tip whose edge is cut into round lobes."""
    g = np.random.default_rng(seed)
    s = np.linspace(0, 1, rows); v = np.linspace(-1, 1, cols)
    env = np.sin(np.pi * np.clip(s, 0, 1) ** 1.25) ** .75
    ph = g.uniform(0, 6.28, 2) * .15
    def side(p, k):
        lob = .5 + .5 * np.cos(2 * np.pi * (lobes + .9) * s ** .92 + 2.2 + p)
        return W * env * (.26 + .80 * lob ** .55) * (.55 + .6 * s) * 1.15 * (1 + .10 * np.sin(5 * s + k)) + .012
    wl, wr = side(ph[0], g.uniform(0, 6)), side(ph[1], g.uniform(0, 6))
    S, Vv = np.meshgrid(s, v, indexing='ij')
    w = np.where(Vv < 0, wl[:, None], wr[:, None])
    x = Vv * w; y = S * L + .34 * np.abs(x)          # lobes lean to the tip
    o = seed * 3.7
    z = curl * (x / W) ** 2 * .22 * (1 + .6 * np.sin(6 * S + o)) + bend * (S - .4) ** 2 * L * .7
    z = z + wrinkle * noise(x * 5 + o, y * 5, o) * 2 + wrinkle * 1.2 * np.abs(np.sin(9 * S * np.pi * .8)) * np.abs(Vv)
    a = g.uniform(-.7, .7) * (S - .3); x, z = x * np.cos(a) - z * np.sin(a) * np.sign(1), z * np.cos(a) + x * np.sin(a)
    V = np.stack([x, y, z], -1).reshape(-1, 3); F = grid_faces(rows, cols)
    uv = np.stack([S, Vv * w / W * .5 + .5], -1).reshape(-1, 2)
    sp = np.linspace(0, 1, 6); P = np.c_[.03 * np.sin(sp * 3), -sp * .32 * L, .05 * sp ** 2 + z.reshape(rows, cols)[0, cols // 2]]
    tv, tf, tu = tube(P, np.linspace(.013, .02, 6), 5)
    return np.r_[V, tv], np.r_[F, tf + len(V)], np.r_[uv, np.c_[np.full(len(tv), .5), np.full(len(tv), .5)]]

def small_leaf(L=1., W=.36, seed=0, rows=9):
    """Low detail lobed leaf for the canopy."""
    g = np.random.default_rng(seed); s = np.linspace(0, 1, rows)
    w = W * np.sin(np.pi * s ** 1.2) ** .8 * (.62 + .38 * np.cos(2 * np.pi * 2.6 * s + 2.6)) + .01
    c = g.uniform(.1, .5)
    V = np.concatenate([np.c_[-w, s * L + .1 * w, c * w], np.c_[0 * s, s * L, -.3 * c * s ** 2], np.c_[w, s * L + .1 * w, c * w]])
    q = np.arange(rows - 1)
    F = np.r_[np.c_[q, q + rows, q + rows + 1, q + 1], np.c_[q + rows, q + 2 * rows, q + 2 * rows + 1, q + rows + 1]]
    uv = np.concatenate([np.c_[s, .5 - w / W / 2], np.c_[s, 0 * s + .5], np.c_[s, .5 + w / W / 2]])
    return V, F, uv

def rot(ax, a):
    ax = norm(ax); K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]])
    return np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * K @ K

def basis(d, roll=0, up=(0, 0, 1)):
    r, u, f = frame(d, up); M = np.stack([r, f, u], 1)     # local y goes along d
    return M @ rot((0, 1, 0), roll)

def twig(seed, n=13, L=5.0, leaf=1.15):
    """A small branch end with leaves on it."""
    g = np.random.default_rng(seed); wood, lv = Soup(), Soup()
    def stem(p, d, ln, r):
        pts = [p]
        for i in range(6): d = norm(d + g.normal(0, .16, 3)); pts.append(pts[-1] + d * ln / 6)
        wood.add(*tube(pts, np.linspace(r, r * .35, 7), 5)); return np.array(pts), d
    P, d = stem(np.zeros(3), np.array([0, 1., 0]), L, .055)
    ends = [(P, d)]
    for k in (2, 3, 4): ends.append(stem(P[k], norm(d + g.normal(0, .75, 3)), L * .5, .035))
    for P, d in ends:
        for i in range(n // 3 + 1):
            p = P[min(6, 2 + i % 5)]; dd = norm(d * .7 + g.normal(0, .7, 3) + np.array([0, 0, -.25]))
            v, f, uv = small_leaf(leaf * g.uniform(.65, 1.15), .4 * leaf, int(g.integers(999)))
            lv.add(v @ basis(dd, g.normal(0, .8)).T + p, f, uv, g.random())
    return wood, lv

def tree(seed, H=150, r0=3.2, first=.28, twigs=230):
    """Trunk plus branches that split again and again. Returns wood mesh and twig places."""
    g = np.random.default_rng(seed); wood = Soup(); tips = []
    def branch(p, d, ln, r, k):
        n = 14 if k == 0 else 7; pts = [p]
        for i in range(n):
            d = norm(d + g.normal(0, .035 if k == 0 else .13, 3) + (np.array([0, 0, .05]) if k else 0)); pts.append(pts[-1] + d * ln / n)
        pts = np.array(pts); s = np.linspace(0, 1, n + 1)
        rad = r * (1 - .72 * s) * (1 + (.55 * np.exp(-s * 26) if k == 0 else 0))
        wood.add(*tube(pts, rad, 14 if k == 0 else 6 if k == 1 else 4))
        if k >= 2:
            for i in range(2, n + 1): tips.append((pts[i], norm(d + g.normal(0, .7, 3))))
        if k == 3: return
        m = [13, 5, 4][k]
        for j in range(m):
            a = first + (1 - first) * (j + g.random()) / m if k == 0 else .3 + .7 * (j + g.random()) / m
            i = min(n - 1, int(a * n)); q = pts[i] + (pts[i + 1] - pts[i]) * (a * n - i)
            t = norm(pts[i + 1] - pts[i]); o = norm(np.cross(t, g.normal(size=3)))
            ln2 = ln * (.36 * (1.15 - .7 * a) if k == 0 else .52) * g.uniform(.7, 1.2)
            branch(q, norm(t * (.45 if k == 0 else .8) + o), ln2, r * (1 - .72 * a) * .42, k + 1)
    branch(np.zeros(3), np.array([0, 0, 1.]), H, r0, 0)
    g.shuffle(tips); return wood, tips[:twigs]

def fern(seed, fronds=9, L=7.5, pairs=26):
    g = np.random.default_rng(seed); S = Soup()
    for k in range(fronds):
        a = 2 * np.pi * (k + g.uniform(-.3, .3)) / fronds; l = L * g.uniform(.7, 1.1); s = np.linspace(0, 1, 26)
        rise, droop = g.uniform(.7, 1.05), g.uniform(.55, 1.0); out = np.array([np.cos(a), np.sin(a), 0])
        P = out * (s * l * .85)[:, None]; P[:, 2] = l * (rise * s - droop * s ** 2.2)
        S.add(*tube(P, np.linspace(.05, .008, 26), 4), .3)
        T = norm(np.gradient(P, axis=0)); rr = g.random()
        for j in range(pairs):
            q = .12 + .87 * j / pairs; i = min(24, int(q * 25)); p = P[i] + (P[i + 1] - P[i]) * (q * 25 - i); t = T[i]
            w = l * .24 * np.sin(np.pi * min(1, q * .9 + .1)) ** .8 * (1.05 - q * .5) + .03
            sd = norm(np.cross(t, [0, 0, 1])); up = np.cross(sd, t)
            for sg in (-1, 1):
                d = norm(sd * sg + t * .35 - up * .18); m = 9; u = np.linspace(0, 1, m * 2)
                tooth = np.where(np.arange(m * 2) % 2 == 0, 1., .74); hw = .13 * l / 7 * (1 - u ** 1.6) * tooth + .003
                c = p + d * (u * w)[:, None] - up * (.16 * w * u ** 2)[:, None]
                V = np.r_[c - t * hw[:, None], c, c + t * hw[:, None]]; V[:m * 2] += up * .012; V[m * 4:] += up * .012
                n = m * 2; r = np.arange(n - 1)
                S.add(V, np.r_[np.c_[r, r + n, r + n + 1, r + 1], np.c_[r + n, r + 2 * n, r + 2 * n + 1, r + n + 1]], np.c_[np.tile(u, 3), np.repeat([0, .5, 1], n)], rr)
    return S

def moss(seed, n=150, R0=.3, h=.24):
    """A cushion of small pointed shoots."""
    g = np.random.default_rng(seed); S = Soup()
    for i in range(n):
        a, r = g.uniform(0, 6.28), R0 * g.random() ** .5; b = np.array([r * np.cos(a), r * np.sin(a), 0])
        lean = norm(np.array([b[0], b[1], .33]) + g.normal(0, .09, 3)); hh = h * g.uniform(.55, 1.15) * (1 - .5 * (r / R0) ** 2)
        c = [b, b + lean * hh * .5, b + lean * hh * .85 + [0, 0, .01], b + lean * hh]
        o = norm(np.cross(lean, g.normal(size=3))); o2 = np.cross(lean, o)
        for q, wd in ((o, .0085), (o2, .0085)):
            V = [c[0] - q * wd * .6, c[0] + q * wd * .6, c[1] - q * wd * 1.3, c[1] + q * wd * 1.3, c[2] - q * wd, c[2] + q * wd, c[3]]
            S.add(V, [[0, 1, 3, 2], [2, 3, 5, 4], [4, 5, 6, 6]], np.c_[[0, 0, .5, .5, .85, .85, 1], [0, 1, 0, 1, 0, 1, .5]], g.random())
    return S
