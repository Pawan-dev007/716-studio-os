"""The 716 crew in winter clothes and the homeowner. python winterfolk.py a|b|c|h out.blend | KEY test out
Bodies and faces come from crew716.py, coats and knit hats from people3.py."""
import sys, os, bpy, math, time, numpy as np
ARG = sys.argv[1:]; R_ = '/home/user/716-studio-os/reels/'; sys.path[:0] = [R_ + 'fall-cleanup', R_ + 'walts-stop/build3d']; sys.argv = ['x', 'p1', 'none']
import crew716 as C, people3 as P3
from crew716 import *
KEY, TEST = ARG[0], ARG[1] == 'test'; S = 1. if TEST else 10.; C.SCALE = S; P3.C.SCALE = S
def shell(name, col, logo=None, reflect=None, rough=.55, zip_=False):
    """Nylon work jacket: small creases, fine weave, a printed logo and a reflective band."""
    g = G(name); n = g.noise(26, 5, .65); c = g.mix(g.rng(n, .3, .7, 0., .5), (*col, 1), (*[x * .6 for x in col], 1)); kw = {}
    if logo:
        for l in logo: c, _ = print_(g, c, *l, .95)
    if zip_:
        q = g.n('ShaderNodeSeparateXYZ', {0: g.at('rest').outputs['Vector']}).outputs; k = g.m_('MULTIPLY', g.m_('LESS_THAN', g.m_('ABSOLUTE', q[0]), .006), g.m_('LESS_THAN', q[1], 0.)); c = g.mix(k, c, (.012, .012, .012, 1))
    if reflect:
        z = g.n('ShaderNodeSeparateXYZ', {0: g.at('rest').outputs['Vector']}).outputs[2]; k = g.m_('LESS_THAN', g.m_('ABSOLUTE', g.m_('SUBTRACT', z, reflect)), .020); c = g.mix(k, c, (.72, .74, .72, 1)); y = g.m_('LESS_THAN', g.m_('ABSOLUTE', g.m_('SUBTRACT', z, reflect)), .034); c = g.mix(g.m_('SUBTRACT', y, k), c, (.55, .62, .02, 1))
    f = g.noise(420, 3, .7); return g.out(Base_Color=c, Roughness=rough, Specular_IOR_Level=.4, Normal=g.bump(g.noise(48, 5, .65), .6, .006 * S, g.bump(f, .3, .0006 * S)))
