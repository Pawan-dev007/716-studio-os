"""The squirrel as we see it from its own eyes: two front paws, a tail, and the acorn."""
import bpy, math, numpy as np
import geo, world
from geo import Soup, tube, norm, grid_faces, noise
from world import mesh, put, MAT

def capsules(parts):
    S = Soup()
    for P, r in parts:
        P = np.asarray(P, float); r = np.broadcast_to(r, len(P)).astype(float)
        d0, d1 = norm(P[0] - P[1]), norm(P[-1] - P[-2]); k = [.95, .7, .35, .02]; off = [.3, .7, .93, 1.]
        Q = [P[0] + d0 * r[0] * o for o in off[::-1]] + list(P) + [P[-1] + d1 * r[-1] * o for o in off]; rr = [r[0] * a for a in k[::-1]] + list(r) + [r[-1] * a for a in k]
        S.add(*tube(Q, np.array(rr), 14))
    return S.get()

def fused(name, parts, m, voxel, smooth=6):
    """Joins capsules into one smooth skin."""
    v, f, uv, r = capsules(parts); me = mesh(name + '_raw', v, f, m); o = put(me); a = o.modifiers.new('r', 'REMESH'); a.mode = 'VOXEL'; a.voxel_size = voxel
    b = o.modifiers.new('s', 'SMOOTH'); b.iterations = smooth; b.factor = .5
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me2 = bpy.data.meshes.new_from_object(e); me2.name = name; me2.materials.clear(); me2.materials.append(MAT[m])
    me2.polygons.foreach_set('use_smooth', np.ones(len(me2.polygons), bool)); bpy.data.objects.remove(o); return me2

def fur(name, me, n, length, comb, belly, seed, rad=.0045, lift=.45, curl=.12, dens=None, seg=6):
    """Hair on a mesh. comb(p) is the direction it lies in, belly(p, n) is 1 where the fur is pale."""
    g = np.random.default_rng(seed); me.calc_loop_triangles(); T = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('vertices', T); T = T.reshape(-1, 3)
    V = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3).astype(float)
    a, b, c = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]; N = np.cross(b - a, c - a); A = np.linalg.norm(N, axis=1); i = g.choice(len(T), n, p=A / A.sum()); u, w = g.random(n), g.random(n); fl = u + w > 1; u[fl], w[fl] = 1 - u[fl], 1 - w[fl]
    P = a[i] + (b - a)[i] * u[:, None] + (c - a)[i] * w[:, None]; N = norm(N[i]); L = length(P) * g.uniform(.6, 1.15, n)
    keep = L > .004
    if dens is not None: keep &= g.random(n) < dens(P)
    P, N, L = P[keep], N[keep], L[keep]; n = len(P); C = comb(P); C = norm(C - N * (C * N).sum(1)[:, None])
    # hairs clump together a little, like real fur
    cl = np.stack([noise(P[:, 0] * 14 + k * 9, P[:, 1] * 14, P[:, 2] * 14) for k in range(3)], 1) * 1.1
    D = norm(N * lift + C + cl * .22 + g.normal(0, .07, (n, 3))); s = np.linspace(0, 1, seg); pts = P[:, None] + D[:, None] * (s * L[:, None])[..., None] + (C * curl * L[:, None])[:, None] * (s ** 2)[None, :, None] - np.array([0, 0, .08]) * ((s ** 2)[None] * L[:, None])[..., None]
    h = bpy.data.hair_curves.new(name); h.add_curves([seg] * n); h.position_data.foreach_set('vector', pts.astype(np.float32).ravel())
    ra = h.attributes.get('radius') or h.attributes.new('radius', 'FLOAT', 'POINT'); ra.data.foreach_set('value', (np.tile(rad * (1 - .85 * s ** 1.5), n)).astype(np.float32))
    be = h.attributes.new('belly', 'FLOAT', 'CURVE'); be.data.foreach_set('value', np.clip(belly(P, N), 0, 1).astype(np.float32)); h.materials.append(MAT['fur']); return h

def paw(side, grip):
    """Hand with four fingers. Local y points along the fingers, z is the back of the hand."""
    g = np.random.default_rng(5); parts = [([[0, -.02, 0], [0, .05, .0], [0, .15, -.005]], [.05, .072, .075]), ([[-.055, .1, -.01], [.055, .1, -.01]], [.058, .058])]; claws = Soup()
    for k, (x, ln, ang) in enumerate([(-.088, .25, -.34), (-.03, .31, -.10), (.032, .30, .13), (.092, .24, .42)]):
        d = np.array([math.sin(ang), math.cos(ang), 0]); p = np.array([x, .16, 0.]); a = .05 if not grip else .05; P = [p]
        for j, bend in enumerate((-.25, .28, .45) if not grip else (.18, .38, .40)):
            a += bend; q = d * math.cos(a) + np.array([0, 0, -1]) * math.sin(a); p = p + q * ln * (.72 if grip else 1) / 3 * (1.1 - .1 * j); P.append(p)
        K = [P[0]] + [x for a_, b_ in zip(P[:-1], P[1:]) for x in (a_ + (b_ - a_) * .5, b_)]; parts.append((K, [.034, .027, .037, .025, .034, .024, .034])); e = norm(q * .75 + np.array([0, 0, -.6]) + d * .25); c = P[-1] + q * .025
        claws.add(*tube([c, c + e * .04, c + e * .075 + np.array([0, 0, -.012]), c + e * .1 + np.array([0, 0, -.03])], [.017, .013, .007, .001], 8))
    if grip: parts.append(([[-.07 * side, .05, -.04], [-.12 * side, .1, -.1]], [.03, .025]))
    me = fused(f'hand{side}{grip}', parts, 'skin', .009, 4); a, b, c, r = claws.get(); cl = mesh(f'claw{side}{grip}', a, b, 'claw')
    ln = lambda P: np.interp(P[:, 1], [-.1, .02, .09, .13, .15], [.11, .085, .045, .010, .0]) * np.where(P[:, 2] < -.045, .25, 1)
    h = fur(f'handfur{side}{grip}', me, 16000, ln, lambda P: np.tile([0, 1., 0], (len(P), 1)), lambda P, N: .05 + .4 * (N[:, 2] < -.4), 3, .0026, .22, dens=lambda P: (P[:, 1] > -.055) * 1.)
    return [me, cl, h]
