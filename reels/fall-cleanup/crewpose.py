"""Poses the crew. Everything is given in the person's own space, in metres, facing -y, and solved by hand:
planted feet, a hip that carries the weight, hands that really hold the tool. walk() is a normal work walk."""
import bpy, math, numpy as np
from mathutils import Matrix
R_ = math.radians; nz = lambda v: np.asarray(v, float) / (np.linalg.norm(v) + 1e-12)
def rot(ax, a):
    x, y, z = nz(ax); c, s = math.cos(a), math.sin(a); C = 1 - c; return np.array([[c + x * x * C, x * y * C - z * s, x * z * C + y * s], [y * x * C + z * s, c + y * y * C, y * z * C - x * s], [z * x * C - y * s, z * y * C + x * s, c + z * z * C]])
def between(a, b):
    a, b = nz(a), nz(b); v = np.cross(a, b); s = np.linalg.norm(v); return np.eye(3) if s < 1e-9 else rot(v, math.atan2(s, a @ b))
def frame(a, f): a = nz(a); f = nz(f - a * (np.asarray(f) @ a)); return np.stack([a, f, np.cross(a, f)], 1)
X, Y, Z = np.eye(3)
class Body:
    def __init__(s, path, key):
        with bpy.data.libraries.load(path) as (a, b): b.objects = [n for n in a.objects if n.startswith(key + '_')]
        s.obs = [o for o in b.objects if o]; sc = bpy.context.scene; [sc.collection.objects.link(o) for o in s.obs]; s.rig = next(o for o in s.obs if o.type == 'ARMATURE'); s.who = key
        B = s.rig.data.bones; s.order = [b.name for b in B]; s.par = {b.name: b.parent.name if b.parent else None for b in B}; s.R = {b.name: np.array(b.matrix_local) for b in B}; s.h = {b.name: np.array(b.head_local) for b in B}; s.t = {b.name: np.array(b.tail_local) for b in B}
        s.props = []; s.last = {}; s.rig.rotation_mode = 'QUATERNION'; [setattr(b, 'rotation_mode', 'QUATERNION') for b in s.rig.pose.bones]
        s.sole = s.h['ball_l'][2] - .0; s.leg = np.linalg.norm(s.h['thigh_l'] - s.h['foot_l']); s.H = s.h['pelvis'][2]
    def place(s, x, y, z, yaw): m = np.eye(4); m[:3, :3] = rot(Z, yaw) * 10; m[:3, 3] = (x, y, z); s.M = m; s.rig.matrix_world = Matrix(m.tolist())
    # P[b] is the whole-body rotation of a bone away from its rest direction, plus where its head is
    def fk(s, b, Q=None):
        """Default place of a bone carried by its parent, turned by Q (body space) about its own head."""
        p = s.par[b]; Rp, hp = s.P[p]; h = hp + Rp @ (s.h[b] - s.h[p]); s.P[b] = ((Q @ Rp) if Q is not None else Rp, h)
    def two(s, a, b, c, target, hint):
        """Two-bone reach: a-b-c lands c on target, with the middle joint pushed towards hint."""
        s.fk(a); Ra, ha = s.P[a]; l1, l2 = np.linalg.norm(s.h[b] - s.h[a]), np.linalg.norm(s.h[c] - s.h[b]); d = target - ha; D = np.linalg.norm(d); D2 = min(D, (l1 + l2) * .998); u = d / D; x = (l1 ** 2 - l2 ** 2 + D2 ** 2) / (2 * D2); r = math.sqrt(max(l1 ** 2 - x ** 2, 0)); n = nz(np.asarray(hint, float) - u * (np.asarray(hint) @ u)); mid = ha + u * x + n * r; end = ha + u * D2
        # turn the bend plane with the limb so the cloth and the knee or elbow face the right way
        def aim(R0, d0, p0, d1, p1): return frame(d1, p1) @ frame(R0 @ d0, R0 @ p0).T @ R0
        d1, d2 = s.h[b] - s.h[a], s.h[c] - s.h[b]; bend0 = nz(d1) - nz(d2) + np.array([0, 1e-4, 0]); s.P[a] = (aim(np.eye(3), d1, bend0, mid - ha, n), ha); s.P[b] = (aim(np.eye(3), d2, bend0, end - mid, n), mid); s.P[c] = (s.P[b][0], end); return D - D2
    def pose(s, hip=(0, 0, 0), hrot=(0, 0, 0), bend=(0, 0, 0), look=(0, 0, 0), shoulders=None, feet=None, hands=None, elbows=None, curl=None, breathe=0.):
        """hip: offset; hrot: pelvis pitch, roll, yaw; bend: spine pitch (forward +), roll, twist; look: head pitch (down +), yaw, roll relative to the chest."""
        E = lambda p, r, y: rot(Z, R_(y)) @ rot(X, R_(p)) @ rot(Y, R_(r)); s.P = {'Root': (np.eye(3), np.zeros(3))}; Hp = E(*hrot); s.P['pelvis'] = (Hp, s.h['pelvis'] + hip)
        q = E(bend[0] / 3, bend[1] / 3, bend[2] / 3)
        for b in ('spine_01', 'spine_02', 'spine_03'): s.fk(b); Rr, h = s.P[b]; s.P[b] = (Rr @ q, h)
        for b, w in (('neck_01', .4), ('head', .6)): s.fk(b); Rr, h = s.P[b]; s.P[b] = (Rr @ E(look[0] * w, look[2] * w, look[1] * w), h)
        Rc = s.P['spine_03'][0]; gap = 0
        for i, k in enumerate('lr'):
            sg = 1 if k == 'l' else -1; f = feet[i]; pos = np.array(f[0], float); pit, yaw = f[1], f[2]; Rf = rot(Z, R_(yaw)) @ rot(X, R_(-pit)); th, ca, fo, ba = f'thigh_{k}', f'calf_{k}', f'foot_{k}', f'ball_{k}'
            # pos is where the ball of the foot touches; pitch > 0 lifts the heel, < 0 lifts the toe (then it turns about the heel)
            ball = s.h[ba]; heel = np.array([s.h[fo][0], s.h[fo][1] + .045, ball[2]]); piv = ball if pit >= 0 else heel; tgt = pos + (piv - ball) @ rot(Z, R_(yaw)).T + Rf @ (s.h[fo] - piv); gap = max(gap, s.two(th, ca, fo, tgt, rot(Z, R_(yaw * .6)) @ np.array([sg * .10, -1, .05]))); s.P[fo] = (Rf, s.P[fo][1]); s.fk(ba); s.P[ba] = (rot(Z, R_(yaw)) @ rot(X, R_(-min(pit, 0))) if pit > 0 else Rf, s.P[ba][1])
            cl, ua, la, ha = f'clavicle_{k}', f'upperarm_{k}', f'lowerarm_{k}', f'hand_{k}'; s.fk(cl); hd = hands[i]
            if shoulders: s.P[cl] = (Rc @ rot(Y, R_(-sg * shoulders[i][0])) @ rot(Z, R_(-sg * shoulders[i][1])), s.P[cl][1])
            w0 = s.h[ha]; kn = (s.h[f'index_01_{k}'] + s.h[f'middle_01_{k}'] + s.h[f'ring_01_{k}'] + s.h[f'pinky_01_{k}']) / 4; ax0 = nz(s.h[f'index_01_{k}'] - s.h[f'pinky_01_{k}']); f0 = nz(kn - w0); pn0 = nz(np.cross(f0, ax0)) * sg; F0 = frame(ax0, f0); grip0 = w0 + (kn - w0) * .92 + pn0 * .030
            if hd[0] == 'grip':        # ('grip', point, shaft direction thumb-side): the fist closes round the shaft
                p, sh = np.array(hd[1], float), nz(hd[2]); fd = hd[3] if len(hd) > 3 else None; w = p.copy()
                for _ in range(4):
                    s.two(ua, la, ha, w, elbows[i]); el = s.P[la][1]; f = p - el if fd is None else np.asarray(fd, float); Rh = frame(sh, f) @ F0.T; w = p - Rh @ (grip0 - w0)
                gap = max(gap, s.two(ua, la, ha, w, elbows[i])); cv = 74
            else:                      # ('hang', wrist position, finger direction, thumb direction)
                gap = max(gap, s.two(ua, la, ha, np.array(hd[1], float), elbows[i])); Rh = frame(hd[3], hd[2]) @ F0.T; cv = 22
            if curl: cv = curl[i]
            we = s.P[ha][1]; Rl, hl = s.P[la]; T = Rh @ Rl.T; axl = nz(we - hl); tw = 2 * math.atan2(np.array([T[2, 1] - T[1, 2], T[0, 2] - T[2, 0], T[1, 0] - T[0, 1]]) @ axl / 2, 1 + np.trace(T) / 2 + .5) if np.trace(T) > -.99 else 0.; s.P[la] = (rot(axl, max(-1.3, min(1.3, tw * .5))) @ Rl, hl); s.P[ha] = (Rh, we); flex = Rh @ ax0 * -sg
            if (np.cross(flex, Rh @ f0) @ (Rh @ pn0)) < 0: flex = -flex
            for j, fg in enumerate(('index', 'middle', 'ring', 'pinky')):
                for n in (1, 2, 3): s.fk(f'{fg}_0{n}_{k}', rot(flex, R_(cv * (.72, 1.05, .75)[n - 1] * (1 + .06 * j))))
            if getattr(s, 'thumb_up', None) == k: q = nz(Rh @ pn0); q = q if np.cross(q, Rh @ f0) @ np.asarray(hd[3], float) > 0 else -q; s.fk(f'thumb_01_{k}', rot(q, R_(55)))
            for n in (1, 2, 3): getattr(s, 'thumb_up', None) == k or s.fk(f'thumb_0{n}_{k}', rot(nz(Rh @ (f0 * .75 + pn0 * -.2)) * 1., R_(cv * .22 * sg * (1 if n < 3 else .6))) @ rot(flex, R_(cv * .20)))
        s.write(); return gap
    def write(s):
        A = {}
        for b in s.order:
            Q, h = s.P[b] if b in s.P else (s.fk(b), s.P[b])[1]; m = np.eye(4); m[:3, :3] = Q @ s.R[b][:3, :3]; m[:3, 3] = h; A[b] = m; p = s.par[b]; base = s.R[b] if p is None else A[p] @ np.linalg.inv(s.R[p]) @ s.R[b]; s.rig.pose.bones[b].matrix_basis = Matrix((np.linalg.inv(base) @ m).tolist())
        for o, b, off in s.props: Q, h = s.P[b]; m = np.eye(4); m[:3, :3] = Q; m[:3, 3] = h - Q @ s.h[b]; o.matrix_world = Matrix((s.M @ m @ off).tolist())
    def key(s, f):
        s.rig.keyframe_insert('location', frame=f); s.rig.keyframe_insert('rotation_quaternion', frame=f); s.rig.keyframe_insert('scale', frame=f)
        for b in s.order:
            if b[:5] in ('Root',): continue
            q = s.rig.pose.bones[b]; L = s.last.get(b); L is not None and setattr(q, 'rotation_quaternion', (lambda z: (z.make_compatible(L), z)[1])(q.rotation_quaternion.copy())); s.last[b] = q.rotation_quaternion.copy(); q.keyframe_insert('rotation_quaternion', frame=f); (b in ('pelvis',) or 'foot' in b or 'calf' in b or 'lowerarm' in b or 'hand' in b) and q.keyframe_insert('location', frame=f)
    def off(s, b, m): Q, h = s.P[b]; q = np.eye(4); q[:3, :3] = Q; q[:3, 3] = h - Q @ s.h[b]; return s.M @ q @ m
    def at(s, b, p): Q, h = s.P[b]; return h + Q @ (np.asarray(p, float) - s.h[b])
    def w(s, p): return s.M[:3, :3] @ np.asarray(p, float) + s.M[:3, 3]