def dress(key):
    if key == 'h':
        P3.NP['h'] = dict(P3.base, g=1., age=.56, w=.58, h=.56, race=(0, .1, .9), skin='middleage_caucasian_male', hair=dict(n=42000, l=.032, col=(.045, .028, .016), grey=.12), suit='male_casualsuit04', coat=(.10, .025, .022), hat=(.10, .09, .075), q=.35, ruddy=.9)
        P, rig, O, eye, top = P3.finish('h'); top = float(np.max(top)); pj = shell('pj', (.05, .09, .20), None, None, .9); O['trs'].data.materials.clear(); O['trs'].data.materials.append(pj); return rig, O, eye, top
    rig, O, eye = C.build(key); b = O['body']; R0 = dict(body=O['body_v'], suit=O['suit_v']); V = R0['body']; hb = rig.data.bones; hz = float(hb['head'].head_local.z)
    ct, zt = P3.coat_on(key, b, rig, R0, (.014, .085, .028), .046, .30, .075, soft=30); chest = float(hb['spine_03'].tail_local.z) - .03; belly = float(hb['spine_01'].head_local.z) - .01
    ct.data.materials.clear(); ct.data.materials.append(shell('jacket', (.012, .080, .026), [(.095, chest + .01, .105, -1), (0., chest - .04, .30, 1)], belly, .55, True)); O['coat'] = ct
    # high collar
    body = group(b, 'body') > 0; x, y, z = V.T; nk = V[body & (np.abs(z - zt - .01) < .012) & (np.abs(x) < .12) & (group(b, 'upperarm_l') + group(b, 'upperarm_r') < .05)]; cx = np.array([0, nk[:, 1].mean(), zt + {'a': -.030, 'b': -.052, 'c': -.004}[key]]); rx, ry = min(np.abs(nk[:, 0]).max(), .085), np.ptp(nk[:, 1]) / 2
    bpy.ops.mesh.primitive_torus_add(major_segments=64, minor_segments=20, major_radius=1, minor_radius=.3); o = bpy.context.object; o.name = key + '_collar'; a = np.array([v.co for v in o.data.vertices]); r = np.hypot(a[:, 0], a[:, 1]); th = np.arctan2(a[:, 1], a[:, 0]); a = np.c_[(rx + .016 + (r - 1) * .05) * np.cos(th), (ry + .012 + (r - 1) * .05) * np.sin(th), a[:, 2] * (.13 if key == 'c' else .12)]; o.data.vertices.foreach_set('co', a.astype('f').ravel()); o.data.shade_smooth(); attr(o, 'rest', a, 'FLOAT_VECTOR'); o.data.materials.append(shell('collar', (.012, .080, .026), None, None, .55, True)); o.matrix_basis = Matrix.Translation(cx); P3.on_bone(rig, o, 'neck_01'); O['collar'] = o
    # the shirt goes, the trousers stay and turn into dark work trousers
    su = O['suit']; sv = R0['suit']; vg = su.vertex_groups.new(name='low'); vg.add(np.nonzero(sv[:, 2] < hb['pelvis'].head_local.z + .10)[0].tolist(), 1., 'REPLACE'); q = su.modifiers.new('low', 'MASK'); q.vertex_group = 'low'; su.modifiers.move(len(su.modifiers) - 1, [i for i, m in enumerate(su.modifiers) if m.name == 'noshoe'][0] + 1); su.data.materials.clear(); su.data.materials.append(shell('trs', {'a': (.030, .027, .024), 'b': (.022, .024, .030), 'c': (.040, .034, .026)}[key], None, None, .85))
    O['gloves'].data.materials.clear(); O['gloves'].data.materials.append(shell('glv', (.020, .020, .022), None, None, .8)); O['boots'].data.materials.clear(); O['boots'].data.materials.append(shell('wboot', (.060, .034, .016), None, None, .6))
    # knit hat in place of the cap
    O['cap'].hide_render = True; mouth = eye[2] - .062; hd = body & (z > mouth - .05 * hz) & (np.abs(x) < .13); up = hd & (z > eye[2] + .02); hw = np.abs(V[up][:, 0]).max(); ym, yM = V[up][:, 1].min(), V[up][:, 1].max(); col = {'a': (.020, .110, .034), 'b': (.030, .030, .034), 'c': (.020, .110, .034)}[key]
    H_ = P3.knit_hat(key, np.array([0, (ym + yM) / 2 + .004, eye[2] + .030]), hw + .006, (yM - ym) / 2 + .007, .135, tuple(v * .55 for v in col), col, False, 260, 90, -.14); [P3.on_head(rig, o) for o in H_]; vgp = b.vertex_groups['show']; idx = np.nonzero(body & (z < zt - .015))[0].tolist(); vgp.remove(idx); return rig, O, eye, float(V[hd][:, 2].max())
if __name__ == '__main__':
    t0 = time.time(); rig, O, eye, top = dress(KEY); rig['captop'] = rig.get('captop', top); print('built', KEY, round(time.time() - t0, 1), 'top', round(top, 3))
    if TEST: sc = world((300, 460), 12); shot(sc, (0, 0, top * .52), top * 2.6, .55, .05, 50, ARG[2] + '_f.png'); shot(sc, (0, 0, top * .52), top * 2.6, 2.75, .12, 50, ARG[2] + '_b.png'); shot(sc, (0, 0, top * .9), top * .85, .4, .03, 50, ARG[2] + '_h.png'); print('done')
    else: bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(ARG[1]))
