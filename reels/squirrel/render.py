"""python render.py OUT shot first last [step] [scale] [samples]
Draws frames of one shot. render_frame(shot, t) returns one picture."""
import sys, os, time, numpy as np, bpy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import *
import shots
def setup(sc, scale=1., samples=SAMPLES):
    r, c = sc.render, sc.cycles; r.engine = 'CYCLES'; c.device = 'CPU'; r.resolution_x, r.resolution_y = int(W * scale), int(H * scale); r.fps = FPS; c.samples = samples; c.use_adaptive_sampling = True; c.adaptive_threshold = .03; c.adaptive_min_samples = 8
    c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; c.seed = SEED; c.use_animated_seed = True; c.max_bounces = 3; c.diffuse_bounces = 2; c.glossy_bounces = 1; c.use_light_tree = False; sc.world.cycles.sampling_method = 'NONE'; c.transmission_bounces = 2; c.transparent_max_bounces = 24
    c.sample_clamp_indirect = 3.; c.caustics_reflective = c.caustics_refractive = False; r.use_motion_blur = True; r.motion_blur_shutter = SHUTTER; r.use_persistent_data = True; None
    v = sc.view_settings; v.view_transform = 'AgX'; v.look = 'AgX - Medium High Contrast'; v.exposure = .30; r.image_settings.file_format = 'PNG'; r.image_settings.color_depth = '8'; r.image_settings.compression = 40
_sc = {}
def render_frame(shot, f, path):
    sc = _sc[shot]; sc.frame_set(f); sc.view_settings.exposure = EXPOSURE[shot] + (.45 * min(1, max(0, (f / FPS - 6.6) / .8)) if shot == 1 else 0); sc.render.filepath = path; bpy.ops.render.render(write_still=True)
if __name__ == '__main__':
    out, shot, a, b = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]); step = int(sys.argv[5]) if len(sys.argv) > 5 else 1; scale = float(sys.argv[6]) if len(sys.argv) > 6 else 1.; smp = int(sys.argv[7]) if len(sys.argv) > 7 else SAMPLES
    os.makedirs(out, exist_ok=True); t = time.time(); _sc[shot] = shots.build(shot); setup(_sc[shot], scale, smp); print('BUILD %.0fs objects %d' % (time.time() - t, len(bpy.data.objects)), flush=True)
    for f in range(a, b, step):
        p = f'{out}/s{shot}_{f:04d}.png'
        if os.path.exists(p): continue
        t = time.time(); render_frame(shot, f, p); print('FRAME', shot, f, '%.1fs' % (time.time() - t), flush=True)
