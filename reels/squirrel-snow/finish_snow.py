"""python finish_snow.py FRAMES OUT.mp4 SOUND.wav [nocap] : grain, dark corners, blinks, captions, end card over the last picture, then joins picture and sound."""
import sys, os, subprocess, numpy as np
from PIL import Image, ImageFilter
from lines import LINES
W, H, FPS, END = 1080, 1920, 24, 3.8; LEN = {1: 130, 2: 111, 3: 34, 4: 58, 5: 68, 6: 154, 7: 154, 8: 96, 9: 44, 10: 164, 11: 106, 12: 63, 13: 87, 14: 106}; BLINKS = (.18, .62, 5.4, 46.4, 52.6); HERE = os.path.dirname(os.path.abspath(__file__))
src, out, wav = sys.argv[1:4]; NOCAP = 'nocap' in sys.argv
START = {1: 0., 2: 5.4, 3: 10., 4: 11.4, 5: 13.8, 6: 16.6, 7: 23., 8: 29.4, 9: 33.4, 10: 35.2, 11: 42., 12: 46.4, 13: 49., 14: 52.6, 15: 57.}
def name(i):
    t = i / FPS + 1e-6; s = max(k for k in START if START[k] <= t); f = min(LEN.get(s, 0) - 1, i - int(np.ceil(START[s] * FPS - 1e-6))); return (s, f)
n = int(round((START[15] + END) * FPS)); end0 = int(np.ceil(START[15] * FPS)); r = np.random.default_rng(716); miss = [name(i) for i in range(end0) if not os.path.exists('%s/s%d_%04d.png' % (src, *name(i)))]; print(n, 'frames,', len(miss), 'missing', miss[:4])
y, x = np.mgrid[0:H, 0:W].astype(np.float32); vig = (1 - .30 * np.clip(np.hypot((x - W / 2) / (W / 2), (y - H / 2) / (H / 2)) / 1.414, 0, 1) ** 2.4)[..., None].astype(np.float32); yy = (y - H / 2) / (H / 2)
def eyelids(a, t):
    k = max(max(0., 1 - abs(t - b) / .15) for b in BLINKS)
    if k <= 0: return a
    k = k * k * (3 - 2 * k); e = 1.35 * (1 - k) * (1 - .35 * ((x - W / 2) / (W / 2)) ** 2); m = np.clip((np.abs(yy - .12 * k) - e) / .16 + .5, 0, 1)[..., None]; return a * (1 - m) * (1 - .5 * k * m) + m * np.array([.115, .012, .010], np.float32)
rgba = lambda p: np.asarray(Image.open(f'{HERE}/cards/{p}.png').convert('RGBA'), np.float32) / 255
def shade(c):
    """Soft blue-grey shadow behind a caption: white words need it on bright snow."""
    al = Image.fromarray((c[..., 3] * 255).astype(np.uint8)); b = np.asarray(al.filter(ImageFilter.GaussianBlur(26)), np.float32) / 255 * 1.15 + np.asarray(al.filter(ImageFilter.GaussianBlur(7)), np.float32) / 255 * .45; b = np.clip(b, 0, .52)[..., None]; A = c[..., 3:]; o = A + b * (1 - A); rgb = (c[..., :3] * A + np.array([.05, .08, .13], np.float32) * b * (1 - A)) / np.maximum(o, 1e-4); return np.concatenate([rgb, o], -1).astype(np.float32)
over = lambda a, c, k, dy=0: (lambda q, m: a * (1 - m) + q[..., :3] * m)(*(lambda q: (q, q[..., 3:] * k))(np.roll(c, int(dy), 0)))
caps = [(at, min([at + max(b - a, .9) + .25] + [k - .14 for k in BLINKS if at < k]), shade(rgba('cap%d' % i))) for i, (a, b, at, x_) in enumerate(LINES) if x_ and not NOCAP]; card = rgba('end'); ss = lambda t, a, b: (lambda k: k * k * (3 - 2 * k))(min(1, max(0, (t - a) / (b - a))))
def load(i): return Image.open('%s/s%d_%04d.png' % (src, *name(i))).convert('RGB').resize((W, H), Image.LANCZOS)
pipe = subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', wav, '-af', 'volume=0dB', '-c:v', 'libx264', '-crf', '21', '-maxrate', '14M', '-bufsize', '28M', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', '-shortest', out], stdin=subprocess.PIPE); last = None; g0 = [np.clip(r.normal(size=(H // 2, W // 2)), -3, 3).repeat(2, 0).repeat(2, 1) * .55 + r.normal(size=(H, W)) * .6 for _ in range(7)]
for i in range(n):
    t = i / FPS
    if i < end0:
        if os.path.exists('%s/s%d_%04d.png' % (src, *name(i))): last = np.asarray(load(i), np.float32) / 255
        elif last is None: last = np.zeros((H, W, 3), np.float32)
        a = eyelids(last, t)
        for b, e, c in caps: a = over(a, c, ss(t, b - .05, b + .1) * (1 - ss(t, e - .12, e))) if b - .05 < t < e else a
    else:
        if i == end0: im = Image.fromarray((last * 255).astype(np.uint8)); bl = np.asarray(im.resize((270, 480), Image.BOX).filter(ImageFilter.GaussianBlur(9)).resize((W, H), Image.BICUBIC), np.float32) / 255 * np.array([.34, .46, .36], np.float32); sharp = last
        k = ss(t, START[15], START[15] + .4); a = sharp * (1 - k) + bl * k; a = over(a, card, ss(t, START[15] + .15, START[15] + .55), 26 * (1 - ss(t, START[15] + .15, START[15] + .7)))
    if 2.93 < t < 3.75: q = ss(t, 2.93, 3.0) * (1 - ss(t, 3.05, 3.75)); a = a + (np.array([.95, .98, 1.], np.float32) - a) * .62 * q          # daylight after the dark
    k = min(1, (t + .2) / .3) * min(1, max(0, (n / FPS - t) / .35)); a = a * vig; a = (a + g0[i % 7][..., None] * .010 * (1 - .5 * a.mean(-1, keepdims=True))) * k; pipe.stdin.write((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8).tobytes())
pipe.stdin.close(); pipe.wait(); print(out)
