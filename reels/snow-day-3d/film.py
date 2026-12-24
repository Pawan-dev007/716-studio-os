"""Snow Day: a 716 Lawn Care short. Modelled, animated, lit and rendered in Blender.
   python film.py <shot|all> [--pct 100] [--spp 32] [--frames 0,10,20 | --step 6] [--out DIR] [--blend]"""
import sys, argparse, time; sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from world import *; from look import *
FPS = 24; G = 9.8
SHOTS = dict(s1=4.25, s2=2.25, s3=2.125, s4=2.125, s5=3.0, s6=3.75)
CAPS = dict(s1=[('6 AM. Again.', .185, .66, (-1, 1.32))], s3=[("716's got it.", .205, .64, (.25, 9))], s5=[('Put the\nshovel down.', .16, .76, (.2, 9))], s6=[('Snow plowing.\nFree estimates.', .125, .77, (1.4, 9))])   # text, size, height, on/off
HOME = (2.62, -2.35)      # where Walt stands
UP = V((0, 0, 1))

class Shot:
    def __init__(s, name): s.name = name; s.sec = SHOTS[name]; s.n = round(s.sec * FPS); s.plow = None; s.extra = None; s.caps = []
    def bake(s, fn):
        for f in range(-1, s.n + 2): fn(f / FPS, f)

def chunks(n, sec, spawn, seed=1, r=(.02, .07), floor=None, life=1.1):
    """snow thrown through the air. spawn(rnd) -> (t0, position, velocity)"""
    rn = random.Random(seed); m = bpy.data.materials['snow']; kinds = [blob('chunk%d' % i, [(rn.uniform(-.5, .5), rn.uniform(-.5, .5), rn.uniform(-.4, .4), rn.uniform(.5, .8)) for _ in range(4)], m, None, .22, 3, loc=(0, 0, -9)).data for i in range(3)]
    for i in range(n):
        t0, p, v = spawn(rn); p, v = V(p), V(v); q = rn.uniform(*r) * rn.uniform(.5, 1); o = ob('c', kinds[i % 3], None, None, scale=q); sp = V([rn.uniform(-9, 9) for _ in range(3)]); a, b = int(t0 * FPS), int((t0 + life) * FPS) + 1
        for f in [a - 1] + list(range(max(a, -1), min(b, int(sec * FPS) + 3))):
            t = f / FPS - t0
            if t < 0: o.location = p + V((0, 0, 0)); o.scale = (0,) * 3
            else:
                x = p + v * t * (1 - .12 * t) - UP * G * t * t / 2; fl = floor(x) if floor else 0; dead = x.z < fl; o.location = x if not dead else V((x.x, x.y, fl - .2)); o.scale = (q,) * 3 if not dead else (0,) * 3; o.rotation_euler = sp * t
                if dead: key(o, f); break
            key(o, f)

def powder(n, sec, spawn, seed=2, per=90, r=(.004, .011), life=1.3):
    """bursts of fine snow dust: each burst is one mesh that flies and opens up"""
    rn = random.Random(seed); m = bpy.data.materials.get('flake') or mat('flake', '#FFFFFF', .7, emit='#C9DBFF', power=.35); b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=1, radius=1); ico = [V(v.co) for v in b.verts]; b.verts.index_update(); F = [[v.index for v in f.verts] for f in b.faces]; b.free()
    for i in range(n):
        t0, p, v = spawn(rn); p, v = V(p), V(v); vs, fs = [], []
        for _ in range(per):
            c = V((rn.gauss(0, 1), rn.gauss(0, 1), rn.gauss(0, 1))) * .42; q = rn.uniform(*r); k = len(vs); vs += [c + x * q for x in ico]; fs += [[k + j for j in f] for f in F]
        me = bpy.data.meshes.new('pw'); me.from_pydata(vs, [], fs); me.materials.append(m); o = ob('pw', me)
        for f in range(int(t0 * FPS) - 1, min(int((t0 + life) * FPS), int(sec * FPS) + 3)):
            t = f / FPS - t0; o.scale = (0,) * 3 if t < 0 or t > life - .09 else (.25 + 1.5 * t ** .6,) * 3; tt = max(t, 0); o.location = p + v * tt * (1 - .3 * tt) - UP * 1.9 * tt * tt; key(o, f, 'location', 'scale')

