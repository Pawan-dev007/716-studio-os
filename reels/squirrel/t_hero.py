import sys, math, numpy as np, bpy, time; sys.path.insert(0, '.')
import world, hero, geo, mats
from mathutils import Matrix
sc = world.reset(2); t = time.time(); 
def M(o, loc, R): m = np.eye(4); m[:3, :3] = R; m[:3, 3] = loc; o.matrix_world = Matrix(m.tolist())
a = hero.group(hero.acorn(), 'ac'); M(a, (0, 0, .35), geo.rot((1, .3, 0), .5))
a = hero.group(hero.acorn(), 'ac'); M(a, (.45, 0, .35), geo.rot((1, .3, 0), 2.2))
for i, (s, g) in enumerate([(-1, 0), (1, 1)]):
    h = hero.group(hero.paw(s, g), 'h'); x = -.75 if i == 0 else 1.15; M(h, (x, -.1, .25), np.eye(3)); f = hero.group(hero.forearm(s), 'f'); M(f, (x, -.1, .25), geo.basis(geo.norm(np.array([0, 1, -.15]))))
for i in range(5): world.put(world.LIB['leaf'][i], (-1.6 + i * .9, .9, .5), geo.rot((1, 0, 0), 1.0 + .1 * i))
for i in range(4): world.put(world.LIB['moss'][i], (-1 + .5 * i, .5, 0.05))
world.put(world.LIB['clover'][0], (1.7, .4, 0)); world.put(world.LIB['shroom'][0], (-1.9, .3, 0))
V = np.array([[-9, -9, 0], [9, -9, 0], [9, 9, 0], [-9, 9, 0.]]); world.put(world.mesh('g', V, np.array([[0, 1, 2, 3]]), 'soil'))
c = bpy.data.cameras.new('c'); c.lens = 35; o = bpy.data.objects.new('c', c); sc.collection.objects.link(o); M(o, (.2, -3.2, 1.7), geo.basis(geo.norm(np.array([0, 3.2, -1.4]))) @ geo.rot((1, 0, 0), math.pi / 2)); sc.camera = o
sc.render.engine = 'CYCLES'; sc.cycles.samples = 16; sc.cycles.use_denoising = True; sc.render.resolution_x, sc.render.resolution_y = 960, 540; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
sc.render.filepath = sys.argv[1]; bpy.ops.render.render(write_still=True); print('T', time.time() - t)
