"""Sculpt to mesh. python sculpt.py OUT.npz [voxel] : block by block, only near the skin, then marching cubes."""
import sys, time, numpy as np
from multiprocessing import get_context
from skimage.measure import marching_cubes
import anatomy as A
P = A.sit(); L, Q = A.field(P); vx = float(sys.argv[2]) if len(sys.argv) > 2 else .006; t0 = time.time()
lo, hi = np.array([-.75, -1.05, -.06]), np.array([.75, 1.85, 2.30]); B = 12; n = np.ceil((hi - lo) / vx / B).astype(int); D = np.full(n * B + 1, 1., np.float32)
c = np.stack(np.meshgrid(*[np.arange(k) for k in n], indexing='ij'), -1).reshape(-1, 3); mid = lo + (c + .5) * B * vx; d = np.concatenate([A.total(P, L, m) for m in np.array_split(mid, 40)]); hot = np.abs(d) < B * vx * 1.25; print('blocks', hot.sum(), 'of', len(c), round(time.time() - t0, 1))
for q, s in zip(c, d): D[q[0] * B:q[0] * B + B + 1, q[1] * B:q[1] * B + B + 1, q[2] * B:q[2] * B + B + 1] = np.sign(s) * .1
o = np.stack(np.meshgrid(*[np.arange(B + 1)] * 3, indexing='ij'), -1).reshape(-1, 3); H = c[hot]
def job(ch): p = (lo + (ch[:, None] * B + o[None]) * vx).reshape(-1, 3); return ch, A.total(P, L, p).astype(np.float32).reshape(len(ch), B + 1, B + 1, B + 1)
with get_context('fork').Pool(4) as pool:
    for ch, v in pool.imap_unordered(job, np.array_split(H, max(1, len(H) // 40))):
        for q, w in zip(ch, v): D[q[0] * B:q[0] * B + B + 1, q[1] * B:q[1] * B + B + 1, q[2] * B:q[2] * B + B + 1] = w
from scipy.ndimage import gaussian_filter
D = gaussian_filter(D, .6)
v, f, _, _ = marching_cubes(D, 0., spacing=(vx,) * 3); v += lo; np.savez(sys.argv[1], v=v.astype(np.float32), f=f[:, ::-1].astype(np.int32)); print('mesh', len(v), len(f), 'range', v.min(0).round(2), v.max(0).round(2), round(time.time() - t0, 1), 's')