def caption(sh, s, size=.2, y=.60, t=(0, 99), d=None, col='#FFFFFF'):
    """solid text that rides with the camera, d metres away (at the focus distance so it stays sharp)"""
    cam = bpy.context.scene.camera; d = d or cam.data.dof.focus_distance or 4; k = d * 36 / cam.data.lens / 2
    o = empty('capR', cam, loc=(0, y * k, -d)); A = text('cap', s, size * k, mat('cap' + col, col, .5, emit=col, power=.9), o, .001 * k, .0); B = text('capB', s, size * k, mat('capB', '#0B2E12', .6, emit='#0B2E12', power=.5), o, 0, 0, loc=(0, 0, -.03 * k)); ring = [A, B]
    for i in range(16): c = ob('capB', B.data, None, o, loc=(math.cos(i * PI / 8) * .02 * k, math.sin(i * PI / 8) * .02 * k - .004 * k, -.03 * k)); ring.append(c)
    for q in ring: q.visible_shadow = q.visible_diffuse = q.visible_glossy = False
    def fr(t0, f): a = back(t0, t[0], t[0] + .35); z = 1 - ease(t0, t[1] - .18, t[1]); q = max(a * z, 0) if t0 >= t[0] else 0; o.scale = (q,) * 3; key(o, f, 'scale')
    sh.bake(fr); return o

def text_layer(name, a):
    """captions on their own transparent layer, always full size, so they stay razor sharp"""
    reset(); sc = setup(spp=24, fps=FPS); sc.render.film_transparent = True; sc.cycles.use_denoising = False; sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'; sc.render.image_settings.color_mode = 'RGBA'; camera((0, -10, 0), (0, 0, 0), 50); sh = Shot(name); sh.sec = SHOTS[name]
    for c in CAPS.get(name, []): caption(sh, *c, d=4)
    return sh, sc

def clump(parent, m): return blob('hatsnow', [(0, 0, .33, .19, .18, .09), (.13, -.06, .27, .13), (-.14, -.02, .28, .13), (.02, .12, .28, .15), (-.05, -.15, .26, .12), (.21, .03, .19, .09), (-.22, -.06, .19, .08), (.0, .0, .40, .13), (.05, -.02, .47, .08)], m, parent, .022, 5, .02, 8)

def steam(parent, sec, sh):
    m = bpy.data.materials.new('steam'); n = N(m); n.b.inputs['Base Color'].default_value = (1, 1, 1, 1); n.b.inputs['Emission Color'].default_value = (.8, .85, 1, 1); n.b.inputs['Emission Strength'].default_value = .5; fz = n('ShaderNodeLayerWeight', [.35]).outputs['Facing']; n.link(n.math('MULTIPLY', n.math('POWER', n.math('SUBTRACT', 1., fz), 1.7), .055), 'Alpha')
    ps = [(i, ball('steam', .062, m, parent, 24)) for i in range(16)]
    for i, o in ps: o.visible_shadow = False
    def fr(t, f):
        for i, o in ps: u = (t * .55 + i / 16) % 1; o.location = (math.sin(i * 2.4 + u * 5) * .028 * (.4 + 1.6 * u), 0, .06 + u * .42); q = (.35 + 1.5 * u) * min(1, u * 6) * (1 - u) ** .5; o.scale = (q, q, q * 1.35); key(o, f, 'location', 'scale')
    sh.bake(fr)

def mug():
    r = empty('mug'); m = mat('mugM', '#2E8B34', .25, coat=.8); lathe('cup', [(0, 0), (.05, 0), (.06, .012), (.062, .06), (.062, .125), (.057, .13), (.052, .125), (.052, .03), (0, .025)], m, r, 40, 1); tube('ear', [(.055, 0, .105), (.11, 0, .115), (.115, 0, .03), (.055, 0, .03)], .011, m, r); cyl('cocoa', .052, .01, mat('cocoa', '#3a1a0c', .15, coat=1), r, .002, loc=(0, 0, .108)); return r

