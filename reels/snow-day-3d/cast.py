"""The cast: Walt (the homeowner) and the orange shovel. Everything is modelled here, posed by pose()."""
from kit3d import *
import numpy as np

# ---- materials with some craft in them ----
def m_plaid(sleeve=False):
    k = 'plaid' + str(sleeve)
    if k in __import__('kit3d')._m: return __import__('kit3d')._m[k]
    m = mat(k, '#ffffff', .85, sheen=.5); n = N(m)
    if sleeve:
        s = n('ShaderNodeSeparateXYZ', [n('ShaderNodeTexCoord').outputs['UV']]).outputs; a = n.math('MULTIPLY', s[0], 4.2); b = n.math('MULTIPLY', s[1], 5.0)
    else:
        co = n.obj(); a = n.math('MULTIPLY', n('ShaderNodeTexGradient', [co], gradient_type='RADIAL').outputs[1], 14.0); b = n.math('MULTIPLY', n('ShaderNodeSeparateXYZ', [co]).outputs[2], 6.4)
    st = [n.ss(n.math('PINGPONG', x, 1.0), .47, .53) for x in (a, b)]
    c = n.mix(n.math('MULTIPLY', n.math('ADD', *st), .5), srgb('#C8201C'), srgb('#180B0B')); w = n.noise(260, 2, n.obj())
    n.link(n.mix(n.math('MULTIPLY', w, .22), c, srgb('#2a1210')), 'Base Color'); n.bump(w, .35, .006); return m

def m_knit(name, col, ribs, fine=0):
    m = mat(name, col, .95, sheen=.6); n = N(m); co = n.obj(); g = n('ShaderNodeTexGradient', [co], gradient_type='RADIAL').outputs[1]
    r = n.math('ABSOLUTE', n.math('SINE', n.math('MULTIPLY', g, ribs * PI))); z = n('ShaderNodeSeparateXYZ', [co]).outputs[2]
    k = n.math('ABSOLUTE', n.math('SINE', n.math('ADD', n.math('MULTIPLY', z, 150.), n.math('MULTIPLY', r, 1.6)))); h = n.math('ADD', r, n.math('MULTIPLY', k, .35))
    n.link(n.mix(n.ss(h, 0, .7), tuple(x * .45 for x in srgb(col)[:3]) + (1,), srgb(col)), 'Base Color'); n.bump(h, .8, .012); return m

def m_eye(name='eye', iris='#3F7D4A', edge='#1c3a22'):
    m = mat(name, '#ffffff', .12, coat=1); n = N(m); d = n('ShaderNodeVectorMath', [n('ShaderNodeVectorMath', [n.obj()], operation='NORMALIZE'), (0, -1, 0)], operation='DOT_PRODUCT').outputs['Value']
    c = n.mix(n.ss(d, .835, .85), srgb('#F6F3EE'), srgb(edge)); c = n.mix(n.ss(d, .855, .92), c, srgb(iris)); n.link(n.mix(n.ss(d, .945, .952), c, srgb('#050505')), 'Base Color'); return m

def m_skin():
    m = mat('skin', '#E9A982', .5, sss=.25); n = N(m); co = n.obj(); z = n('ShaderNodeSeparateXYZ', [co]).outputs[2]
    n.link(n.mix(n.math('MULTIPLY', n.noise(9, 2, co), .3), srgb('#EDB18C'), srgb('#D98468')), 'Base Color'); n.bump(n.noise(90, 2, co), .06, .004); return m

def snow_top(m, amount=.35, scale=6):
    """lets snow settle on anything that faces up"""
    n = N(m); s = n.t; old = n.b.inputs['Base Color']; src = old.links[0].from_socket if old.links else tuple(old.default_value)
    up = n('ShaderNodeSeparateXYZ', [n('ShaderNodeNewGeometry').outputs['Normal']]).outputs[2]; f = n.ss(n.math('ADD', up, n.math('MULTIPLY', n.noise(scale, 4, n.obj()), .5)), 1.05 - amount, 1.2 - amount)
    n.link(n.mix(f, src, (.86, .91, 1, 1)), 'Base Color'); n.link(n.math('ADD', n.math('MULTIPLY', f, .3), .6), 'Roughness'); return m

