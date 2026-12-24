"""shared light, camera and render settings"""
from kit3d import *
def setup(w=1080, h=1920, spp=64, pct=100, fps=24):
    sc = bpy.context.scene; r = sc.render; r.engine = 'CYCLES'; c = sc.cycles; c.device = 'CPU'; c.samples = spp; c.use_adaptive_sampling = True; c.adaptive_threshold = .03; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
    c.max_bounces = 5; c.diffuse_bounces = 2; c.glossy_bounces = 3; c.transmission_bounces = 4; c.transparent_max_bounces = 20; c.sample_clamp_indirect = 4; c.sample_clamp_direct = 30; c.caustics_reflective = c.caustics_refractive = False; c.use_light_tree = True; c.denoising_prefilter = 'FAST'; sc.cycles_curves.shape = 'RIBBONS'; sc.cycles_curves.subdivisions = 2; c.use_fast_gi = True; c.ao_bounces_render = 1
    r.resolution_x = w; r.resolution_y = h; r.resolution_percentage = pct; r.fps = fps; r.use_persistent_data = True; r.threads_mode = 'FIXED'; r.threads = 4; r.image_settings.file_format = 'PNG'; r.film_transparent = False
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; return sc
def area(name, loc, target, size, power, col, parent=None, spread=180):
    l = bpy.data.lights.new(name, 'AREA'); l.energy = power; l.size = size; l.color = srgb(col)[:3]; l.spread = rad(spread); o = ob(name, l, None, parent, loc=loc); o.rotation_euler = (V(target) - V(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
def camera(loc, target, lens=50, roll=0, fstop=0, focus=None):
    sc = bpy.context.scene; o = sc.camera
    if not o: c = bpy.data.cameras.new('cam'); o = ob('cam', c); sc.camera = o
    c = o.data; c.sensor_fit = 'VERTICAL'; c.sensor_height = 36; c.lens = lens; o.location = loc; o.rotation_euler = ((V(target) - V(loc)).to_track_quat('-Z', 'Y') @ Euler((0, 0, rad(roll))).to_quaternion()).to_euler('XYZ', o.rotation_euler); c.dof.use_dof = bool(fstop)
    if fstop: c.dof.aperture_fstop = fstop; c.dof.focus_distance = (V(focus or target) - V(loc)).length
    return o
def shoot(path):
    import time; t = time.time(); bpy.context.scene.render.filepath = path; bpy.ops.render.render(write_still=True); print('RENDER', os.path.basename(path), round(time.time() - t, 1), 's', flush=True)