def gait(B, d, step=.68, lift=.10, half=.085, dig=0.):
    """Feet, hip and swing for a walk that has covered d metres. Feet stay planted on the ground between steps."""
    st = 2 * step; out = []; ph = d / st; leg = B.leg
    for k, off in (('l', 0.), ('r', .5)):
        sg = 1 if k == 'l' else -1; u = (ph + off) % 1.; duty = .60
        if u < duty: v = u / duty; y = -step * .60 + st * duty * v; z = 0.; pit = -18 * max(0, 1 - v / .14) ** 1.2 + 42 * max(0, (v - .66) / .34) ** 1.5
        else: v = (u - duty) / (1 - duty); e = v * v * (3 - 2 * v); y0 = -step * .60 + st * duty; y = y0 + (-step * .60 - y0) * e; z = lift * math.sin(math.pi * v) ** 1.1 * (1 - .35 * v); pit = 42 * (1 - v) ** 1.6 - 18 * max(0, (v - .55) / .45)
        out.append(((sg * half, y + B.h['ball_l'][1] + .10, B.h['ball_l'][2] + z), pit, sg * 7))
    a = 2 * math.pi * ph; c2 = math.cos(2 * (a - .30 * math.pi)); hip = (.022 * math.cos(a - .55 * math.pi), 0, -.045 - .018 * c2); return out, hip, a
