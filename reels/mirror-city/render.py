"""One unbroken push over a mirrored Buffalo, matched to the reference clip.
python render.py stills | python render.py all        (run prep.py once first)
Reference timing: text and mist from frame 1; the two worlds close in the whole time and faster at the end; text dissolves 8.8-11.2 s, mist from 9.6 s; hard cut to white at 21.2 s; ends 23.5 s."""
import os, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
os.environ.setdefault("OMP_NUM_THREADS", "1")
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy.ndimage import map_coordinates as mc, gaussian_filter as gf

TALL = os.environ.get("FORMAT") == "vertical"         # FORMAT=vertical python render.py all -> full-screen 9:16
W, H = (1080, 1920) if TALL else (1440, 1080)         # otherwise 4:3, like the reference
HH, FPS = H // 2, 30
ZOOMED = 1.3 if TALL else 1.0                         # the tall frame shows the city this much larger; distances follow
SUB = "vertical/" if TALL else ""
CUT, DUR = 21.2, 23.5
OVER = 225 if TALL else 170                                           # rows each world is drawn past the middle, so the skylines can interlock
LINE = "ONE YEAR ENDS. ANOTHER BEGINS."
CARD, PHONE, SITE = "Happy New Year, Buffalo", "716-466-9969", "716lawncare.com"
GREEN = (26, 92, 41)
F32 = np.float32
cv2.setNumThreads(1)


def font(weight, size):
    for p in (f"/usr/share/fonts/opentype/inter/InterDisplay-{weight}.otf", f"/usr/share/fonts/opentype/inter/Inter-{weight}.otf",
              "C:/Windows/Fonts/arial.ttf", "/System/Library/Fonts/Helvetica.ttc", "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"):
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    raise SystemExit("No sans font found")


def ss(a, b, x):
    x = np.clip((x - a) / (b - a), 0, 1)
    return x * x * (3 - 2 * x)


def grade(p, depth):
    """The reference look: warm white ground, rich brick, teal kept to the shadows and the distance."""
    p = np.clip(p * np.array([1.055, 1.0, .925], F32), 0, 1)    # the photo is blue; neutral to slightly warm whites
    L = (p @ np.array([.30, .59, .11], F32))[..., None]
    warm = np.clip((p[..., :1] - p[..., 2:] - .05) * 3.4, 0, 1)
    q = L + (p - L) * (.62 + .50 * warm)
    q = q * (1 + warm * np.array([.03, -.045, -.02], F32))
    q = np.clip((q - .045) / .90, 0, 1)
    q = q * q * (3 - 2 * q) * .42 + q * .58
    sh = (1 - ss(.30, .80, L)) * (1 - .72 * warm)
    q = q * (1 - sh * np.array([.26, .02, .05], F32)) + sh * np.array([.0, .040, .038], F32)
    far = (1 - ss(.0, .22, depth))[..., None]
    q = q * (1 - .30 * far) + np.array([.74, .845, .82], F32) * .30 * far
    return np.clip(q * np.array([.985, .982, .965], F32), 0, 1)


class World:
    def __init__(self):
        self.near, self.dep = self.load("city_day.jpg", "depth_clean.png", "haze.png")
        self.back, self.dep_b = self.load("city_behind.png", "depth_behind.png", "depth_behind.png")
        self.solid = np.asarray(Image.open("haze.png"), F32) / 255
        self.cliff = np.asarray(Image.open("cliff.png"), F32) / 255
        self.F = (1026., 172.)                                  # City Hall, just above the horizon
        u, v = np.meshgrid(np.arange(W, dtype=F32), np.arange(-OVER, HH, dtype=F32))
        self.S = S = .88 if TALL else 1.215                     # photo pixels per output pixel
        cx = 907 if TALL else 890                               # the two City Halls stand side by side, never tip to tip
        self.PX, self.PY = (cx + (u - W / 2) * S - self.F[0]).astype(F32), ((v - 65.3 * ZOOMED) * S).astype(F32)

    @staticmethod
    def load(photo, depth, haze):
        im = Image.open(photo).convert("RGB")
        im = im.resize((im.width * 2, im.height * 2), Image.LANCZOS)      # smoother sampling during the push
        p = np.asarray(im, F32) / 255
        p = np.clip(p + (p - gf(p, (2.2, 2.2, 0))) * .38, 0, 1)
        h = np.asarray(Image.open(haze)).astype(F32); h /= 65535 if h.max() > 255 else 255
        h = cv2.resize(h, im.size, interpolation=cv2.INTER_LINEAR)
        return grade(p, h).astype(F32), np.asarray(Image.open(depth)).astype(F32) / 65535