def forearm(side):
    s = np.linspace(0, 1, 9); P = np.c_[0 * s, .04 - s * 2.3, -.02 - .06 * s]; me = fused(f'arm{side}', [(P, .045 + .060 * s ** .9)], 'furbase', .02, 3)
    h = fur(f'armfur{side}', me, 75000, lambda P: np.interp(-P[:, 1], [-.1, 0, .4, 1.4], [.10, .12, .17, .22]), lambda P: np.tile([0, 1., 0], (len(P), 1)), lambda P, N: np.clip(-.6 - N[:, 2] * 1.1 - N[:, 0] * side * .9 + .3 * noise(P[:, 0] * 9, P[:, 1] * 4, P[:, 2] * 9), 0, 1), 4, .0030, .24, dens=lambda P: (P[:, 1] < .05) * 1.)
    return [me, h]

def tail():
    """Bushy tail bent in a curve."""
    s = np.linspace(0, 1, 40); a = s * 2.4; P = np.c_[-3.0 * np.cos(a), 3.0 * np.sin(a) , .5 * np.sin(s * 3)]; v, f, uv = tube(P, .16 * (1 - .6 * s) + .05, 14); me = mesh('tail', v, f, 'furbase', uv)
    T = norm(np.gradient(P, axis=0)); comb = lambda p: T[np.argmin(((p[:, None] - P[None]) ** 2).sum(-1), 1)]
    h = fur('tailfur', me, 110000, lambda p: .85 * np.sin(np.pi * np.clip(np.argmin(((p[:, None] - P[None]) ** 2).sum(-1), 1) / 39 * .74 + .12, 0, 1)) ** .5, comb, lambda P_, N: np.clip(np.random.default_rng(1).normal(.12, .2, len(P_)), 0, 1), 8, .0036, .5, .5, seg=7)
    return [me, h]

def acorn():
    """Nut turned like a vase, cap covered in real overlapping scales."""
    z = np.linspace(0, 1, 40); r = .148 * np.sin(np.pi * np.clip(z * .93 + .07, 0, 1)) ** .52; r = r * (1 - .12 * z ** 3); Z = -.13 + .36 * z; tip = np.linspace(0, 1, 6)[1:]
    r = np.r_[r[:-1], .016 * (1 - tip) + .001]; Z = np.r_[Z[:-1], Z[-1] + .028 * tip]; th = np.linspace(0, 6.2832, 64, endpoint=False)
    V = np.array([[q * np.cos(t), q * np.sin(t), h] for q, h in zip(r, Z) for t in th]); nut = mesh('nut', V, grid_faces(len(r), 64, True), 'nut')
    nu, nv = 110, 240; a = np.linspace(0, 1, nu); t = np.linspace(0, 6.2832, nv, endpoint=False); A, Tt = np.meshgrid(a, t, indexing='ij')
    ph = 1.62 * A ** .9; R0 = .160 * np.sin(ph) ** .9; Z0 = -.02 - .155 * np.cos(ph) * 1.0; Z0 = Z0 + .01
    rows, cols = 17, 30; q = A * rows; row = np.floor(q); fr = q - row; fx = (Tt / 6.2832 * cols + .5 * (row % 2)) % 1 - .5
    edge = 1 - np.clip(np.abs(fx) * 2, 0, 1) ** 2.2; sc = edge * (1 - fr) ** .8                    # each scale is proud at its free edge
    H = .012 * sc * np.clip(A * 6, .15, 1); n = np.stack([np.sin(ph) * np.cos(Tt), np.sin(ph) * np.sin(Tt), -np.cos(ph)], -1)
    V = np.stack([R0 * np.cos(Tt), R0 * np.sin(Tt), Z0], -1) + n * H[..., None]; inner = np.stack([(R0[-1] - .03) * np.cos(t), (R0[-1] - .03) * np.sin(t), Z0[-1] - .012], -1)
    c = mesh('cap', np.r_[V.reshape(-1, 3), inner], grid_faces(nu + 1, nv, True), 'cap', np.c_[np.r_[sc.ravel(), np.zeros(nv)], np.zeros(nv * (nu + 1))])
    s = np.linspace(0, 1, 7); v, f, uv = tube(np.c_[.05 * s ** 2, 0 * s, -.16 - .13 * s], np.r_[.024, .016, .014, .013, .013, .016, .019], 10); st = mesh('stem', v, f, 'cap', np.c_[np.full(len(v), .5), np.zeros(len(v))])
    return [nut, c, st]

def group(datas, name):
    e = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(e)
    for d in datas: o = bpy.data.objects.new(d.name, d); bpy.context.scene.collection.objects.link(o); o.parent = e
    return e