def m_snow():
    m = mat('snow', '#EEF4FF', .62, spec=.35, sheen=.15); n = N(m); co = n.obj()
    h = n.math('ADD', n.math('MULTIPLY', n.noise(3.2, 5, co), 1.), n.math('MULTIPLY', n.noise(38, 3, co), .16)); n.bump(h, .55, .05); return m

def fur(name, src, count, length, r, m, parent=None, comb=(0, 0, 0), curl=0, seed=1, pts=6, keep=None, **k):
    """real hair strands rooted on a mesh"""
    rnd = random.Random(seed); me = src.data; me.calc_loop_triangles(); tr = me.loop_triangles; vs = me.vertices
    ar = np.cumsum([t.area for t in tr]); P = []; rs = []
    while len(P) < count:
        t = tr[int(np.searchsorted(ar, rnd.random() * ar[-1]))]; a, b = rnd.random(), rnd.random()
        if a + b > 1: a, b = 1 - a, 1 - b
        p = vs[t.vertices[0]].co * (1 - a - b) + vs[t.vertices[1]].co * a + vs[t.vertices[2]].co * b; nn = V(t.normal)
        if keep and not keep(p, nn): continue
        L = length * rnd.uniform(.6, 1.15); d = (nn + V(comb) + V([rnd.gauss(0, .22) for _ in range(3)])).normalized(); ph = rnd.random() * 6.28; sx = nn.orthogonal().normalized(); sy = nn.cross(sx); q = []
        for i in range(pts):
            u = i / (pts - 1); w = d + V(comb) * u * .9; q.append(p + w.normalized() * L * u + (sx * math.cos(ph + u * curl) + sy * math.sin(ph + u * curl) - sx * math.cos(ph) - sy * math.sin(ph)) * L * (.22 if curl else .0))
        P.append(q)
    c = bpy.data.hair_curves.new(name); c.add_curves([pts] * count); c.attributes['position'].data.foreach_set('vector', np.array([[*x] for q in P for x in q], 'f').ravel())
    ra = c.attributes.get('radius') or c.attributes.new('radius', 'FLOAT', 'POINT'); ra.data.foreach_set('value', np.array([r * (1 - .75 * (i / (pts - 1)) ** 2) for _ in P for i in range(pts)], 'f'))
    return ob(name, c, m, parent, **k)

def ik(a, b, l1, l2, pole):
    """elbow between a and b, bending toward pole"""
    d = b - a; L = min(d.length, (l1 + l2) * .999); u = d.normalized(); x = (l1 * l1 - l2 * l2 + L * L) / (2 * L); h = math.sqrt(max(0, l1 * l1 - x * x)); p = pole - u * pole.dot(u)
    return a + u * x + (p.normalized() if p.length > 1e-4 else u.orthogonal()) * h, a + u * L