# ---------------------------------------------------------------- shots
def s1(sh):
    """He shovels. He is proud. It comes back."""
    sn = street(); sn.holes = [(HOME[0], HOME[1], .62, .36, .10), (HOME[0] - .5, HOME[1] - .75, .55, .30, .08)]; sn.set(-99); W = Walt(); S = Shovel(); hx, hy = HOME; gz = .16; m = bpy.data.materials['snow']
    load = blob('load', [(0, 0, 0, .2, .17, .12), (.09, .05, .06, .12), (-.1, .0, .05, .13), (.0, .06, .1, .11)], m, None, .028, 5, .03, 6); hat = clump(W.hat, m); sh_ = [blob('shs', [(0, 0, 0, .09, .08, .05), (.05, .02, -.01, .06), (-.05, 0, -.015, .055)], m, W.hip, .018, 4, loc=(k * .2, .0, .645), rot=(0, rad(k * 24), 0)) for k in (-1, 1)]
    T0, HIT = 1.28, 2.42; org = V((hx, hy, gz))
    gk = [(0, (.10, -.36, .98)), (.30, (.06, -.46, .84)), (.52, (.16, -.40, .72)), (.95, (.22, -.30, .92)), (1.08, (.24, -.26, .80)), (1.30, (.10, -.44, 1.22)), (1.48, (.12, -.42, 1.18)), (1.95, (.68, -.22, 1.75)), (9, (.68, -.22, 1.75))]
    dk = [(0, (-.40, -.62, -.62)), (.30, (-.42, -.66, -.66)), (.52, (-.50, -.80, -.30)), (.95, (-.52, -.86, .02)), (1.08, (-.52, -.86, -.10)), (1.30, (-.30, -.62, .72)), (1.48, (-.30, -.62, .66)), (1.95, (-.02, -.04, -1)), (9, (-.02, -.04, -1))]
    fk = [(0, (0, -.6, .8)), (1.35, (0, -.5, .85)), (1.95, (-.12, -1, 0)), (9, (-.12, -1, 0))]
    def fr(t, f):
        shake = .012 * math.sin(t * 70) * ease(t, .5, .7) * (1 - ease(t, 1.0, 1.1)); hit = t - HIT; sq = -.24 * math.exp(-hit * 7) * math.cos(hit * 17) if hit > 0 else 0
        g = org + V(track(t, gk)) + V((shake, 0, shake)); S.aim(g, track(t, dk), track(t, fk), f, look=track(t, [(0, (0, 0)), (1.9, (0, 0)), (2.05, (-6, 0)), (2.5, (-6, 0)), (2.75, (-34, -26)), (3.45, (-34, -26)), (3.6, (-4, 0))]), lid=track(t, [(0, 1), (1.4, 1), (1.7, .1), (2.38, .1), (2.44, .75), (2.7, .1), (3.45, .1), (3.62, .5)]) if t < 3.95 else .5, brow=track(t, [(0, 0), (2.4, 0), (2.6, .5)]), tilt=10)
        two = 1 - ease(t, 1.42, 1.75); hl = lerp(S.at(1.02), S.at(1.36), 0); a = S.at(.74); hipL = org + V((-.40, -.10, .60)) ; hR = S.at(1.40) if two > .5 else S.at(lerp(1.4, 1.04, 1 - two * 2)); hL = a * two + hipL * (1 - two)
        W.pose(f, (hx, hy, gz), yaw=track(t, [(0, -14), (1.0, -20), (1.35, 6), (1.8, 4), (9, 4)]), crouch=track(t, [(0, .03), (.32, .10), (.55, .13), (.95, .06), (1.08, .13), (1.30, 0), (2.38, 0), (2.47, .13), (2.8, .02)]), lean=track(t, [(0, 14), (.32, 24), (.55, 24), (.95, 6), (1.08, 16), (1.32, -8), (1.8, -7), (2.38, -7), (2.47, 9), (2.85, 0)]), side=track(t, [(1.3, 0), (1.8, -3), (9, -3)]), squash=sq * .55,
               head=track(t, [(0, (14, -10, 0)), (.55, (12, -12, 0)), (1.08, (6, -8, 0)), (1.34, (-16, 0, 0)), (1.62, (-10, 0, 0)), (1.95, (-6, -3, 5)), (2.38, (-6, -3, 5)), (2.47, (16, 0, 0)), (2.85, (3, 0, 0)), (3.7, (3, 0, 0)), (3.95, (5, 0, 4))]), look=track(t, [(0, (-14, 20)), (1.0, (-10, 14)), (1.32, (0, -22)), (1.6, (0, -14)), (1.9, (0, 0)), (2.9, (0, 2)), (3.12, (0, -30)), (3.42, (0, -30)), (3.6, (0, 2))]),
               lid=max(track(t, [(0, .2), (.5, .55), (1.05, .7), (1.32, 0), (1.7, .1), (1.9, .42), (2.36, .42), (2.43, 1), (2.82, 1), (2.96, .42), (3.1, .2), (3.45, .2), (3.6, .46)]), 1 - abs(t - 3.86) / .09), smile=track(t, [(1.7, 0), (1.95, 1), (2.36, 1), (2.45, 0)]), brow=track(t, [(0, 0), (.55, -.5), (1.08, -.6), (1.35, .9), (1.95, .6), (2.38, .6), (2.46, -.5), (2.95, 0), (3.12, .5), (3.6, -.1)]), tilt=track(t, [(0, 4), (.6, -14), (1.1, -14), (1.4, 6), (2.4, 4), (2.9, 0), (3.6, -4)]),
               hands=[tuple(hL), tuple(hR)], feet=((-.16, .02, 0), (.17, -.02, 0)), elbow=(.9, .35, -.5))
        rel = max(0, t - T0); tip = S.at(.27, 0, -.09)
        if t < .42: load.scale = (0,) * 3; load.location = tip
        elif t < T0: load.scale = (back(t, .42, .62),) * 3; load.location = tip; s1.rel = tip.copy()
        else: k = min(1, rel / (HIT - T0)); a = s1.rel; b = V((hx, hy - .03, gz + 1.70)); T = HIT - T0; vz = (b.z - a.z) / T + G * T / 2; load.location = V((lerp(a.x, b.x, k), lerp(a.y, b.y, k), a.z + vz * rel - G * rel * rel / 2)); load.rotation_euler = (rel * 5, rel * 3, 0); load.scale = (1.25,) * 3 if t < HIT else (0,) * 3
        key(load, f); q = 0 if hit < 0 else 1 + .35 * math.exp(-hit * 8) * math.cos(hit * 20); hat.scale = (q * 1.02, q * 1.02, q * (1 if hit < 0 else 1 - .35 * math.exp(-hit * 9))); key(hat, f, 'scale')
        for o in sh_: o.scale = (back(t, HIT, HIT + .16) if hit > 0 else 0,) * 3; key(o, f, 'scale')
        camera((1.72 + .10 * ease(t, 0, 4.2), -7.0 + .75 * ease(t, .3, 4.1), 1.42), (hx + .14, hy, 1.30 + .1 * ease(t, 1.1, 1.4) - .06 * ease(t, 2.35, 2.5)), 46, fstop=1.6, focus=(hx, hy - .25, 1.5)); key(bpy.context.scene.camera, f, 'location', 'rotation_euler')
    sh.bake(fr); top = V((hx, hy - .02, gz + 1.92))
    chunks(110, sh.sec, lambda r: (HIT + r.uniform(0, .03), top + V((r.gauss(0, .1), r.gauss(0, .1), r.uniform(-.06, .06))), (r.gauss(0, 1.5), r.gauss(-.5, 1.3), r.uniform(.2, 2.4))), 5, (.02, .055), lambda p: .42); powder(9, sh.sec, lambda r: (HIT + r.uniform(0, .05), top, (r.gauss(0, .9), r.gauss(-.2, .8), r.uniform(.1, 1.2))), 6, 110)
    chunks(45, sh.sec, lambda r: (T0 + r.uniform(-.25, .1), s1.rel + V((r.gauss(0, .1), r.gauss(0, .1), 0)), (r.gauss(0, .8), r.gauss(0, .7), r.uniform(.5, 3.5))), 7, (.015, .045), lambda p: .42)
    area('key', (-.6, -5.6, 3.0), (hx, hy, 1.3), 1.5, 330, '#FFD2A0'); area('fill', (3.6, -6.6, 1.6), (hx, hy, 1.2), 2.4, 70, '#A9C8FF'); area('rim', (4.7, -.6, 3.3), (hx, hy, 1.4), .9, 230, '#7FB0FF'); flakes((2.2, -2.8, 2.4), (6, 5, 5), 1200, sh.sec)

