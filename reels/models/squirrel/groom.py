"""The coat. python groom.py SCULPT.npz OUT.npz [amount] : grows every hair on the sculpt.
Layers, as on the real animal: undercoat (short, fine, wavy), guard hairs (long, straight, banded), tail (long hairs combed out to the sides), whiskers.
Each hair: root, direction it is combed in, length for that part of the body, a lift from the skin, then clumps, waves and stray hairs."""
import sys, time, numpy as np
from multiprocessing import get_context
from scipy.spatial import cKDTree
from anatomy import *
import anatomy as A
A_ = lambda *v: np.array(v, float)
P = sit(); L, Q = field(P); z = np.load(sys.argv[1]); V, F = z['v'].astype(float), z['f']; AMT = float(sys.argv[3]) if len(sys.argv) > 3 else 1.; g = np.random.default_rng(716); M = 8; t0 = time.time()
a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]; FN = np.cross(b - a, c - a); FA = np.linalg.norm(FN, axis=1) / 2
# smooth normals
VN = np.zeros_like(V); [np.add.at(VN, F[:, k], FN) for k in range(3)]; VN = nrm(VN); eps = 1e-3; s = A.total(P, L, V[:200] + VN[:200] * .01); VN = VN if np.median(s) > 0 else -VN
def wjob(p): return A.total(P, L, p, True)[1]
def par(fn, x, n=48):
    with get_context('fork').Pool(4) as pool: return np.concatenate(pool.map(fn, np.array_split(x, n)))
VW = par(wjob, V); print('zones', round(time.time() - t0, 1))
T = bez(P.tail, 60); TT = nrm(np.gradient(T, axis=0)); SP = bez(P.spine[::-1], 40); ST = nrm(np.gradient(SP, axis=0)); tk, sk = cKDTree(T), cKDTree(SP)
#          HEAD  MUZ   EAR   NECK CHEST BELLY BACK  RUMP  UARM  FARM  HAND  THIGH SHIN  FOOT  TAIL LID
LEN = np.array([.060, .030, .046, .125, .130, .130, .165, .170, .120, .070, .026, .150, .075, .036, .10, .030])
LIFT = np.array([.30, .30, .35, .42, .45, .42, .42, .42, .40, .32, .22, .40, .32, .20, .5, .25])
DENS = np.array([2.2, 2.6, 5.0, 1.1, 1., 1., 1., 1., 1.1, 1.8, 4.2, 1., 1.7, 4.2, .3, 6.5])
def head(p): return (p - P.head) @ P.H.T / HS
def bare(p, n):
    """1 where there is no fur: nose, lips' edge, lids, inside of the ear, palms, soles, claws' ends."""
    q = head(p); q[:, 0] = np.abs(q[:, 0]); nose = np.clip((.040 - np.linalg.norm((q - A_(0, .362, -.070)) / A_(1., .9, .85), axis=1)) / .008, 0, 1); lid = np.clip((EYER + .0100 - np.linalg.norm(q - EYE, axis=1)) / .002, 0, 1) * ((q - EYE) @ EYEAX > .004)
    m = np.c_[np.abs(p[:, 0]), p[:, 1:]]; mn = n * np.c_[np.sign(p[:, 0]), np.ones((len(p), 2))]; w, d, pn, sd = Q['hand']; hand = ((m - w) @ d > .01) & (np.linalg.norm(m - w, axis=1) < .42) & (mn @ pn > .15); h, d, pn, sd = Q['foot']; foot = (np.abs((m - h) @ d - .35) < .45) & (np.linalg.norm(m - h, axis=1) < .8) & (mn @ pn > .25) & (m[:, 2] < .14)
    return np.clip(nose + lid + hand + foot, 0, 1)
A_ = lambda *v: np.array(v, float)
def comb(p, W):
    q = head(p); sg = np.sign(p[:, 0:1]); mir = lambda v: np.c_[sg * v[0], np.full((len(p), 2), v[1:])]
    D = np.zeros((16, len(p), 3)); r = nrm(q - A_(0, .47, -.02)) + A_(0, -.55, 0); r[:, 2] -= .35 * np.clip(np.abs(q[:, 0]) / .15, 0, 1) * (q[:, 2] < .05); hd = nrm(r) @ P.H; D[0] = D[1] = hd
    e = q.copy(); e[:, 0] = np.abs(e[:, 0]); le = nrm(e - EYE); le[:, 0] *= np.sign(q[:, 0]); D[15] = nrm(nrm(le + A_(0, -.5, 0)) @ P.H + 0 * hd); up = nrm(A_(.28, -.35, 1.)); D[2] = (np.c_[np.sign(q[:, 0]) * up[0], np.full((len(p), 2), up[1:])]) @ P.H
    st = ST[sk.query(p)[1]]; D[3] = D[6] = st; D[4] = st + A_(0, .1, -.5); D[5] = A_(0, .25, -1.); D[7] = st + A_(0, .1, -.5)
    D[8] = mir(nrm(P.elb - P.sho) + A_(0, .35, 0)); D[9] = mir(nrm(P.wri - P.elb)); D[10] = mir(P.hand); D[11] = mir(nrm(A_(.12, .10, -1.))); D[12] = mir(nrm(P.heel - P.knee)); D[13] = mir(nrm(P.toe - P.heel)); D[14] = TT[tk.query(p)[1]]
    return nrm(np.einsum('nk,kni->ni', W, D))
