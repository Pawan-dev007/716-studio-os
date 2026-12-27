"""Fox squirrel, built from real measurements (1 unit = 10 cm). Skeleton first, then muscle and fat volumes over it, then the carved details.
Everything is a distance field so volumes blend like flesh. Faces -y, up is z, x is his left and right.
Sizes: skull 63 mm, eye 10.5 mm, ear 27 mm, hind foot 70 mm, head and body about 280 mm, tail 245 mm."""
import numpy as np
A = lambda *v: np.array(v, float)
def nrm(v): v = np.asarray(v, float); return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
def smin(a, b, k): h = np.maximum(k - np.abs(a - b), 0) / k; return np.minimum(a, b) - h * h * k * .25
def smax(a, b, k): return -smin(-a, -b, k)
def cone(p, a, b, r1, r2):
    """Round cone: a limb segment that tapers from r1 at a to r2 at b."""
    ba = b - a; l2 = ba @ ba; rr = r1 - r2; a2 = l2 - rr * rr; il2 = 1 / l2; pa = p - a; y = pa @ ba; z = y - l2; q = pa * l2 - y[..., None] * ba; x2 = (q * q).sum(-1); y2 = y * y * l2; z2 = z * z * l2
    k = np.sign(rr) * rr * rr * x2; c1 = np.sign(z) * a2 * z2 > k; c2 = np.sign(y) * a2 * y2 < k
    return np.where(c1, np.sqrt(x2 + z2) * il2 - r2, np.where(c2, np.sqrt(x2 + y2) * il2 - r1, (np.sqrt(x2 * a2 * il2) + y * rr) * il2 - r1))
def ell(p, c, r, R=None):
    q = p - c
    if R is not None: q = q @ R.T
    k0 = np.linalg.norm(q / r, axis=-1); k1 = np.linalg.norm(q / (np.asarray(r) ** 2), axis=-1); return k0 * (k0 - 1) / np.maximum(k1, 1e-9)
def frame_(f, up=(0, 0, 1)):
    """Rows: side, forward, up."""
    f = nrm(f); s = nrm(np.cross(f, up)); return np.stack([s, f, np.cross(s, f)])

# ------------------------------------------------------------------ skeleton, sitting and eating
class Pose: pass
def sit():
    P = Pose(); P.name = 'sit'
    P.spine = [A(0, .56, .34), A(0, .66, .68), A(0, .56, 1.04), A(0, .32, 1.33), A(0, .06, 1.49), A(0, -.14, 1.60)]
    P.head = A(0, -.34, 1.70); P.look = nrm(A(0, -1, -.36)); P.H = frame_(P.look)
    P.hip = A(.25, .42, .46); P.knee = A(.42, -.10, .60); P.heel = A(.33, .20, .085); P.toe = A(.36, -.30, .050)
    P.sho = A(.22, -.04, 1.26); P.elb = A(.37, .02, .90); P.wri = A(.175, -.45, 1.10); P.hand = nrm(A(-.32, -.70, .42)); P.palm = nrm(A(-1., .25, .10))
    P.tail = [A(0, .72, .26), A(0, 1.00, .30), A(0, 1.13, .62), A(0, 1.06, 1.05), A(0, 1.02, 1.45), A(0, 1.16, 1.80), A(0, 1.44, 1.93), A(0, 1.66, 1.80)]
    return P
HS = 1.14                                   # head scale
EYE = A(.146, .118, .060); EYER = .052; EYEAX = nrm(A(.88, .42, .20))       # head space: side, forward, up

def bez(P, n):
    """Smooth curve through points (Catmull-Rom)."""
    P = np.asarray(P, float); Q = np.r_[[2 * P[0] - P[1]], P, [2 * P[-1] - P[-2]]]; t = np.linspace(0, len(P) - 1 - 1e-9, n); i = t.astype(int); u = (t - i)[:, None]; a, b, c, d = Q[i], Q[i + 1], Q[i + 2], Q[i + 3]
    return .5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u ** 2 + (3 * b - a - 3 * c + d) * u ** 3)