def s2(sh):
    """The two of them share a look. Then headlights."""
    sn = street(); hx, hy = HOME; sn.holes = [(hx, hy, .62, .36, .10)]; sn.set(-99); W = Walt(); S = Shovel(); gz = .16; m = bpy.data.materials['snow']; clump(W.hat, m); org = V((hx, hy, gz))
    for k in (-1, 1): blob('shs', [(0, 0, 0, .09, .08, .05), (.05, .02, -.01, .06), (-.05, 0, -.015, .055)], m, W.hip, .018, 4, loc=(k * .2, .0, .645), rot=(0, rad(k * 24), 0))
    hl = area('sweep', (-3.4, -7.5, 1.3), (hx, hy, 1.4), .7, 0, '#FFE0A8'); am = area('amber', (-3.0, -7.0, 2.4), (hx, hy, 1.4), .5, 0, '#FF7A12')
    def fr(t, f):
        S.aim(org + V((.68, -.22, 1.75)), (-.02, -.04, -1), (-.16, -1, 0), f, look=track(t, [(0, (-4, 0)), (.12, (-4, 0)), (.32, (-38, -28)), (.95, (-38, -28)), (1.18, (-26, -4)), (9, (-26, -4))]), lid=max(track(t, [(0, .45), (.3, .3), (1.0, .3), (1.22, -.12)]), 1 - abs(t - .72) / .08), brow=track(t, [(.95, .2), (1.25, 1.1)]), tilt=track(t, [(0, 12), (1, 12), (1.25, 16)]))
        j = .02 * math.exp(-max(0, t - 1.2) * 9) * math.sin(max(0, t - 1.2) * 40) if t > 1.2 else 0
        W.pose(f, (hx, hy, gz), yaw=track(t, [(0, 6), (.95, 10), (1.3, -12)]), lean=track(t, [(0, 0), (1.0, 2), (1.25, -5)]), crouch=j, head=track(t, [(0, (5, 0, 4)), (.10, (5, 0, 4)), (.42, (10, 30, -4)), (.95, (10, 30, -4)), (1.28, (-3, -26, 0)), (9, (-3, -26, 0))]), look=track(t, [(0, (0, 2)), (.08, (0, 2)), (.28, (26, 20)), (.98, (26, 20)), (1.14, (-20, 0)), (1.5, (-14, 0))]), lid=max(track(t, [(0, .46), (.95, .40), (1.18, -.22)]), 1 - abs(t - .62) / .09), brow=track(t, [(0, -.1), (.5, .2), (1.0, .2), (1.24, 1.5)]), tilt=track(t, [(0, -4), (.5, 6), (1.25, 12)]), smile=0, hands=[tuple(org + V((-.42, -.08, .50 + track(t, [(1.05, 0), (1.3, .12)])))), tuple(S.at(1.04))], feet=((-.16, .02, 0), (.17, -.02, 0)), elbow=(.9, .35, -.5))
        hl.data.energy = 230 * ease(t, .92, 1.9); hl.data.keyframe_insert('energy', frame=f); am.data.energy = 260 * ease(t, .85, 1.2) * (max(0, math.sin((t - .85) * 2 * PI * 1.9)) ** 2); am.data.keyframe_insert('energy', frame=f); hl.location = (lerp(-5, -1.0, ease(t, .9, 2.25)), -7.5, 1.3); key(hl, f, 'location')
        camera((1.98, -5.35 + .32 * ease(t, 0, 2.2), 1.50), (hx + .22, hy, 1.27), 47, fstop=1.6, focus=(hx, hy - .25, 1.5)); key(bpy.context.scene.camera, f, 'location', 'rotation_euler')
    sh.bake(fr); area('key', (-.6, -5.6, 2.9), (hx, hy, 1.3), 1.5, 270, '#FFD2A0'); area('fill', (3.6, -6.6, 1.6), (hx, hy, 1.2), 2.4, 80, '#A9C8FF'); area('rim', (4.7, -.6, 3.3), (hx, hy, 1.4), .9, 230, '#7FB0FF'); flakes((2.2, -2.4, 2.4), (6, 4, 5), 1000, sh.sec, 4)

