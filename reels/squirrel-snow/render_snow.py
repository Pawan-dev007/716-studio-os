"""python render_ad.py OUT shot first last [step] [scale] [samples] : draws frames of one shot, 1080x1920 at scale 1"""
import sys, os, time, bpy
W, H, FPS = 1080, 1920, 24
def setup(sc, shot, scale=1., samples=10):
    import snowfilm as film
    r, c = sc.render, sc.cycles; r.engine = 'CYCLES'; c.device = 'CPU'; r.resolution_x, r.resolution_y = int(W * scale), int(H * scale); r.fps = FPS; c.samples = samples; c.use_adaptive_sampling = True; c.adaptive_threshold = .03; c.adaptive_min_samples = 6
    c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; c.seed = 7; c.use_animated_seed = True; c.max_bounces = 3; c.diffuse_bounces = 2; c.glossy_bounces = 2; c.use_light_tree = False; sc.world.cycles.sampling_method = 'NONE'; c.transmission_bounces = 3; c.transparent_max_bounces = 16
    c.sample_clamp_indirect = 3.; c.caustics_reflective = c.caustics_refractive = False; r.use_motion_blur = True; r.motion_blur_shutter = .5; r.use_persistent_data = True
    v = sc.view_settings; v.view_transform = 'AgX'; v.look = 'AgX - Medium High Contrast'; v.exposure = film.EXPO[shot]; r.image_settings.file_format = 'PNG'; r.image_settings.compression = 40
if __name__ == '__main__':
    out, shot, a, b = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]); q = sys.argv[5:]; step = int(q[0]) if q else 1; scale = float(q[1]) if len(q) > 1 else 1.; smp = int(q[2]) if len(q) > 2 else 10
    import snowfilm as film; os.makedirs(out, exist_ok=True); t = time.time(); sc = film.build(shot); setup(sc, shot, scale, smp); print('BUILD %.0fs objects %d' % (time.time() - t, len(bpy.data.objects)), flush=True)
    for f in range(a, b, step):
        p = f'{out}/s{shot}_{f:04d}.png'
        if os.path.exists(p): continue
        t = time.time(); sc.frame_set(f); sc.render.filepath = p; bpy.ops.render.render(write_still=True); print('FRAME', shot, f, '%.1fs' % (time.time() - t), flush=True)
