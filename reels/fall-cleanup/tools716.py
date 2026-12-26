"""What the crew carries: backpack blower, ear protection, leaf rake, tarp. Metres, in the person's own space."""
import math, bpy, numpy as np, geo
from world import MAT, mesh, put
from mathutils import Matrix
def rbox(x, y, z, m, bev=.01):
    v = [(a, b, c) for a in x for b in y for c in z]; o = put(mesh('pk', v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m, smooth=False)); q = o.modifiers.new('b', 'BEVEL'); q.width = bev; q.segments = 3; o.data.shade_smooth(); return o
def tb(P, r, m, n=16, disp=None): q = geo.tube(P, r, n, disp); return put(mesh('tb', q[0], q[1], m))
def disc(p, d, r, h, m): d = np.array(d, float); return tb([np.array(p) + d * u * h for u in (0, .02, .12, .88, .98, 1)], np.array([.02, .9, 1, 1, .9, .02]) * r, m, 36)
def group(name, L):
    e = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(e)
    for o in L: o.parent = e
    return e
def blower(B):
    """Pack on the back (origin: between the shoulder blades), tube along its own -y (origin: right hip), muffs round the ears."""
    P = [rbox((-.15, .15), (.0, .03), (-.38, .10), 'black', .012), rbox((-.135, .135), (.04, .20), (-.14, .07), 'oran7', .045), rbox((-.09, .09), (.17, .225), (-.10, .03), 'black', .02), disc((0, .035, -.25), (0, 1, 0), .130, .13, 'black'), disc((0, .165, -.25), (0, 1, 0), .085, .012, 'oran7'), rbox((-.14, .14), (.02, .18), (-.43, -.385), 'black', .015), rbox((.05, .14), (.05, .17), (-.18, -.10), 'black', .02)] + [rbox((-.07, .07), (.222, .230), (-.085 + i * .018, -.077 + i * .018), 'black', .002) for i in range(6)]
    pack = group('pack', P); W = np.abs(B.h['upperarm_l'][0]); st = []
    for sx in (-1, 1): st.append(tb([(sx * .085, .01, .07), (sx * .095, -.06, .125), (sx * .10, -.155, .115), (sx * .105, -.215, .02), (sx * .115, -.215, -.12), (sx * .135, -.12, -.26), (sx * .13, .01, -.33)], .012, 'black', 8, lambda a, d, r: .014 * np.abs(np.cos(a))))
    for o in st: o.parent = pack
    y = np.linspace(-.02, .34, 60); A = [tb(np.c_[0 * y, -y, 0 * y], .040, 'black', 24, lambda a, d, r: .004 * np.sin(d * 260))]
    y = np.array([.32, .33, .36, .37, .78, .79, .82, .83, 1.10, 1.20, 1.202]) + np.arange(11) * 1e-4; r = np.array([.036, .045, .045, .036, .036, .042, .042, .034, .032, .037, .030]); A.append(tb(np.c_[0 * y, -y, 0 * y], r, 'black', 28)); A.append(tb([(0, -.38, .03), (0, -.385, .08), (0, -.40, .15)], .015, 'oran7', 12)); wand = group('wand', A)
    a = np.linspace(0, math.pi, 28); ex, ey, ez = B.rig['ear']; top = B.rig['captop']; E = [disc((s * (ex - .012), ey, ez), (s, 0, 0), .040, .034, 'oran7') for s in (-1, 1)] + [disc((s * (ex + .020), ey, ez), (s, 0, 0), .028, .006, 'black') for s in (-1, 1)] + [tb(np.c_[np.cos(a) * (ex + .014), 0 * a + ey, ez + np.sin(a) * (top - ez + .012)], .007, 'black', 10)]
    return pack, wand, group('muffs', E)
def rake():
    """Origin at the top of the handle, head 1.5 m down along -z, tines spread in x and bend towards -y... the pulling side is +y."""
    A = [tb([(0, 0, 0), (0, 0, -.02), (0, 0, -1.38)], [.012, .0135, .0135], 'wood', 14), tb([(0, 0, -1.32), (0, 0, -1.44)], .018, 'black', 14)]
    for u in np.linspace(-1, 1, 17): x = u * .27; A.append(tb([(u * .012, 0, -1.42), (x * .55, -.012, -1.54), (x * .95, -.010, -1.64), (x, .030, -1.685)], [.0042, .0042, .0036, .0026], 'green7', 6))
    A.append(tb([(-.19, -.012, -1.57), (0, -.014, -1.585), (.19, -.012, -1.57)], .004, 'green7', 6)); return group('rake', A)
RAKE = 1.68
def tarp(g):
    """A tarp full of leaves, pulled along -y by the corner at the origin (hand height 0, ground at -h)."""
    h = .92; n = 70; u, v = np.meshgrid(np.linspace(0, 1, n), np.linspace(-1, 1, n), indexing='ij'); y = .12 + 2.25 * u ** 1.05; w = .03 + .85 * np.clip(u * 1.9, 0, 1) ** 1.1; x = w * v * (1 + .05 * np.sin(u * 17 + v * 3)); lift = h * np.clip(1 - u / .36, 0, 1) ** 1.35; edge = np.abs(v) ** 6 * .16 * np.clip(u * 3 - .6, 0, 1) + np.clip(u - .93, 0, 1) * 1.6
    z = lift - h + .03 + edge + .022 * geo.noise(x * 7, y * 7, 3.) * (1 + 2 * np.clip(1 - u / .4, 0, 1)) + .03 * np.sin(v * 9) * np.clip(1 - u / .45, 0, 1); T = put(mesh('tarp', np.stack([x, y, z], -1).reshape(-1, 3), geo.grid_faces(n, n), 'tarp', np.stack([u, v], -1).reshape(-1, 2))); s = T.modifiers.new('s', 'SOLIDIFY'); s.thickness = .004
    from world import LIB, lay; O = [T]
    for i in range(520):
        a, r = g.uniform(0, 6.283), math.sqrt(g.random()); px, py = r * math.cos(a) * .66, 1.45 + r * math.sin(a) * .72; pz = -h + .05 + .40 * (1 - r ** 2) + g.uniform(-.02, .03); O.append(put(LIB['leaf'][g.integers(16)], (px, py, pz), lay(geo.norm(np.array([px * .9, (py - 1.45) * .9, .55]) + g.normal(0, .35, 3)), g.uniform(0, 6.28)), .1 * g.uniform(.8, 1.15)))
    m = 40; a, r = np.meshgrid(np.linspace(0, 6.283, m), np.linspace(0, 1, 14), indexing='ij'); V = np.stack([r * np.cos(a) * .66, 1.45 + r * np.sin(a) * .72, -h + .02 + .37 * (1 - r ** 2)], -1).reshape(-1, 3); O.append(put(mesh('heap', V, geo.grid_faces(m, 14), 'litter'))); return group('tarpg', O)