def beacon(t): return max(0, math.sin(t * 2 * PI * 1.9)) ** 2
def spray(sh, y, n, seed, v, t1, side=(-1, 1)):
    fl = lambda p: .5 if abs(p.x) > 1.4 else .02
    chunks(n, sh.sec, lambda r: (lambda t0, k: (t0, (k * r.uniform(.4, 1.45), y(t0) + r.uniform(-.05, .25), r.uniform(.25, .95)), (k * r.uniform(.4, 3.4), v(t0) * r.uniform(.5, 1.25), r.uniform(1.0, 4.4))))(r.uniform(0, t1), r.choice(side)), seed, (.02, .085), fl, 1.2)
    powder(n // 11, sh.sec, lambda r: (lambda t0, k: (t0, (k * r.uniform(.5, 1.5), y(t0) + .1, r.uniform(.4, .9)), (k * r.uniform(.4, 2.2), v(t0) * r.uniform(.4, .9), r.uniform(.8, 2.6))))(r.uniform(0, t1), r.choice(side)), seed + 9, 120)

def s3(sh):
    """Low on the driveway, looking down the barrel of the plow."""
    sn = street(); T = Truck(); vel = 3.6; y0 = -12.9; ty = lambda t: y0 + vel * t; by = lambda t: ty(t) + 3.10; sh.plow = (sn, by)
    def fr(t, f):
        T.pose(f, (0, ty(t), 0), pitch=.7 * math.sin(t * 13), roll=.8 * math.sin(t * 9.1), bob=.022 * math.sin(t * 21), beacon=beacon(t)); k = ease(t, .2, 2.25); s = .010 + .035 * k
        camera((.95 - .1 * k + s * math.sin(t * 57), -.15 + s * math.sin(t * 43), .80 + s * math.sin(t * 71)), (-.05, -7.4, 1.72 + .02 * math.sin(t * 50)), 37, roll=-3 + 1.2 * k, fstop=4, focus=(0, ty(t) + 3, 1)); key(bpy.context.scene.camera, f, 'location', 'rotation_euler'); bpy.context.scene.camera.data.dof.keyframe_insert('focus_distance', frame=f)
    sh.bake(fr); spray(sh, by, 420, 21, lambda t: vel, sh.sec - .15); area('fill', (-4.5, -1.5, 4), (0, -7, 1), 3, 260, '#7FB0FF'); area('kick', (4.5, -3, 3), (0, -7, 1), 2, 420, '#FFC080'); area('front', (-1.6, .4, 2.6), (0, -5.5, .7), 2, 330, '#FFE6C0'); flakes((0, -5, 2.6), (8, 12, 6), 2200, sh.sec, 8, vel=(.25, .5, -1.1))
    powder(8, sh.sec, lambda r: (1.66 + r.uniform(0, .16), (.6 + r.gauss(0, .3), -2.2, .6), (r.gauss(.1, .5), 5.5, r.uniform(.6, 1.6))), 77, 260, (.006, .02))

def s4(sh):
    """From above: the clean stripe."""
    sn = street(); T = Truck(); hx, hy = HOME; ty = lambda t: track(t, [(-.1, -12.4), (9, 99)]) if False else -12.2 + 7.6 * (1 - (1 - clamp(t / 1.9)) ** 1.9); by = lambda t: ty(t) + 3.10; sh.plow = (sn, by); sn.holes = [(hx, hy, .62, .36, .10)]; W = Walt(); S = Shovel(); gz = .16; org = V((hx, hy, gz)); clump(W.hat, bpy.data.materials['snow'])
    def fr(t, f):
        T.pose(f, (0, ty(t), 0), pitch=.6 * math.sin(t * 13) * (1 - ease(t, 1.2, 1.9)) - 1.6 * ease(t, 1.2, 1.7) * (1 - ease(t, 1.75, 2.0)), roll=.7 * math.sin(t * 9) * (1 - ease(t, 1.2, 1.9)), bob=.015 * math.sin(t * 21), beacon=beacon(t + .3))
        S.aim(org + V((.68, -.10, 1.75)), (-.02, -.04, -1), (-.8, -1, 0), f, look=(-20, 0), lid=0, tilt=10); W.pose(f, (hx, hy, gz), yaw=track(t, [(0, -48), (1.9, -88)]), head=(0, -14, 0), look=(-10, 0), lid=0, brow=1, hands=[tuple(org + V((-.10, -.42, .55))), tuple(S.at(1.04))])
        k = ease(t, -.4, 2.3); camera((-3.3 + .7 * k, -15.6 + 2.2 * k, 5.0 + .5 * k), (.45, -4.9 + .5 * k, .55), 33, fstop=8, focus=(0, -5, 1)); key(bpy.context.scene.camera, f, 'location', 'rotation_euler')
    sh.bake(fr); chunks(260, sh.sec, lambda r: (lambda t0, k: (t0, (k * r.uniform(.2, 1.4), by(t0) + r.uniform(0, .3), r.uniform(.4, 1.0)), (k * r.uniform(.6, 2.6), 5.0 * (1 - clamp(t0 / 1.9)) ** .9 + r.uniform(.3, 1.4), r.uniform(1.4, 3.6))))(r.uniform(0, 1.55), r.choice((-1, 1))), 90, (.05, .13), lambda p: .3, 1.1); area('walt', (4.6, -5.4, 3), (hx, hy, 1.2), 1.2, 110, '#FFC890')
    spray(sh, by, 300, 31, lambda t: 5.5 * (1 - clamp(t / 1.9)) ** .9, 1.6); area('fill', (-6, -9, 6), (0, -5, .5), 4, 420, '#8FB8FF'); flakes((0, -8, 3), (10, 14, 8), 2600, sh.sec, 12)

def s5(sh):
    """Coffee. The shovel can finally close its eyes."""
    sn = street(); T = Truck(); hx, hy = HOME; sn.holes = [(hx, hy, .62, .36, .10)]; sn.set(-1.5); W = Walt(); S = Shovel(); gz = .16; org = V((hx, hy, gz)); clump(W.hat, bpy.data.materials['snow']); mg = mug(); mg.rotation_mode = 'QUATERNION'; steam(mg, sh.sec, sh); honk = 1.15
    def fr(t, f):
        h = t - honk; b = .05 * math.exp(-h * 6) * math.sin(h * 26) if h > 0 else 0; T.pose(f, (-.12, -4.0, 0), bob=b + .004 * math.sin(t * 40), pitch=b * 30, beacon=beacon(t)); breathe = .006 * math.sin(t * 3)
        S.aim(org + V((.66, -.12, 1.74)), (-.05, -.06, -1), (-.18, -1, 0), f, look=track(t, [(0, (-30, -10)), (.8, (-30, -10)), (1.1, (0, 4))]), lid=track(t, [(0, .15), (.9, .15), (1.6, .55), (1.75, .5), (2.4, 1)]), tilt=track(t, [(0, 8), (2, 2)]), brow=track(t, [(0, .3), (2.2, 0)]))
        hm = org + V(track(t, [(0, (-.17, -.42, .72)), (1.25, (-.17, -.42, .72)), (1.62, (-.42, -.44, 1.18)), (2.05, (-.42, -.44, 1.18)), (2.55, (-.06, -.47, 1.00)), (9, (-.06, -.47, 1.00))])); 
        W.pose(f, (hx, hy, gz), yaw=track(t, [(0, -4), (1.2, -4), (1.6, -18), (2.1, -16), (2.6, 2)]), crouch=breathe, lean=track(t, [(0, 2), (1.6, -3), (2.6, -2)]), head=track(t, [(0, (3, 4, 0)), (1.18, (3, 4, 0)), (1.48, (-3, -26, 0)), (2.1, (-5, -26, 4)), (2.55, (-7, 0, 0))]), look=track(t, [(0, (0, 2)), (1.18, (0, 2)), (1.36, (-24, 0)), (2.1, (-18, 0)), (2.4, (0, 0))]), lid=max(track(t, [(0, .42), (1.2, .4), (1.4, .0), (2.1, .2), (2.5, 1)]), 1 - abs(t - .55) / .09), smile=track(t, [(0, .3), (1.5, 1), (9, 1)]), brow=track(t, [(0, 0), (1.5, .9), (2.5, .7)]), tilt=4, hands=[tuple(hm), tuple(org + V((.30, -.30, .60)))], hrot=((0, 0, 0), (0, 0, 0)), feet=((-.16, .02, 0), (.17, -.02, 0)), elbow=(1, .2, -.7))
        mg.location = hm + V((-.0, -.075, -.03)); mg.rotation_quaternion = Euler((rad(track(t, [(2.05, 0), (2.6, -16), (9, -16)])), 0, rad(200))).to_quaternion(); key(mg, f, 'location', 'rotation_quaternion')
        k = ease(t, -.5, 3.4); k = ease(t, .9, 2.9); camera((3.0 - .05 * k, -9.3 + 2.9 * k, 1.60 - .20 * k), (1.95 + .97 * k, -2.5, 1.40 - .10 * k), 44, fstop=2, focus=(hx, hy - .3, 1.4)); key(bpy.context.scene.camera, f, 'location', 'rotation_euler')
    sh.bake(fr); area('key', (.2, -7.4, 3.4), (hx, hy, 1.2), 1.6, 400, '#FFD2A0'); area('rim', (5.0, -.4, 3.4), (hx, hy, 1.4), .9, 260, '#7FB0FF'); area('tk', (2.0, -8, 2.6), (.9, -4.6, 1.1), 1.5, 90, '#CFE0FF'); flakes((1.7, -2.6, 2.4), (6, 5, 5), 800, sh.sec, 15, vel=(.1, -.05, -.75))

def s6(sh):
    """The name, in letters you could climb on."""
    sn = street(False); sn.set(-1.2); T = Truck(); T.pose(loc=(-.2, -8.6, 0)); bpy.context.scene.view_layers.update(); Y = -17.0
    gm = snow_top(mat('g716', '#35A832', .32, coat=.5), .14, 5); wm = mat('w716', '#FFFFFF', .35, coat=.4); ym = mat('y716', '#FFB400', .3, coat=.6, emit='#FF9A00', power=.25); L = []; W = 3.72; Hb = 1.52
    B = box('sign', (W, .46, Hb), mat('signG', '#0D3B16', .4, coat=.5), None, .12, 6, loc=(0, Y, .06 + Hb / 2)); slab('signsnow', (W + .02, .50, .16), m_snow(), B, .03, 2, loc=(0, 0, Hb / 2 + .03)); base = .06 + Hb + .02; L.append((B, .06 + Hb / 2, .02, 1))
    def row(s, w, z, m):
        ref = text('ref', s, 1, m, None, 0, 0); bpy.context.view_layer.update(); q = w / ref.dimensions.x; bpy.data.objects.remove(ref); text('row', s, q, m, B, .04, .003, loc=(0, -.25, z), rot=(PI / 2, 0, 0))
    row('LAWN CARE', 3.2, .12, wm); row('(716) 466-9969', 3.2, -.52, ym); xs = {'7': -1.17, '1': -.06, '6': 1.10}
    for i, c in enumerate('716'): zb = base + (.035 if c == '6' else 0); o = text(c, c, 2.45, gm, None, .20, .05, loc=(xs[c], Y, zb), rot=(PI / 2, 0, 0)); L.append((o, zb, .46 + i * .238, 2.45))
    lands = [t0 + .26 for _, _, t0, _ in L]
    def fr(t, f):
        q = sum(.045 * math.exp(-(t - a) * 11) * math.sin((t - a) * 60) for a in lands if t > a)
        for i, (o, z, t0, k) in enumerate(L):
            u = clamp((t - t0) / .26); s = 0 if t < t0 + .26 else .16 * math.exp(-(t - t0 - .26) * 9) * math.cos((t - t0 - .26) * 24); o.location = (o.location.x, Y, z + (1 - u * u) * 5.2 if t >= t0 else 40); o.scale = (1 + s * .5, 1 - s, 1); o.rotation_euler = (PI / 2 if i else 0, 0, rad((1 - u) * (9 if i % 2 else -9))); key(o, f)
        k = ease(t, -1, 3.9); camera((.55 - .5 * k, -25.3 + .5 * k, 1.75 + q), (0, Y, 2.22 + q), 38, fstop=2.2, focus=(0, Y - .2, 1.8)); key(bpy.context.scene.camera, f, 'location', 'rotation_euler'); T.pose(f, (-.2, -8.6, 0), beacon=beacon(t))
    sh.bake(fr)
    for (o, z, t0, k), a in zip(L, lands): x = o.location.x; w = 1.7 if k < 2 else .5; z = .1 if k < 2 else z; chunks(38, sh.sec, lambda r, x=x, w=w, z=z, a=a: (a + r.uniform(0, .03), (x + r.uniform(-w, w), Y + r.uniform(-.2, .1), z + .05), (r.gauss(0, 1.2), r.uniform(-2.2, .4), r.uniform(.4, 2.8))), int(a * 100), (.015, .05), lambda p: .03, .9); powder(3, sh.sec, lambda r, x=x, w=w, z=z, a=a: (a, (x + r.uniform(-w, w) * .7, Y - .2, z + .1), (r.gauss(0, .9), r.uniform(-1.2, 0), r.uniform(.3, 1.4))), int(a * 77), 110)
    area('key', (-3.6, -23.5, 5.2), (0, Y, 1.8), 2.2, 620, '#FFE2BC'); area('rim', (4.2, -13.6, 4.6), (0, Y, 2), 1.6, 620, '#7FB0FF'); area('front', (2.5, -25, 1.5), (0, Y, 1.2), 2.5, 150, '#BFD6FF'); flakes((0, -20, 3), (7, 9, 7), 1700, sh.sec, 20, vel=(.15, -.1, -.8))

def build(name, a):
    reset(); sc = setup(spp=a.spp, pct=a.pct, fps=FPS); sc.render.use_motion_blur = not a.noblur; sc.render.motion_blur_shutter = .5; mat('flake', '#FFFFFF', .7, emit='#C9DBFF', power=.35); m_snow(); camera((0, -10, 2), (0, 0, 1)); sh = Shot(name); globals()[name](sh); sc.frame_start = 0; sc.frame_end = sh.n - 1
    for m in bpy.data.materials:      # small glowing things light nothing, so they cost nothing
        if m.name.split('.')[0] not in ('warm', 'head', 'globe'): m.cycles.emission_sampling = 'NONE'
        for n in (m.node_tree.nodes if m.node_tree else ()):
            if n.type == 'TEX_NOISE': n.inputs['Detail'].default_value = min(n.inputs['Detail'].default_value, 3)
    last = [None]
    def upd(scene, dg=None):
        f = scene.frame_current
        if sh.plow and f != last[0]: last[0] = f; sh.plow[0].set(sh.plow[1](f / FPS))
    bpy.app.handlers.frame_change_pre.clear(); bpy.app.handlers.frame_change_pre.append(upd); return sh, sc

if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('shot'); p.add_argument('--pct', type=int, default=100); p.add_argument('--spp', type=int, default=32); p.add_argument('--frames'); p.add_argument('--step', type=int); p.add_argument('--out', default=HERE + '/renders/frames'); p.add_argument('--blend', action='store_true'); p.add_argument('--noblur', action='store_true'); p.add_argument('--text', action='store_true'); p.add_argument('--part', default='0/1'); p.add_argument('--threads', type=int, default=4); a = p.parse_args(); os.makedirs(a.out, exist_ok=True)
    for name in SHOTS if a.shot == 'all' else a.shot.split(','):
        t = time.time()
        if a.text and name not in CAPS: continue
        sh, sc = text_layer(name, a) if a.text else build(name, a); sc.render.threads = a.threads; print('BUILT', name, round(time.time() - t, 1), 's', len(bpy.data.objects), 'objects', flush=True)
        if a.blend: sc.frame_set(0); bpy.ops.wm.save_as_mainfile(filepath=f'{HERE}/renders/{name}.blend', compress=True)
        fr = [int(x) for x in a.frames.split(',')] if a.frames else range(0, sh.n, a.step or 1)
        i, n = map(int, a.part.split('/')); fr = list(fr)[len(fr) * i // n:len(fr) * (i + 1) // n]
        for f in fr:
            q = f"{a.out}/{'t_' if a.text else ''}{name}_{f:04d}.png"
            if os.path.exists(q) and not (a.frames or a.step): continue
            sc.frame_set(f); shoot(q)