class Face:
    """two eyes with lids and brows, shared by Walt and the shovel"""
    def __init__(s, parent, y, z, gap, r, lid, brow=None, eye=None):
        s.r = r; s.e = []
        for k in (-1, 1):
            b = empty('eyeb', parent, loc=(k * gap, y, z)); e = ball('eye', r, eye or m_eye(), b)
            hemi = [(r * 1.07 * math.cos(a), r * 1.07 * math.sin(a)) for a in [i * PI / 2 / 14 for i in range(15)]]; hemi = [(r * .98, -.0)] + hemi; hemi[-1] = (0, r * 1.07)
            up = lathe('lidU', hemi, lid, b, 40, 0); lo = lathe('lidL', hemi, lid, b, 40, 0)
            w = tube('brow', [(-r * .95, 0, -r * .12), (-r * .3, -r * .16, r * .12), (r * .3, -r * .16, r * .12), (r * .95, 0, -r * .12)], r * .3, brow, parent, [.55, 1, 1, .6]) if brow else None
            s.e.append((k, b, e, up, lo, w))
        s.p = (y, z, gap)
    def pose(s, look=(0, 0), lid=0, brow=0, tilt=0, f=None, lids=None, smile=0):
        """look=(yaw, pitch) in degrees, lid 0 open to 1 shut, tilt > 0 worried, < 0 cross"""
        y, z, g = s.p; r = s.r
        for i, (k, b, e, up, lo, w) in enumerate(s.e):
            L = lids[i] if lids else lid
            e.rotation_euler = (rad(look[1]), 0, rad(look[0])); up.rotation_euler = (rad(lerp(-52, 30, L) - look[1] * -.35), 0, 0); lo.rotation_euler = (PI + rad(lerp(50, 28, max(L, smile))), 0, 0)
            if w: w.location = (k * g, y - r * .72, z + r * (1.28 + brow * .55 - L * .12)); w.rotation_euler = (0, rad(k * tilt), 0)
            if f is not None:
                key(e, f, 'rotation_euler'); key(up, f, 'rotation_euler'); key(lo, f, 'rotation_euler')
                if w: key(w, f, 'location', 'rotation_euler')