# part numbers: used later for fur length, direction and colour
HEAD, MUZ, EAR, NECK, CHEST, BELLY, BACK, RUMP, UARM, FARM, HAND, THIGH, SHIN, FOOT, TAIL, LID = range(16)

def finger_chain(root, d, down, ln, bends, seg=(.42, .33, .25)):
    """Three bones that curl towards 'down'."""
    P = [root]; a = 0.; d = nrm(d); dn = nrm(down - d * (down @ d))
    for b, s in zip(bends, seg): a += b; P.append(P[-1] + (d * np.cos(a) + dn * np.sin(a)) * ln * s)
    return P, nrm(d * np.cos(a) + dn * np.sin(a)), nrm(-d * np.sin(a) + dn * np.cos(a))

def paws(P):
    """Right-hand side front paw and hind foot: bones for fingers, pads and claw places. Mirrored later."""
    out = dict(f=[], pads=[], claws=[]); d = P.hand; pn = nrm(P.palm - d * (P.palm @ d)); sd = np.cross(pn, d)          # pn: out of the palm, sd: across
    out['hand'] = (P.wri, d, pn, sd); root = P.wri + d * .115
    for k, (x, ln, spl) in enumerate([(-.056, .150, -.26), (-.019, .185, -.07), (.020, .180, .10), (.054, .140, .30)]):
        r = root + sd * x - pn * .012 * (abs(x) < .04); C, e, dn = finger_chain(r, d + sd * spl, pn, ln, (.25, .62, .55)); out['f'].append((C, (.0245, .0195, .0175, .0150), HAND)); out['pads'].append((C[-1] + dn * .006 + e * .002, .0165, HAND)); out['pads'].append((r + pn * .026, .023, HAND)); out['claws'].append((C[-1] + e * .010 - dn * .004, e, dn, .056, .0072))
    out['pads'] += [(P.wri + d * .035 + pn * .030 + sd * .028, .026, HAND), (P.wri + d * .035 + pn * .030 - sd * .028, .026, HAND)]
    d = nrm(P.toe - P.heel); pn = nrm(A(0, 0, -1) - d * (A(0, 0, -1) @ d)); sd = np.cross(pn, d); out['foot'] = (P.heel, d, pn, sd)
    for k, (x, back, ln, spl) in enumerate([(-.070, .070, .150, -.34), (-.036, .015, .205, -.12), (.0, .0, .215, .0), (.036, .012, .205, .13), (.068, .085, .150, .36)]):
        r = P.toe + sd * x - d * back; C, e, dn = finger_chain(r, d + sd * spl - pn * .10, pn, ln, (-.20, .42, .30)); out['f'].append((C, (.0280, .0215, .0195, .0170), FOOT)); out['pads'].append((C[-1] + dn * .008, .0180, FOOT)); out['claws'].append((C[-1] + e * .012 - dn * .004, e, dn, .064, .0082))
    return out