def pick(a, x, y):
    return cv2.remap(a, x, y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


def march(w, dep, PY, g, k, N):
    """For every output pixel, the first surface its ray meets, near to far; returns where that is in the photo."""
    found = np.zeros(PY.shape, bool); D = np.zeros(PY.shape, F32); prev = np.full(PY.shape, -1, F32)
    for i in range(N + 1):
        d = 1 - i / N; q = 1 - g - k * d
        diff = pick(dep, w.PX * q + w.F[0], PY * q + w.F[1]) - d
        hit = (diff >= 0) & ~found
        D[hit] = 1 if i == 0 else d + (1 / N) * np.clip(diff[hit] / (diff[hit] - prev[hit] + 1e-6), 0, 1)
        found |= hit; prev = diff
        if found.all():
            break
    q = 1 - g - k * D
    return PY * q + w.F[1], w.PX * q + w.F[0]


def closing(t):
    """How far each world has moved toward the other, in output pixels. A zoom alone pushes the ground away from the
    middle; the 105 * p term outruns that, so both whole cities visibly travel inward from the first frame to the cut."""
    x = t / CUT
    p = 1 - (1 - x) ** 1.75 * (1 - .06 * x)
    if TALL:                                                    # more ground in view, so the cities travel farther
        return 65.3 * ZOOMED - 275 + 150 * p + 190 * x + 32 * x ** 4
    return -110 + 105 * p + 110 * x + 35 * x ** 4


def camera(w, t):
    # measured from the reference: quick at first, almost still by the cut
    x = t / CUT
    p = 1 - (1 - x) ** 1.75 * (1 - .06 * x)
    g, k, N = (.20 * p, .04 * p, 96) if TALL else (.205 * p, .10 * p, 96)
    PY = w.PY + F32(closing(t) * w.S)
    look = lambda tex, y, x: np.stack([mc(tex[..., j], [y * 2 + .5, x * 2 + .5], order=1, mode="nearest", prefilter=False) for j in range(3)], -1)
    y, x = march(w, w.dep, PY, g, k, N); a = look(w.near, y, x)
    solid = ss(.10, .20, pick(w.solid, x.astype(F32), y.astype(F32)))[..., None]
    m = ss(.25, .6, pick(w.cliff, x.astype(F32), y.astype(F32))) * ss(0, .06, p)   # rays that land on the side of an edge
    m = gf(m.astype(F32), .7)[..., None]
    if m.max() > .01:
        y, x = march(w, w.dep_b, PY, g, k, N); a = a * (1 - m) + look(w.back, y, x) * m
    return a, solid


def collide(a, solid):
    """Lower world and its 180-degree twin on one canvas. Pale sky gives way to whatever is behind it; buildings are solid."""
    fade = ss(0, 60, np.arange(a.shape[0], dtype=F32))[:, None, None]
    a = a * fade + 1 - fade; solid = solid * fade
    low, sl = np.ones((H, W, 3), F32), np.zeros((H, W, 1), F32)
    low[HH - OVER:], sl[HH - OVER:] = a, solid
    top, st = low[::-1, ::-1], sl[::-1, ::-1]
    im = np.minimum(low, top)
    im = im * (1 - st) + top * st
    return im * (1 - sl) + low * sl


rng = np.random.default_rng(716)
SNOW = []
for n, sz, vy, vx, al in ((150, .8, 46, 8, .34), (50, 1.4, 80, 16, .32)):
    a = np.zeros((HH, W), F32); a[rng.integers(0, HH, n), rng.integers(0, W, n)] = rng.uniform(.5, 1, n)
    a = gf(a, sz, mode="wrap"); SNOW.append((a / a.max() * al, vy, vx))
NZ = sum(gf(rng.normal(size=(HH, 2 * W)), (s * .5, s * 1.7), mode="wrap") * s * k for s, k in ((24, 1), (60, 1.4)))
NZ = (NZ / NZ.std()).astype(F32)
DY = np.abs(np.arange(H) - H / 2 + .5)[:, None]


def shift(a, x):
    i = int(np.floor(x)); f = x - i
    return np.roll(a, i, 1)[:, :W] * (1 - f) + np.roll(a, i + 1, 1)[:, :W] * f


def mist(t):
    out = ss(9.6, 16.5, t)                                     # the worlds meet
    n = shift(NZ, t * 11); n = np.concatenate([n[::-1, ::-1], n])
    gap = max(0., -closing(t)) / ZOOMED                                 # the band is squeezed as the worlds approach
    dy = DY / ZOOMED
    core = 1 - ss(34 + gap * .5, 124 + gap * .9, dy + n * 13 * ss(15, 70, dy))
    haze = np.exp(-(dy / 165) ** 2) * np.clip(.30 + .13 * n, 0, .7)
    a = core * (1 - .80 * out) + haze * (1 - core) * (1 - .35 * out)
    return np.clip(a, 0, 1)[..., None].astype(F32)


def text(s, weight, size, max_w):
    while font(weight, size).getlength(s) > max_w:
        size -= 1
    f = font(weight, size)
    im = Image.new("L", (int(f.getlength(s)) + 20, int(size * 1.6)), 0)
    ImageDraw.Draw(im).text((10, im.height / 2), s, font=f, fill=255, anchor="lm")
    return im


def logo(width):
    i = Image.open("logo.png").convert("RGBA")
    # LAWN CARE is cut out of the bar; back it with white so it reads on any background
    a = np.asarray(i).copy(); bar = a[338:381, 192:452]; al = bar[..., 3:] / 255.
    bar[..., :3] = bar[..., :3] * al + 255 * (1 - al); bar[..., 3] = 255
    i = Image.fromarray(a).crop((53, 84, 460, 428))
    return i.resize((width, round(width * i.height / i.width)), Image.LANCZOS)


T = np.asarray(text(LINE, "Light", 56 if TALL else 52, W * (.84 if TALL else .8)), F32)[..., None] / 255
LG = logo(190 if TALL else 132)
# in the tall version the logo sits clear of Instagram's top bar
_c = Image.new("RGBA", (W, H)); _c.paste(LG, (64, 250) if TALL else (62, 50)); _c = np.asarray(_c, F32) / 255
_g = np.clip(gf(_c[..., 3], 11) * 1.4, 0, .82)[..., None]


def end_card():
    im = Image.new("RGB", (W, H), (253, 253, 253)); d = ImageDraw.Draw(im)
    lg = logo(540 if TALL else 470); y = 590 if TALL else 232
    d.rectangle((W // 2 - 330, y - 40, W // 2 + 330, y - 38), fill=GREEN)
    im.paste(lg, ((W - lg.width) // 2 - 8, y), lg); y += lg.height + 34
    d.rectangle((W // 2 - 330, y, W // 2 + 330, y + 2), fill=GREEN)
    for s, wt, z, dy, c in ((CARD, "Light", 46 if TALL else 40, 56 if TALL else 50, (40, 46, 42)), (PHONE, "SemiBold", 70 if TALL else 56, 152 if TALL else 132, GREEN), (SITE, "Regular", 42 if TALL else 34, 234 if TALL else 198, (70, 76, 72))):
        m = text(s, wt, z, W * .85); im.paste(c, ((W - m.width) // 2, y + dy - m.height // 2), m)
    return np.asarray(im)


_w = None


def frame(n):
    global _w
    t = n / FPS
    if t >= CUT - 1e-6:
        return end_card()
    _w = _w or World()
    im = collide(*camera(_w, t))
    for a, vy, vx in SNOW:
        z = np.roll(a, (int(vy * t) % HH, int(vx * t + 10 * np.sin(t * .8)) % W), (0, 1))[..., None]
        z = np.concatenate([z[::-1, ::-1], z]); im = im + z * (1 - im)
    a = mist(t); im = im * (1 - a) + np.array([.940, .966, .945], F32) * a
    k = float(1 - ss(8.8, 11.2, t))
    if k > 0:
        y, x = H // 2 - T.shape[0] // 2, (W - T.shape[1]) // 2
        r = im[y:y + T.shape[0], x:x + T.shape[1]]; r[:] = r * (1 - T * k) + .09 * T * k
    im = im * (1 - _g) + _g; im = im * (1 - _c[..., 3:]) + _c[..., :3] * _c[..., 3:]
    im = im + np.random.default_rng(n).standard_normal((H, W, 1), dtype=F32) * .006
    return (np.clip(im, 0, 1) * 255 + .5).astype(np.uint8)


def seg(a, b):
    out = Path(f"chunks/{SUB}{a:04d}.mp4")
    if out.exists():
        return out
    tmp = out.with_suffix(".part.mp4")
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-crf", "17", "-preset", "medium",
                          "-threads", "1", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", str(tmp)], stdin=subprocess.PIPE)
    for i in range(a, b):
        p.stdin.write(frame(i).tobytes())
    p.stdin.close(); assert p.wait() == 0
    tmp.replace(out); return out


def still(t):
    Image.fromarray(frame(round(t * FPS))).save(f"stills/{SUB}{t:05.2f}.png")


if __name__ == "__main__":
    ex = ProcessPoolExecutor(max(1, (os.cpu_count() or 2) - 1))
    if sys.argv[1] == "stills":
        Path("stills/" + SUB).mkdir(parents=True, exist_ok=True); list(ex.map(still, [float(x) for x in sys.argv[2:]] or [0, 7, 14, 17, 21.1, 22.5]))
    else:
        Path("chunks/" + SUB).mkdir(parents=True, exist_ok=True); n = round(DUR * FPS)
        fs = list(ex.map(seg, range(0, n, 30), [min(n, a + 30) for a in range(0, n, 30)]))
        Path(f"chunks/{SUB}list.txt").write_text("".join(f"file '{f.name}'\n" for f in fs))
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", f"chunks/{SUB}list.txt", "-c", "copy", "-movflags", "+faststart", f"716_mirror_city_{'vertical_' if TALL else ''}silent.mp4"], check=True)