def noise3(p, k, f):
    """Cheap smooth noise: a few rotated sines."""
    r = np.random.default_rng(k); o = np.zeros((len(p), 3))
    for _ in range(5): o += np.sin(p @ (r.normal(0, f, (3, 3))) + r.uniform(0, 6.28, 3))
    return o / 2.2
def zone(p, n, W):
    """0 = salt-and-pepper back, 1 = rust orange underside, cheeks, ears, feet; second value = pale cream."""
    q = head(p); q[:, 0] = np.abs(q[:, 0]); o = W @ np.array([0, .35, .75, .1, .25, .95, 0, .05, .25, .75, .92, .12, .8, .95, 0, .8]); isb = W[:, [3, 4, 5, 7, 11, 8, 6]].sum(1)
    front = np.clip((-n[:, 1] * .9 - n[:, 2] * .55 - np.abs(n[:, 0]) * .30 - .15) / .35, 0, 1); o = np.where(isb > .5, np.clip(front * 1.1 + .12 * W[:, 5], 0, 1), o); inner = np.clip((-n[:, 0] * np.sign(p[:, 0]) - .1) / .4, 0, 1) * (W[:, 8] + W[:, 9] + W[:, 11] + W[:, 12]); o = np.maximum(o, inner)
    hd = W[:, 0] + W[:, 1] + W[:, 15] > .5; cheek = np.clip((-.035 - q[:, 2] - .10 * np.clip(q[:, 1], -.1, .3)) / .05, 0, 1); ring = np.exp(-(np.linalg.norm(q - EYE, axis=1) / .086) ** 3.2); o = np.where(hd, np.clip(cheek * .95 + ring * .85 + .45 * np.exp(-((q[:, 2] - .17) / .05) ** 2) * (q[:, 0] > .09), 0, 1), o); o = np.clip(o + .10 * noise3(p, 5, 22.)[:, 0], 0, 1)
    cream = np.where(hd, .62 * ring + .45 * np.clip((-.115 - q[:, 2]) / .03, 0, 1), .10 * front * W[:, 4]); return o, np.clip(cream, 0, 1)

def sample(n, dens):
    pr = FA * dens; i = g.choice(len(F), n, p=pr / pr.sum()); u, w = g.random(n), g.random(n); fl = u + w > 1; u[fl], w[fl] = 1 - u[fl], 1 - w[fl]; B = np.c_[1 - u - w, u, w]
    return np.einsum('nk,nki->ni', B, V[F[i]]), nrm(np.einsum('nk,nki->ni', B, VN[F[i]])), np.einsum('nk,nki->ni', B, VW[F[i]])