def walk(B, d, arms, step=.68, look=(4, 0, 0), lean=4., **kw):
    """arms: function(phase) -> hands, elbows."""
    feet, hip, a = gait(B, d, step); s = math.cos(a - .1 * math.pi); hands, elbows, *r = arms(B, a, s); return B.pose(hip=hip, hrot=(lean * .5, 2.5 * math.cos(a - .55 * math.pi), 5 * s), bend=(lean, -2.5 * math.cos(a - .55 * math.pi), -9 * s), look=(look[0], look[1] + 4 * s, 0), feet=feet, hands=hands, elbows=elbows, **(r[0] if r else {}), **kw)
def swing(B, k, a, amt=1.):
    """A free arm that swings opposite to its leg."""
    sg = 1 if k == 'l' else -1; s = math.cos(a - .1 * math.pi + (0 if k == 'l' else math.pi)); sh = B.h[f'upperarm_{k}']; L = np.linalg.norm(B.h[f'lowerarm_{k}'] - sh) + np.linalg.norm(B.h[f'hand_{k}'] - B.h[f'lowerarm_{k}']); t = R_(4 + 23 * s * amt); return ('hang', sh + np.array([sg * .10, 0, 0]) + rot(X, t) @ np.array([0, -.05, -L * .965]) + [0, 0, -.045], rot(X, t) @ np.array([-sg * .05, -.18, -1]), np.array([-sg * .25, -1, .1])), np.array([sg * .35, 1, -.1])