def field(P):
    """All volumes as (function, blend width, part). Side parts take mirrored points."""
    L = []; add = lambda fn, k, part: L.append((fn, k, part)); S = P.spine; H, hc = P.H, P.head; m = lambda p: np.c_[np.abs(p[:, 0]), p[:, 1:]]
    hl = lambda p: (p - hc) @ H.T / HS; hs = lambda p: (lambda q: np.c_[np.abs(q[:, 0]), q[:, 1:]])(hl(p))
    # trunk: rib cage, belly fat, back muscles, rump
    add(lambda p: ell(p, A(0, .19, 1.12), A(.285, .315, .40), frame_(A(0, -.80, .62))), .16, CHEST)
    add(lambda p: ell(p, A(0, .20, .66), A(.37, .37, .42)), .22, BELLY)
    add(lambda p: ell(p, A(0, .44, .46), A(.36, .33, .36)), .20, RUMP)
    for a, b, r1, r2 in zip(S[:-1], S[1:], (.25, .245, .22, .21, .185), (.245, .22, .21, .185, .15)): add(lambda p, a=a, b=b, r1=r1, r2=r2: cone(p, a, b, r1, r2), .12, BACK if a[2] < 1.45 else NECK)
    add(lambda p: cone(p, A(0, .02, 1.40), hc + H.T @ A(0, -.06, -.06), .22, .175), .12, NECK)
    # hind leg: big thigh, calf, long flat foot
    add(lambda p: cone(m(p), P.hip, P.knee, .285, .135), .13, THIGH); add(lambda p: ell(m(p), (P.hip + P.knee) / 2 + A(.02, .06, -.04), A(.15, .30, .27)), .12, THIGH)
    add(lambda p: cone(m(p), P.knee, P.heel, .115, .050), .06, SHIN)
    # front leg
    add(lambda p: ell(m(p), P.sho + A(-.02, .05, .02), A(.12, .17, .19)), .14, UARM); add(lambda p: cone(m(p), P.sho, P.elb, .115, .078), .08, UARM); mid = P.elb * .62 + P.wri * .38
    add(lambda p: cone(m(p), P.elb, mid, .072, .064), .06, FARM); add(lambda p: cone(m(p), mid, P.wri, .064, .038), .04, FARM)
    # skull and face, in head space (side, forward, up)
    E = lambda c, r, k, part: add(lambda p: HS * ell(hs(p), A(*c), A(*r)), k, part)
    E((0, -.060, .030), (.176, .205, .162), .06, HEAD)                          # brain case
    add(lambda p: HS * cone(hl(p), A(0, .05, .055), A(0, .285, -.050), .137, .066), .07, HEAD)      # forehead running into the nose
    E((.102, .000, -.066), (.094, .165, .120), .07, HEAD)                       # cheek muscle
    E((.080, .105, .080), (.070, .085, .050), .05, HEAD)                         # brow over the eye
    add(lambda p: HS * cone(hl(p), A(0, .02, -.105), A(0, .235, -.146), .100, .042), .05, HEAD)     # lower jaw
    E((.038, .288, -.100), (.042, .060, .046), .030, MUZ)                        # whisker pads
    E((0, .352, -.066), (.034, .022, .025), .016, MUZ)                           # nose leather
    E(tuple(EYE), (EYER + .0085,) * 3, .035, LID)                                # lids wrap the eyeball
    # feet and hands
    Q = paws(P); w, d, pn, sd = Q['hand']; add(lambda p: ell(m(p), w + d * .072, A(.058, .080, .032), np.stack([sd, d, pn])), .035, HAND)
    h, d, pn, sd = Q['foot']; add(lambda p: cone(m(p), h, h + d * .05, .050, .046), .03, FOOT); add(lambda p: ell(m(p), h + d * .24 - pn * .002, A(.058, .27, .038), np.stack([sd, d, pn])), .04, FOOT); add(lambda p: ell(m(p), P.toe - d * .05, A(.085, .10, .036), np.stack([sd, d, pn])), .04, FOOT)
    for C, r, part in Q['f']:
        for i in range(3): add(lambda p, a=C[i], b=C[i + 1], r1=r[i], r2=r[i + 1]: cone(m(p), a, b, r1, r2), .012, part)
        for i in (1, 2): add(lambda p, a=C[i], r1=r[i]: np.linalg.norm(m(p) - a, axis=-1) - r1 * 1.12, .010, part)       # knuckles
    for c, r, part in Q['pads']: add(lambda p, c=c, r=r: np.linalg.norm(m(p) - c, axis=-1) - r, .012, part)
    T = bez(P.tail, 40); r = np.interp(np.linspace(0, 1, 40), [0, .12, .5, 1], [.105, .062, .046, .018])
    for i in range(0, 39): add(lambda p, i=i: cone(p, T[i], T[i + 1], r[i], r[i + 1]), .03 if i else .10, TAIL)
    return L, Q

