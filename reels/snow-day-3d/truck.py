"""The green 716 plow truck. Front faces +Y, wheels on z = 0, origin at the middle."""
from cast import *
def arc_plate(name, W, R, a0, a1, th, m, parent, nx=2, na=18, uv=True):
    """curved blade: an arc in YZ swept along X, hollow side toward +Y"""
    bm = bmesh.new(); L = bm.loops.layers.uv.new(); g = [[bm.verts.new(((i / nx - .5) * W, -R * math.cos(a), R * math.sin(a))) for i in range(nx + 1)] for a in [rad(lerp(a0, a1, j / na)) for j in range(na + 1)]]
    for j in range(na):
        for i in range(nx):
            f = bm.faces.new((g[j][i], g[j][i + 1], g[j + 1][i + 1], g[j + 1][i]))
            for l, (p, q) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))): l[L].uv = (1 - p / nx, q / na)
    o = ob(name, from_bm(bm, name), m, parent); s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = th; s.offset = 0; return o
class Truck:
    def __init__(s, logo=HERE + '/assets/logo.png', beams=True):
        grn = mat('paint', '#1E7A2B', .28, coat=1); N_ = N(grn); snow_top(grn, .28, 3); blk = mat('blk', '#101214', .55, coat=.1); rub = mat('rubber', '#0b0b0c', .85, bump=(60, .3)); chrome = mat('chrome', '#C4CACD', .22, .9); glass = mat('glass', '#0c1a24', .06, coat=1, spec=.8); steel = mat('hub', '#D8DCDD', .35, .7)
        s.root = empty('Truck'); s.body = empty('body', s.root); B = s.body
        box('sill', (1.72, 4.1, .34), blk, B, .08, loc=(0, 0, .62)); box('low', (1.9, 4.3, .56), grn, B, .17, 6, loc=(0, 0, .98)); box('hood', (1.7, 1.45, .34), grn, B, .14, 6, (.94, .92, -.03), loc=(0, 1.38, 1.33)); box('scoop', (.9, 1.0, .08), grn, B, .035, 4, (.86, .9), loc=(0, 1.36, 1.51))
        box('cab', (1.74, 1.62, .92), grn, B, .17, 6, (.84, .74, -.06), loc=(0, .06, 1.66)); box('capsnow', (1.34, 1.1, .16), mat('snow') if 'snow' in __import__('kit3d')._m else m_snow(), B, .075, 5, loc=(0, -.02, 2.15))
        box('ws', (1.36, .03, .60), glass, B, .014, 3, (.88, 1), loc=(0, .735, 1.70), rot=(rad(23), 0, 0)); box('rw', (1.2, .03, .42), glass, B, .014, loc=(0, -.70, 1.75), rot=(rad(-11), 0, 0))
        for k in (-1, 1):
            box('win', (.03, .98, .50), glass, B, .014, 3, (1, .76, -.06), loc=(k * .822, .10, 1.72), rot=(0, rad(-k * 8.5), 0)); box('handle', (.03, .17, .035), chrome, B, .012, loc=(k * .965, -.42, 1.13)); box('mirror', (.2, .09, .24), blk, B, .035, loc=(k * 1.03, .70, 1.60)); tube('marm', [(k * .8, .66, 1.45), (k * .9, .68, 1.47), (k * 1.0, .70, 1.52)], .018, blk, B)
            box('plate', (.012, .80, .60), mat('white', '#F7F5EF', .4, coat=.4), B, .005, loc=(k * .955, .06, 1.02)); picture('logo', logo, .68, .541, B, .4, loc=(k * .9635, .06, 1.02), rot=(PI / 2, 0, k * PI / 2))
            box('bed', (.12, 1.62, .34), grn, B, .05, 4, loc=(k * .86, -1.32, 1.36))
            for y in (1.32, -1.38):
                tube('arch', [(k * .90, y + math.cos(a) * .56, .52 + math.sin(a) * .56) for a in [i * PI / 10 for i in range(-0, 11)]], .06, blk, B)
            r = .115; e = mat('head', '#ffffff', .2, emit='#FFE3AE', power=26); lathe('ring', [(r, -.03), (r + .035, -.02), (r + .035, .02), (r, .03)], chrome, B, 40, 1, loc=(k * .66, 2.145, 1.10), rot=(rad(-90), 0, 0)); ball('lamp', r, e, B, loc=(k * .66, 2.13, 1.10), scale=(1, .35, 1)); box('tail', (.12, .04, .22), mat('tail', '#5a0504', .3, emit='#FF0A04', power=1.4), B, .015, loc=(k * .78, -2.15, 1.08)); box('ind', (.13, .03, .07), mat('ind', '#c04a00', .3, emit='#FF5A00', power=1.6), B, .012, loc=(k * .66, 2.155, .90))
            if beams:
                l = bpy.data.lights.new('beam', 'SPOT'); l.energy = 900; l.spot_size = rad(62); l.spot_blend = .7; l.shadow_soft_size = .1; l.color = srgb('#FFE1AD')[:3]; ob('beam', l, None, B, loc=(k * .66, 2.32, 1.12), rot=(rad(84), 0, 0))
        box('bedfloor', (1.64, 1.7, .06), blk, B, .02, loc=(0, -1.3, 1.22)); box('tailgate', (1.8, .1, .38), grn, B, .045, 4, loc=(0, -2.10, 1.36)); blob('bedsnow', [(x, y, 1.34 + .1 * math.sin(x * 5 + y * 3), .24) for x in (-.55, -.2, .2, .55) for y in (-1.9, -1.55, -1.2, -.9)], m_snow(), B, .05, 6)
        box('grille', (1.02, .05, .3), blk, B, .02, loc=(0, 2.145, 1.08))
        for i in range(4): box('bar', (.96, .03, .022), chrome, B, .009, loc=(0, 2.175, .98 + i * .067))
        box('bumper', (1.86, .16, .2), chrome, B, .06, 4, loc=(0, 2.19, .70)); box('rbump', (1.8, .12, .16), chrome, B, .05, loc=(0, -2.2, .72))
        s.beacon = []; box('lbase', (.82, .2, .05), blk, B, .02, loc=(0, .1, 2.245))
        for k in (-1, 1): am = mat('amber', '#D94A00', .15, coat=1, emit='#FF4A00', power=2); box('amb', (.32, .17, .13), am, B, .05, 4, loc=(k * .22, .1, 2.33))
        l = bpy.data.lights.new('beaconL', 'POINT'); l.energy = 160; l.color = srgb('#FF8A1A')[:3]; l.shadow_soft_size = .12; s.bl = ob('beaconL', l, None, B, loc=(0, .1, 2.55))
        s.wheels = []
        for y in (1.32, -1.38):
            for k in (-1, 1):
                w = empty('wheel', s.root, loc=(k * .84, y, .45)); s.wheels.append(w); q = dict(rot=(0, PI / 2, 0)); lathe('tyre', [(.24, -.14), (.36, -.155), (.43, -.13), (.45, -.08), (.45, .08), (.43, .13), (.36, .155), (.24, .14)], rub, w, 56, 1, **q)
                for i in range(22): a = i * 2 * PI / 22; box('tr', (.24, .055, .035), rub, w, .01, 2, loc=(0, math.cos(a) * .452, math.sin(a) * .452), rot=(a - PI / 2, 0, 0))
                cyl('rim', .245, .24, steel, w, .02, **q); cyl('dish', .17, .262, blk, w, .02, **q); cyl('cap', .075, .30, steel, w, .02, **q)
                for i in range(5): a = i * 2 * PI / 5; box('spoke', (.27, .07, .2), steel, w, .015, 2, loc=(0, math.cos(a) * .13, math.sin(a) * .13), rot=(a - PI / 2, 0, 0))
        # plow
        s.plow = empty('plow', s.root, loc=(0, 2.95, .02)); P = s.plow; yel = mat('blade', '#F2B705', .38, coat=.5); n = N(yel); im = s.art(); t = n('ShaderNodeTexImage', image=im); n.link(t, 'Base Color')
        a = arc_plate('bladeP', 2.62, .70, -46, 58, .035, yel, P); a.location = (0, .70, .53); box('cut', (2.62, .05, .1), mat('steelc', '#6d7478', .4, .8), P, .012, loc=(0, .19, .04), rot=(rad(-20), 0, 0))
        for k in (-1, 1):
            box('cap2', (.05, .36, 1.06), mat('yelp', '#F2B705', .38, coat=.5), P, .02, loc=(k * 1.32, .10, .56)); tube('flag', [(k * 1.32, .1, 1.0), (k * 1.33, .1, 1.3), (k * 1.34, .08, 1.62)], .014, blk, P); ball('fl', .035, mat('orangeP', '#E8590C', .32), P, loc=(k * 1.34, .08, 1.64)); tube('arm', [(k * .3, -.75, .6), (k * .36, -.4, .5), (k * .5, 0, .35)], .05, blk, P)
        for x in (-.8, -.27, .27, .8): box('rib', (.05, .12, .9), mat('yelp'), P, .02, loc=(x, -.05, .53))
        tube('ram', [(0, -.75, .8), (0, -.4, .72), (0, -.02, .62)], .04, chrome, P)
    def art(s):
        from PIL import Image, ImageDraw, ImageFont
        p = HERE + '/assets/blade.png'; im = Image.new('RGB', (2048, 860), '#F2B705'); d = ImageDraw.Draw(im); f = lambda z: ImageFont.truetype(HERE + '/assets/Geist-800.ttf', z)
        d.text((1024, 262), '716', font=f(480), fill='#0D3B14', anchor='mm'); d.text((1024, 545), 'LAWN CARE', font=f(140), fill='#0D3B14', anchor='mm')
        for x in (0, 1): 
            for i in range(9): y = i * 120 - 120; q = [(0, y), (190, y + 110), (190, y + 170), (0, y + 60)]; d.polygon([(2048 - a if x else a, b) for a, b in q], fill='#16181a')
        im.save(p); return bpy.data.images.load(p, check_existing=True)
    def pose(s, f=None, loc=(0, 0, 0), yaw=0, pitch=0, roll=0, bob=0, lift=0, beacon=1):
        s.root.location = loc; s.root.rotation_euler = (0, 0, rad(yaw)); s.body.location = (0, 0, bob); s.body.rotation_euler = (rad(pitch), rad(roll), 0); s.plow.location = (0, 2.95, .02 + lift)
        for w in s.wheels: w.rotation_euler = (-loc[1] / .45, 0, 0)
        s.bl.data.energy = 160 * beacon; m = __import__('kit3d')._m['amber'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength']; m.default_value = 0.5 + 2.6 * beacon
        if f is not None: key(s.root, f); key(s.body, f); key(s.plow, f, 'location'); [key(w, f, 'rotation_euler') for w in s.wheels]; s.bl.data.keyframe_insert('energy', frame=f); m.keyframe_insert('default_value', frame=f)
