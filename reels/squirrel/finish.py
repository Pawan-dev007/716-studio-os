"""python finish.py FRAMES OUT.mp4 SOUND.wav : film grain, dark corners, fades, then joins picture and sound.
Plan B with no ffmpeg on the machine: python finish.py FRAMES OUTDIR : writes finished PNG files that any
editor, or Blender's own video editor, can turn into a film with the WAV."""
import sys, os, subprocess, shutil, numpy as np
from PIL import Image
from config import *
src, out = sys.argv[1], sys.argv[2]; wav = sys.argv[3] if len(sys.argv) > 3 else None
frames = [f'{src}/s{s}_{f:04d}.png' for s, (a, l) in SHOTS.items() for f in range(int(l * FPS))]; miss = [f for f in frames if not os.path.exists(f)]
print(len(frames), 'frames,', len(miss), 'missing'); n = len(frames); r = np.random.default_rng(SEED)
y, x = np.mgrid[0:H, 0:W]; d = np.hypot((x - W / 2) / (W / 2), (y - H / 2) / (H / 2)); vig = (1 - VIGNETTE * np.clip(d / 1.414, 0, 1) ** 2.4)[..., None]
pipe = None
if out.endswith('.mp4'):
    pipe = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-'] + (['-i', wav] if wav else []) + ['-c:v', 'libx264', '-crf', '15', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', '-shortest', out], stdin=subprocess.PIPE)
else: os.makedirs(out, exist_ok=True)
last = None
yy = (y - H / 2) / (H / 2); lid = lambda t: max([0.] + [max(0., 1 - abs(t - b) / .15) for b in BLINKS])
def eyelids(a, t):
    """Dark red lids close from above and below, a little curved."""
    k = lid(t)
    if k <= 0: return a
    k = k * k * (3 - 2 * k); o = 1.35 * (1 - k) ; e = o * (1 - .35 * ((x - W / 2) / (W / 2)) ** 2); m = np.clip((np.abs(yy - .12 * k) - e) / .16 + .5, 0, 1)[..., None]; return a * (1 - m) * (1 - .5 * k * m) + m * np.array([.115, .012, .010])
for i, f in enumerate(frames):
    if os.path.exists(f):
        im = Image.open(f).convert('RGB'); small = im.size != (W, H); im = im.resize((W, H), Image.LANCZOS) if small else im; last = np.asarray(im, np.float32) / 255
    if last is None: continue
    t = i / FPS; k = min(1, (t + .04) / FADE_IN) * min(1, max(0, (n / FPS - t - .04) / FADE_OUT)); g = r.normal(size=(H // 2 + 1, W // 2 + 1)); g = np.kron(g, np.ones((2, 2)))[:H, :W] * .55 + r.normal(size=(H, W)) * .6
    a = eyelids(last, t) * vig; lum = a.mean(-1, keepdims=True); a = (a + g[..., None] * GRAIN * (1 - .5 * lum)) * k ** 1.5; b = (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)
    if pipe: pipe.stdin.write(b.tobytes())
    else: Image.fromarray(b).save(f'{out}/{i:04d}.png')
if pipe: pipe.stdin.close(); pipe.wait(); print(out)