class Walt:
    HIP = .46
    def __init__(s):
        plaid = m_plaid(); skin = m_skin(); hair = mat('hair', '#A44A1B', .55); jeans = mat('jeans', '#26364F', .9, sheen=.3, bump=(140, .3)); boot = mat('boot', '#4A2C1A', .45, coat=.2, bump=(30, .15)); sole = mat('sole', '#15110f', .8)
        mitt = m_knit('mitt', '#E0A21C', 26); s.root = empty('Walt'); s.hip = empty('hip', s.root)
        b = lathe('jacket', [(0, -.07), (.2, -.075), (.318, -.07), (.345, -.03), (.358, .06), (.36, .16), (.345, .3), (.3, .47), (.235, .61), (.15, .70), (0, .73)], plaid, s.hip, 64, 1, scale=(1, .88, 1))
        lathe('hem', [(.30, -.10), (.335, -.10), (.352, -.075), (.352, -.04), (.33, -.02)], mat('rib', '#1a1414', .9, sheen=.4), s.hip, 64, 1, scale=(1, .88, 1))
        for z, r in ((.06, .358), (.19, .357), (.32, .34), (.44, .309)): cyl('button', .021, .014, mat('button', '#E8D9B8', .3, coat=.5), s.hip, .004, 24, loc=(0, -r * .88 - .004, z), rot=(rad(90 - (6 if z > .3 else 0)), 0, 0))
        tube('placket', [(.03, -.313, -.05), (.03, -.324, .12), (.03, -.316, .30), (.03, -.262, .48), (.03, -.19, .60)], .006, mat('rib'), s.hip)
        for k in (-1, 1): box('pocket', (.15, .035, .14), plaid, s.hip, .016, loc=(k * .175, -.268, .10), rot=(0, 0, rad(k * 32)))
        s.neck = empty('neck', s.hip, loc=(0, 0, .66))
        # sherpa collar, scarf
        col = blob('collar', [(.17 * math.cos(a) * 1.05, .15 * math.sin(a), .015 * math.sin(a) + .0, .075) for a in [i * 2 * PI / 22 for i in range(22)]], mat('sherpa', '#EFE3CB', 1, sheen=.5), s.neck, .02, 4); fur('sherpaF', col, 8000, .034, .0016, mat('sherpa'), s.neck, curl=7, seed=3)
        # head
        s.head = empty('head', s.neck, loc=(0, 0, .06)); H = s.head
        lathe('skull', [(0, 0), (.13, .012), (.225, .07), (.272, .16), (.288, .27), (.283, .38), (.24, .49), (.14, .57), (0, .60)], skin, H, 56, 1, scale=(1, .94, 1))
        for k in (-1, 1): blob('ear', [(k * .29, .02, .27, .05), (k * .305, .015, .30, .045), (k * .288, .02, .235, .035)], skin, H, .014, 5)
        blob('nose', [(0, -.305, .235, .062), (0, -.27, .27, .05), (-.04, -.275, .222, .036), (.04, -.275, .222, .036)], mat('nose', '#E58A6B', .42, sss=.35), H, .013, 6)
        for k in (-1, 1): ball('cheek', .075, mat('blush', '#E9987A', .55, sss=.3), H, loc=(k * .158, -.196, .222), scale=(1, .34, .72), rot=(0, 0, rad(k * 38)))
        s.face = Face(H, -.215, .335, .098, .078, skin, hair)
        # beard: a soft mass with real strands on it
        arc = [(math.sin(a) * .245, -math.cos(a) * .215, .115 + .1 * (abs(a) / 1.75) ** 2, .078 - .018 * abs(a) / 1.75) for a in [i / 10 * 1.75 for i in range(-10, 11)]]
        chin = [(math.sin(a) * .16, -.17 - .07 * math.cos(a), .055, .085) for a in (-1, -.6, -.2, .2, .6, 1)] + [(0, -.215, .005, .07), (-.06, -.2, .015, .06), (.06, -.2, .015, .06)]
        br = blob('beard', arc + chin, hair, H, .018, 5); fur('beardF', br, 15000, .062, .0015, hair, H, comb=(0, -.25, -.75), seed=5, keep=lambda p, n: n.z < .75)
        mo = blob('tache', [(k * x, -.272 - .012 * (1 - i / 5), .185 - .012 * i * i / 5, .043 - .0042 * i) for k in (-1, 1) for i, x in enumerate((.02, .05, .08, .108, .132, .15))], hair, H, .011, 3); s.mo = mo
        s.moF = [fur('tacheF' + str(k), mo, 4200, .055, .0015, mat('hairL', '#BF5C24', .5), H, comb=(k * .95, -.25, -.55), seed=8 + k, keep=lambda p, n, k=k: p.x * k > -.002) for k in (-1, 1)]
        for k in (-1, 1):
            t = blob('temple', [(k * .268, -.03, .33, .035), (k * .27, .03, .37, .05), (k * .25, .1, .33, .06), (k * .2, .17, .28, .07)], hair, H, .016, 4); fur('templeF', t, 2400, .05, .0015, hair, H, comb=(k * .1, .1, -.7), seed=12 + k)
        # beanie
        navy = m_knit('navy', '#1D3F8F', 34); red = m_knit('cuff', '#D7332B', 46); s.hat = empty('hat', H, loc=(0, .012, .405), rot=(rad(-9), 0, 0))
        lathe('dome', [(.27, .02), (.308, .05), (.31, .12), (.285, .2), (.225, .275), (.13, .325), (0, .342)], navy, s.hat, 64, 2, scale=(1, .97, 1)); lathe('cuff', [(.285, -.012), (.31, -.03), (.332, -.012), (.338, .04), (.332, .095), (.312, .112), (.29, .095)], red, s.hat, 64, 2, scale=(1, .97, 1))
        pom = ball('pom', .05, mat('pomM', '#F3EFE6', 1, sheen=.5), s.hat, 24, loc=(0, 0, .365)); s.pom = pom; fur('pomF', pom, 6500, .062, .0016, mat('pomM'), pom, seed=2)
        s.clump = None
        # limbs
        s.arm = []; s.leg = []
        for k in (-1, 1):
            a = tube('arm', [(0, 0, 0)] * 5, .088, m_plaid(True), None, [1.12, 1.05, .98, .95, .98]); h = empty('hand'); s.arm.append((k, a, h))
            blob('mitten', [(0, 0, -.045, .062, .05, .06), (0, 0, -.085, .066, .046, .06), (0, 0, -.12, .055, .04, .05), (-k * .055, -.012, -.055, .032, .03, .04), (-k * .076, -.018, -.085, .026, .026, .032)], mitt, h, .012, 5)
            lathe('cuffM', [(.055, -.03), (.074, -.035), (.084, -.012), (.084, .03), (.07, .045)], mitt, h, 40, 1)
            g = tube('leg', [(0, 0, 0)] * 4, .115, jeans, None, [1.15, 1.05, .98, 1.0]); f = empty('foot'); s.leg.append((k, g, f))
            blob('boot', [(0, .01, .16, .098, .1, .09), (0, .015, .08, .1, .11, .08), (0, -.07, .06, .095, .1, .062), (0, -.15, .055, .09, .085, .055)], boot, f, .02, 5); blob('sole', [(0, .03 - i * .03, .015, .098 - .002 * abs(i - 2), .07, .024) for i in range(8)], sole, f, .014, 3); cy = lathe('bcuff', [(.1, .2), (.12, .2), (.128, .225), (.12, .25), (.1, .25)], mat('sherpa'), f, 40, 1)
    def pose(s, f=None, pos=(0, 0, 0), yaw=0, crouch=0, lean=0, side=0, twist=0, head=(0, 0, 0), look=(0, 0), lid=0, brow=0, tilt=0, hands=None, hrot=((0, 0, 0), (0, 0, 0)), feet=((-.15, 0, 0), (.15, 0, 0)), squash=0, lids=None, smile=0, elbow=(.8, .3, -.7)):
        """angles in degrees; hands are world points; head = (nod down, turn, roll); lean > 0 tips forward"""
        s.root.location = pos; s.root.rotation_euler = (0, 0, rad(yaw)); s.hip.location = (0, 0, s.HIP - crouch); s.hip.rotation_euler = (rad(lean), rad(side), rad(twist)); q = 1 + squash; s.hip.scale = (1 / math.sqrt(q), 1 / math.sqrt(q), q)
        s.head.rotation_euler = (rad(head[0] - lean * .6), rad(head[2]), rad(head[1])); s.face.pose(look, lid, brow, tilt, f, lids, smile)
        R = Matrix.Translation(pos) @ Matrix.Rotation(rad(yaw), 4, 'Z'); B = R @ Matrix.LocRotScale(s.hip.location, s.hip.rotation_euler, s.hip.scale)
        for i, (k, a, h) in enumerate(s.arm):
            sh = B @ V((k * .235, .0, .555)); tgt = V(hands[i]) if hands else B @ V((k * .42, -.08, .05)); el, tgt = ik(sh, tgt, .30, .30, (B.to_3x3() @ V((k * elbow[0], elbow[1], elbow[2]))))
            inn = B @ V((k * .12, 0, .57)); set_tube(a, [inn, sh, el, el.lerp(tgt, .55), tgt]); d = (el - tgt).normalized(); h.location = tgt
            h.rotation_mode = 'QUATERNION'; qn = (d.to_track_quat('Z', 'Y') @ Euler([rad(x) for x in hrot[i]]).to_quaternion()); h.rotation_quaternion = qn if h.rotation_quaternion.dot(qn) >= 0 else -qn
            if f is not None: key_tube(a, f); key(h, f, 'location', 'rotation_quaternion')
        for i, (k, g, ft) in enumerate(s.leg):
            hp = B @ V((k * .14, 0, .0)); fp = R @ V(feet[i]); an = fp + V((0, 0, .2)); kn, an = ik(hp, an, .19, .19, R.to_3x3() @ V((k * .15, -1, 0))); set_tube(g, [hp + V((0, 0, .06)), hp, kn, an]); ft.location = fp; ft.rotation_euler = (0, 0, rad(yaw + k * 9))
            if f is not None: key_tube(g, f); key(ft, f)
        if f is not None: key(s.root, f); key(s.hip, f); key(s.head, f); key(s.hat, f); key(s.pom, f)