def grow(n, kind):
    under = kind == 'under'; tail = kind == 'tail'; fw = VW[F].mean(1); qc = head(V[F].mean(1)); qc[:, 0] = np.abs(qc[:, 0]); eyeb = 1 + 3. * np.exp(-((np.linalg.norm(qc - EYE, axis=1) - .070) / .016) ** 2); dens = (fw[:, TAIL] ** 2 + 1e-6) if tail else (fw @ DENS) * eyeb * (1 - np.clip(fw[:, TAIL] * 1.6 - .5, 0, 1) * .85); ctr = V[F].mean(1); fb = np.clip(bare(ctr, nrm(FN) * np.sign((nrm(FN) * VN[F[:, 0]]).sum(1))[:, None]), 0, 1); p, nr, W = sample(n, dens * (1 - fb) + 1e-9)
    C = comb(p, W); C = C + .28 * noise3(p, 3, 7.); C = nrm(C - nr * (C * nr).sum(1)[:, None]); ln = W @ LEN; qe = head(p); qe[:, 0] = np.abs(qe[:, 0]); rim = np.exp(-((np.linalg.norm(qe - EYE, axis=1) - .068) / .014) ** 2); lift = W @ LIFT + .9 * rim * (qe[:, 1] < EYE[1]); rnd = g.random(n)
    ln = ln + W[:, FOOT] * .035 * np.clip(1 - np.linalg.norm(np.c_[np.abs(p[:, 0]), p[:, 1:]] - P.heel, axis=1) / .42, 0, 1)
    if tail:
        ti = tk.query(p)[1]; s = ti / 59; tt = TT[ti]; rad = nrm(p - T[ti]); rad = rad - tt * (rad * tt).sum(1)[:, None]; rad = nrm(rad * A_(1., .62, .62)[None]) + .0; ln = np.interp(s, [0, .06, .25, .6, .9, 1], [.12, .24, .42, .52, .56, .50]) * np.where(rnd < .15, .5, g.uniform(.72, 1.08, n)); k = np.interp(s, [0, .8, 1], [.80, .95, 2.2])[:, None]; d0 = nrm(rad * .95 + tt * k * .55 + g.normal(0, .10, (n, 3))); C = nrm(tt * k + rad * .75); lift = np.full(n, .5)
    else:
        ln = ln * (g.uniform(.40, .62, n) if under else np.where(rnd < .07, 1.35, g.uniform(.82, 1.12, n))) * (1 + .10 * noise3(p, 8, 5.)[:, 0]); d0 = nrm(nr * (lift * (1.25 if under else 1.))[:, None] + C + g.normal(0, .16 if under else .075, (n, 3)))
    s = np.linspace(0, 1, M); end = nrm(C + nr * .10 + g.normal(0, .06, (n, 3))); dirs = nrm(d0[:, None] * (1 - s[None, :, None] ** .8 * .75) + end[:, None] * (s[None, :, None] ** .8 * .75)); step = ln[:, None, None] / (M - 1); X = p[:, None] - nr[:, None] * .004 + np.concatenate([np.zeros((n, 1, 3)), np.cumsum(dirs[:, :-1] * step, 1)], 1); X[..., 2] -= (.10 if tail else .06) * ln[:, None] * s ** 2
    # waves in the undercoat, faint ones in the guard hairs
    ph = g.uniform(0, 6.28, (n, 2)); amp = (.055 if under else .018 if not tail else .022) * ln; sd = nrm(np.cross(C, nr)); X += (np.sin(s[None] * (11 if under else 5) + ph[:, :1]) * s[None] * amp[:, None])[..., None] * sd[:, None] + (np.cos(s[None] * (9 if under else 4) + ph[:, 1:]) * s[None] * amp[:, None])[..., None] * nr[:, None]
    # clumps: each hair leans towards the nearest lead hair, more at the tip
    for frac, f in (((1 / 60, .30), (1 / 14, .28)) if not under else ((1 / 24, .40),)):
        lead = g.choice(n, max(8, int(n * frac)), replace=False); j = lead[cKDTree(p[lead]).query(p)[1]]; same = np.clip((C * C[j]).sum(1), 0, 1) ** 3; near = np.exp(-(np.linalg.norm(p - p[j], axis=1) / (.10 if tail else .055)) ** 2); k = f * same * near * g.uniform(.4, 1.2, n) * (rnd > .10); X += (X[j] - X) * (k[:, None] * s[None] ** 1.6)[..., None]
    o, cr = zone(p, nr, W); r0 = {'under': .00075, 'guard': .00115, 'tail': .00125}[kind] * AMT ** -.4; rad_ = np.tile(r0 * np.interp(s, [0, .35, .8, 1], [.75, 1, .7, .12]), (n, 1)) * g.uniform(.8, 1.2, (n, 1)) * np.clip(ln / .06, .55, 1)[:, None]
    ts = tk.query(p)[1] / 59 if tail else np.zeros(n); print(kind, n, round(time.time() - t0, 1)); return dict(X=X.astype(np.float32), r=rad_.astype(np.float32), rust=o.astype(np.float32), cream=cr.astype(np.float32), ts=ts.astype(np.float32), rnd=g.random(n).astype(np.float32))
def whiskers():
    X, R = [], []
    for sgn in (-1, 1):
        for i in range(5):
            for j in range(6):
                q = A_(.044 + .010 * j ** .5 + .004 * i, .318 - .024 * j, -.078 - .013 * i); aim = nrm(A_(1., -.10 - .20 * j + g.normal(0, .06), .30 - .20 * i + g.normal(0, .06))); L_ = np.interp(j, [0, 2, 5], [.20, .42, .62]) * g.uniform(.8, 1.1); s = np.linspace(0, 1, M)[:, None]; c = q + aim * L_ * s + A_(0, -.26, -.16) * L_ * s ** 2; c[:, 0] *= sgn; X.append(P.head + HS * c @ P.H); R.append(np.interp(s[:, 0], [0, 1], [.0021, .0003]))
    n = len(X); return dict(X=np.array(X, np.float32), r=np.array(R, np.float32), rust=np.zeros(n, np.float32), cream=np.zeros(n, np.float32), ts=np.zeros(n, np.float32), rnd=np.zeros(n, np.float32))
O = {}
for k, d in dict(under=grow(int(420000 * AMT), 'under'), guard=grow(int(330000 * AMT), 'guard'), tail=grow(int(80000 * AMT), 'tail'), whisk=whiskers()).items():
    for n_, v in d.items(): O[k + '_' + n_] = v
o, cr = zone(V, VN, VW); O['skin_bare'] = bare(V, VN).astype(np.float32); O['skin_rust'] = o.astype(np.float32); O['skin_cream'] = cr.astype(np.float32); np.savez(sys.argv[2], **O); print('saved', round(time.time() - t0, 1))