def ear(q):
    """One ear in head space (side already positive): a thin cupped leaf, open to the front and side."""
    c = A(.148, -.092, .205); up = nrm(A(.28, -.10, 1.)); out = nrm(A(.62, .78, 0.) - up * (A(.62, .78, 0.) @ up)); wide = np.cross(up, out); d = q - c; u, w, o = d @ up, d @ wide, d @ out
    U, Wd = .132, .092; cup = -.050 + .075 * (w / Wd) ** 2 + .030 * np.clip(-u / U, 0, 1) ** 2 + .018 * np.clip(u / U, 0, 1) ** 2; ww = w * (1 + .16 * np.clip(u / U, -1, 1))
    k0 = np.hypot(u / U, ww / Wd); k1 = np.hypot(u / U ** 2, ww / Wd ** 2); edge = k0 * (k0 - 1) / np.maximum(k1, 1e-6); return smax(np.abs(o - cup) * .75 - .0085, edge, .014)

def carve(P, p, d):
    """Cut the details into the blended skin: eye openings, nostrils, the split lip and the mouth."""
    q = (p - P.head) @ P.H.T / HS; q = np.c_[np.abs(q[:, 0]), q[:, 1:]]
    near = np.linalg.norm(q - A(.15, -.10, .20), axis=-1) < .36; e = np.full(len(p), 9.); e[near] = HS * ear(q[near]); d = smin(d, e, .030)
    a = EYEAX; s = nrm(np.cross(a, A(0, 0, 1.))); u = np.cross(s, a); s = -s if s[1] < 0 else s; v = q - EYE; x, y, z = v @ s, v @ u, v @ a          # s: towards the nose
    open_ = np.hypot(x / (.047 + .008 * np.clip(x / .05, 0, 1)), (y + .10 * x * (x > 0)) / (.0400 - .010 * np.clip(np.abs(x) / .05, 0, 1) ** 2)) - 1; lidcut = np.maximum(open_ * .040, -z); d = smax(d, -HS * lidcut, .008); d = np.maximum(d, -HS * (np.linalg.norm(v, axis=-1) - EYER * 1.004))
    n1 = cone(q, A(.0175, .373, -.068), A(.028, .340, -.062), .0070, .0075); d = smax(d, -HS * n1, .006); n2 = cone(q, A(.0205, .371, -.070), A(.036, .356, -.078), .0050, .0030); d = smax(d, -HS * n2, .005)
    d = smax(d, -HS * cone(q, A(0, .380, -.086), A(0, .346, -.136), .0045, .0055), .008)
    for a_, b_ in ((A(0, .346, -.136), A(.032, .322, -.147)), (A(.032, .322, -.147), A(.068, .258, -.146)), (A(.068, .258, -.146), A(.090, .195, -.128))): d = smax(d, -HS * cone(q, a_, b_, .0050, .0045), .008)
    return d

def total(P, L, p, weights=False):
    d = None; W = np.zeros((len(p), 16), np.float32) if weights else None
    for fn, k, part in L:
        x = fn(p)
        if weights: W[:, part] = np.maximum(W[:, part], np.exp(-np.clip(x, -.02, 9) / .022).astype(np.float32))
        d = x if d is None else smin(d, x, k)
    d = carve(P, p, d)
    if weights:
        q = (p - P.head) @ P.H.T / HS; q = np.c_[np.abs(q[:, 0]), q[:, 1:]]; W[:, EAR] = np.where((ear(q) < .012), 6., 0); W = W / W.sum(1, keepdims=True); return d, W
    return d

def eye_world(P, s): return P.head + P.H.T @ (EYE * A(s, 1, 1)) * HS