class Shovel:
    """origin at the blade tip, shaft along +Z, face toward -Y"""
    def __init__(s):
        o = mat('orangeP', '#E8590C', .32, coat=.6, bump=(60, .04)); wood = mat('wood', '#C98A4B', .5, coat=.25); n = N(wood); co = n('ShaderNodeMapping', {'Vector': n.obj(), 'Scale': (9, 9, .9)}); n.link(n.mix(n.noise(5, 6, co.outputs[0]), srgb('#A5672F'), srgb('#E0AE72')), 'Base Color'); blk = mat('grip', '#1a1c1e', .45, coat=.3)
        s.root = empty('Shovel'); s.root.rotation_mode = 'QUATERNION'; bm = bmesh.new(); W, Hh = .46, .46; nx, nz = 24, 20; g = []
        for j in range(nz + 1):
            row = []; v = j / nz
            for i in range(nx + 1):
                u = i / nx * 2 - 1; x = u * W / 2 * (1 - .1 * v ** 4); row.append(bm.verts.new((x, -.10 * (abs(u) ** 3) * (1 - .3 * v) - .07 * (1 - v) ** 2 + .0 - .03 * v ** 3, v * Hh + .015 * (1 - u * u) * (v ** 2) * 3)))
            g.append(row)
        for a, b in zip(g, g[1:]):
            for i in range(nx): bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
        bl = ob('blade', from_bm(bm, 'blade'), o, s.root); so = bl.modifiers.new('so', 'SOLIDIFY'); so.thickness = .022; so.offset = 0; bv = bl.modifiers.new('bv', 'BEVEL'); bv.width = .008; bv.segments = 3; sb = bl.modifiers.new('sb', 'SUBSURF'); sb.levels = sb.render_levels = 1
        tube('edge', [(x * .115, -.068 - .10 * abs(x / 2) ** 3, .004) for x in (-2, -1.5, -1, -.5, 0, .5, 1, 1.5, 2)], .014, mat('steel', '#B9C0C4', .4, .3), s.root)
        for x in (-.13, 0, .13): tube('rib', [(x, -.045, .05), (x, .012, .2), (x * .8, .0, .42)], .008, o, s.root)
        blob('socket', [(0, .02, .40 + i * .03, .05 - i * .004) for i in range(6)], o, s.root, .012, 3); cyl('shaft', .021, .80, wood, s.root, .004, loc=(0, .02, .92))
        blob('yoke', [(0, .02, 1.30, .032), (0, .02, 1.335, .034)] + [(k * x, .02, 1.345 + x * .75, .024) for k in (-1, 1) for x in (.02, .045, .07, .085)] + [(k * .088, .02, 1.42 + i * .018, .022) for k in (-1, 1) for i in range(5)], blk, s.root, .009, 3); cyl('dgrip', .022, .2, o, s.root, .008, loc=(0, .02, 1.485), rot=(0, rad(90), 0))
        s.face = Face(s.root, -.028, .27, .088, .068, o, mat('browB', '#3b1704', .6), m_eye('eyeS', '#5a3210', '#26140a'))
    def pose(s, f=None, loc=(0, 0, 0), rot=(0, 0, 0), look=(0, 0), lid=0, brow=0, tilt=0, lids=None):
        q = Euler([rad(x) for x in rot]).to_quaternion(); q = q if q.dot(s.root.rotation_quaternion) >= 0 else -q; s.root.location = loc; s.root.rotation_quaternion = q; s.M = Matrix.LocRotScale(V(loc), q, None); s.face.pose(look, lid, brow, tilt, f, lids)
        if f is not None: key(s.root, f, 'location', 'rotation_quaternion')
    def aim(s, grip, d, face, f=None, **k):
        """hold it by the grip point, blade pointing along d, face turned toward `face`"""
        z = -V(d).normalized(); y = -(V(face) - z * V(face).dot(z)).normalized(); x = y.cross(z); M = Matrix((x, y, z)).transposed(); o = V(grip) - z * 1.485; s.pose(f, tuple(o), tuple(math.degrees(a) for a in M.to_euler()), **k)
    def at(s, z, x=0, y=.02): return s.M @ V((x, y, z))
