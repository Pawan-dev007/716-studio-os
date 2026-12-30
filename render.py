"""Mirror-city reel renderer.

python render.py stills            check frames -> work/stills/
python render.py                   full render  -> settings.OUTPUT
Finished chunks are kept in work/chunks and reused; a chunk is re-rendered only when something it shows changes.
"""
import hashlib
import json
import os
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor

for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(v, "1")

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as ndi

import settings as S
from tools import FFMPEG, font

VERSION = 1                       # bump after changing how frames are drawn
W, H, FPS = S.W, S.H, S.FPS
HH = H // 2                       # height of one city
CHUNK = 30
F32 = np.float32
MIST_HALF = 90                    # half the height of the mist band


def ss(x, a, b):
    x = np.clip((x - a) / (b - a), 0, 1)
    return x * x * (3 - 2 * x)


def load_json(name, default):
    p = S.WORK / name
    return {**default, **json.loads(p.read_text())} if p.exists() else default


def city_path():
    return S.CITY_IMAGE if S.CITY_IMAGE.exists() else S.WORK / "city.png"


TIMING = load_json("timing.json", dict(hit=8.0, beats=[8.5 + .5 * i for i in range(20)], end=15.0))
HIT, END = TIMING["hit"], TIMING["end"]
# landmark: [x, y of the crown]; horizon: y; src_per_px is for a 2048 px wide photo
SCENE = load_json("scene.json", dict(landmark=[1130, 160], horizon=190, landmark_out_x=590, crown_out_y=128,
                                     src_per_px=1.39, g=0.17, k=0.27, far=0.10))


# ---------- static layers, built once per process ----------
class World:
    def __init__(self):
        im = Image.open(city_path()).convert("RGB")
        photo = np.asarray(im, F32) / 255
        self.h, self.w = photo.shape[:2]
        depth = np.asarray(Image.open(S.WORK / "depth.png").convert("L").resize(im.size), F32) / 255
        self.depth = depth
        scale = SCENE["src_per_px"] * self.w / 2048

        lx, crown = SCENE["landmark"]
        fx, fy = lx, SCENE["horizon"]
        x0 = lx - SCENE["landmark_out_x"] * scale
        y0 = crown - SCENE["crown_out_y"] * scale
        gx, gy = np.meshgrid(np.arange(W, dtype=F32), np.arange(HH, dtype=F32))
        self.PX = (gx * scale + x0 - fx).astype(F32)
        self.PY = (gy * scale + y0 - fy).astype(F32)
        self.F = (fx, fy)

        soft = ndi.gaussian_filter(photo, (.45, .45, 0))      # stops windows shimmering when minified
        c = np.clip((soft - .5) * 1.08 + .5, 0, 1)
        self.dusk = c.astype(F32)

        lum = soft @ np.array([.3, .59, .11], F32)
        warm = ss(soft[..., 0] - soft[..., 2], .16, .42) * ss(soft[..., 0], .5, .85)
        warm = warm[..., None]
        base = soft ** 1.12 * np.array([.20, .29, .50], F32)
        lights = np.clip(soft * np.array([1.18, .92, .62], F32), 0, 1.3) * warm
        bloom = ndi.gaussian_filter(lights, (4, 4, 0)) * .55 + ndi.gaussian_filter(lights, (18, 18, 0)) * .7
        self.night = (base * (1 - warm) + lights + bloom).astype(F32)
        del lum


def sample(img, y, x):
    """Bilinear lookup with clamped edges. img is (h, w) or (h, w, c)."""
    h, w = img.shape[:2]
    y = np.clip(y, 0, h - 1.001)
    x = np.clip(x, 0, w - 1.001)
    yi, xi = y.astype(np.int32), x.astype(np.int32)
    fy, fx = y - yi, x - xi
    if img.ndim == 3:
        fy, fx = fy[..., None], fx[..., None]
    flat = img.reshape(-1, *img.shape[2:])
    i = yi * w + xi
    a = flat[i] * (1 - fx) + flat[i + 1] * fx
    b = flat[i + w] * (1 - fx) + flat[i + w + 1] * fx
    return a * (1 - fy) + b * fy


def camera(wd, src, p):
    """Forward push with parallax: search depth from near to far, so near objects cover far ones."""
    g, k, N = SCENE["g"] * p, SCENE["k"] * p, 16
    fx, fy = wd.F
    D = np.zeros((HH, W), F32)
    found = np.zeros((HH, W), bool)
    prev = None
    for i in range(N + 1):
        d = 1 - i / N
        q = 1 - g - k * d
        diff = sample(wd.depth, wd.PY * q + fy, wd.PX * q + fx) - d
        hit = (diff >= 0) & ~found
        if i == 0:
            D[hit] = 1
        else:
            D[hit] = d + (1 / N) * np.clip(diff[hit] / (diff[hit] - prev[hit] + 1e-6), 0, 1)
        found |= hit
        prev = diff
    q = 1 - g - k * D
    return sample(src, wd.PY * q + fy, wd.PX * q + fx), D


# ---------- snow ----------
def snow_layers():
    rng = np.random.default_rng(716)
    out = []
    for n, size, speed, alpha in ((260, 1.1, 55, .55), (110, 2.0, 105, .60), (34, 4.6, 185, .34)):
        out.append(dict(x=rng.uniform(0, W, n), y=rng.uniform(0, HH + 40, n), r=size * rng.uniform(.75, 1.3, n),
                        v=speed * rng.uniform(.8, 1.2, n), ph=rng.uniform(0, 6.28, n), a=alpha * rng.uniform(.6, 1, n)))
    return out


SNOW = snow_layers()


def splat(buf, x, y, r, a):
    """Add gaussian dots. buf is (h, w) or (h, w, 3); a is scalar or rgb."""
    h, w = buf.shape[:2]
    R = int(np.ceil(r * 2.6)) + 1
    xi, yi = int(np.floor(x)), int(np.floor(y))
    x0, x1, y0, y1 = max(0, xi - R), min(w, xi + R + 1), max(0, yi - R), min(h, yi + R + 1)
    if x0 >= x1 or y0 >= y1:
        return
    gx = np.exp(-((np.arange(x0, x1) - x) ** 2) / (2 * r * r))
    gy = np.exp(-((np.arange(y0, y1) - y) ** 2) / (2 * r * r))
    s = np.outer(gy, gx).astype(F32)
    buf[y0:y1, x0:x1] += s if buf.ndim == 2 and np.ndim(a) == 0 and a == 1 else (s * a if buf.ndim == 2 else s[..., None] * a)


def snow(t):
    a = np.zeros((HH, W), F32)
    for L in SNOW:
        ys = (L["y"] + L["v"] * t) % (HH + 40) - 20
        xs = (L["x"] + 14 * np.sin(t * .8 + L["ph"]) + L["v"] * .12 * t) % (W + 40) - 20
        for x, y, r, al in zip(xs, ys, L["r"], L["a"]):
            splat(a, x, y, r, al)
    return np.clip(a, 0, .85)[..., None]


# ---------- fireworks ----------
COLORS = [(1, .72, .30), (1, .90, .72), (1, .36, .28), (.55, .76, 1)]


def make_bursts():
    if not S.FIREWORKS:
        return []
    rng = np.random.default_rng(2027)
    lx = SCENE["landmark_out_x"]
    times = [HIT, HIT + .06]
    last = HIT
    for b in TIMING["beats"]:
        if b > END - .5:
            break
        if b - last >= .42:
            times.append(b)
            last = b
    out = []
    for i, tb in enumerate(times):
        left = i % 2 == 0
        x = rng.uniform(90, lx - 170) if left else rng.uniform(lx + 170, W - 80)
        n = int(rng.integers(90, 130))
        ang = rng.uniform(0, 2 * np.pi, n)
        big = 1.25 if i < 2 else rng.uniform(.75, 1.1)
        sp = big * 290 * np.sqrt(rng.uniform(.15, 1, n))
        out.append(dict(t=tb, x=x, y=rng.uniform(150, 225), vx=np.cos(ang) * sp, vy=np.sin(ang) * sp,
                        c=np.array(COLORS[i % 4 if i > 1 else i], F32), life=rng.uniform(1.0, 1.7, n), big=big))
    return out


BURSTS = make_bursts()


def fireworks(t):
    """Returns (light layer, soft scene light) or None."""
    live = [b for b in BURSTS if 0 <= t - b["t"] < 1.8]
    if not live:
        return None
    buf = np.zeros((HH, W, 3), F32)
    glow = np.zeros((HH, W, 3), F32)
    gx, gy = np.arange(W), np.arange(HH)
    drag, grav = 2.1, 62
    for b in live:
        for j in range(16):                                  # the trail: the same sparks a little earlier
            a = t - b["t"] - j * .013
            if a < 0:
                break
            e = (1 - np.exp(-drag * a)) / drag
            x, y = b["x"] + b["vx"] * e, b["y"] + b["vy"] * e + .5 * grav * a * a
            f = np.clip(1 - a / b["life"], 0, 1) ** 1.3 * (1 - j / 16) ** 1.5
            hot = .8 * np.exp(-a * 7)
            col = b["c"] * (1 - hot) + np.array([1, .95, .85], F32) * hot
            for xx, yy, ff in zip(x, y, f):
                if ff > .02:
                    splat(buf, xx, yy, 1.25 if j else 1.7, col * (ff * (.62 if j else 1.5)))
        a = t - b["t"]
        en = np.exp(-a * 2.4) * b["big"]
        s = np.outer(np.exp(-((gy - b["y"]) ** 2) / (2 * 230 ** 2)), np.exp(-((gx - b["x"]) ** 2) / (2 * 260 ** 2)))
        glow += (s[..., None] * b["c"] * en).astype(F32)
    buf += ndi.gaussian_filter(buf, (3.5, 3.5, 0)) * 1.3 + ndi.gaussian_filter(buf, (15, 15, 0)) * 2.2
    return buf, glow


# ---------- mist ----------
def noise_tile(seed, sx, sy):
    n = np.random.default_rng(seed).standard_normal((HH, 2160)).astype(F32)
    n = ndi.gaussian_filter(n, (sy, sx), mode="wrap")
    return n / n.std()


NOISE = None


def mist(t, night):
    """Alpha and colour of the band for rows cy-300..cy+300."""
    global NOISE
    if NOISE is None:
        NOISE = noise_tile(1, 70, 26), noise_tile(2, 28, 13)
    xs = np.arange(W)
    a = NOISE[0][:600, (xs + int(t * 16)) % 2160] * (1 - (t * 16) % 1) + NOISE[0][:600, (xs + int(t * 16) + 1) % 2160] * ((t * 16) % 1)
    u = -t * 25 % 2160
    b = NOISE[1][:600, (xs + int(u)) % 2160] * (1 - u % 1) + NOISE[1][:600, (xs + int(u) + 1) % 2160] * (u % 1)
    n = .7 * a + .3 * b
    dy = np.abs(np.arange(600) - 299.5)[:, None]
    edge = MIST_HALF + n * 15 * ss(dy, 25, 90)
    alpha = ss(edge + 72 - dy, 0, 144).astype(F32)
    wisps = np.clip(.10 + n * .10, 0, .3) * ss(290 - dy, 0, 190)
    alpha = np.clip(1 - (1 - alpha) * (1 - wisps), 0, 1)[..., None]
    white, blue = np.array([.925, .94, .955], F32), np.array([.050, .085, .165], F32)
    col = (white * (1 - night) + blue * night) * (1 + n[..., None] * (.012 + .05 * night))
    return alpha, col


# ---------- type ----------
def text_mask(txt, weight, size, spacing, max_w=int(W * .85)):
    while True:
        f = font(weight, size)
        adv = [f.getlength(c) for c in txt]
        w = sum(adv) + spacing * size * (len(txt) - 1)
        if w <= max_w:
            break
        size -= 1
    im = Image.new("L", (int(w) + 40, int(size * 1.7)), 0)
    d = ImageDraw.Draw(im)
    x = 20.0
    for c, a in zip(txt, adv):
        d.text((x, im.height / 2), c, font=f, fill=255, anchor="lm")
        x += a + spacing * size
    return im


def full_mask(im, cx=None, cy=None, left=None):
    out = Image.new("L", (W, H), 0)
    out.paste(im, (left - 20 if left is not None else int(cx - im.width / 2), int(cy - im.height / 2)))
    return out


def layer(im):
    m = np.asarray(im, F32)[..., None] / 255
    sh = np.asarray(im.filter(ImageFilter.GaussianBlur(9)), F32)[..., None] / 255
    return m, np.clip(sh * 1.6, 0, 1)


_layers = {}


def layers():
    if not _layers:
        for key, txt in (("l1", S.LINE_1), ("l2", S.LINE_2)):
            _layers[key] = layer(full_mask(text_mask(txt, "light", 60, .085), cx=W / 2, cy=H / 2))
        if S.LOGO_FILE.exists():
            lg = Image.open(S.LOGO_FILE).convert("RGBA")
            lg.thumbnail((230, 110), Image.LANCZOS)
            im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            im.paste(lg, (64, 170))
            a = np.asarray(im, F32) / 255
            _layers["logo"] = a[..., :3], a[..., 3:]
            _layers["brand"] = layer(im.getchannel("A"))
        else:
            _layers["brand"] = layer(full_mask(text_mask(S.BRAND, "bold", 34, .05), cy=190, left=64))
    return _layers


def put(frame, key, amount, colour, shadow):
    if amount <= 0:
        return frame
    m, sh = layers()[key]
    if shadow:
        frame = frame * (1 - sh * shadow * amount)
    return frame * (1 - m * amount) + np.asarray(colour, F32) * (m * amount)


def end_card(t):
    age = t - END
    green = tuple(int(S.BRAND_COLOR[i:i + 2], 16) for i in (1, 3, 5))
    im = Image.new("RGB", (W, H), (255, 255, 255))
    if S.LOGO_FILE.exists():
        lg = Image.open(S.LOGO_FILE).convert("RGBA")
        lg = lg.resize([round(v * min(620 / lg.width, 380 / lg.height)) for v in lg.size], Image.LANCZOS)
        im.paste(lg, ((W - lg.width) // 2, 760 - lg.height // 2), lg)
    else:
        m = text_mask(S.BRAND, "bold", 104, .02)
        im.paste(green, (int((W - m.width) / 2), 760 - m.height // 2), m)
    half = int(150 * ss(age, 0, .5))
    ImageDraw.Draw(im).rectangle((W // 2 - half, 893, W // 2 + half, 895), fill=green)
    rows = ((S.END_CARD_LINE, "light", 58, 990, (38, 44, 40), .1),
            (S.PHONE, "bold", 76, 1130, (22, 26, 23), .2), (S.WEBSITE, "regular", 44, 1226, green, .3))
    for txt, wt, size, y, col, delay in rows:
        a = float(ss(age, delay, delay + .35))
        m = text_mask(txt, wt, size, .01).point(lambda v: int(v * a))
        im.paste(col, (int((W - m.width) / 2), y - m.height // 2), m)
    return np.asarray(im)


# ---------- one frame ----------
_world = None


def frame(n):
    global _world
    t = n / FPS
    if t >= END - 1e-6:
        return end_card(t)
    if _world is None:
        _world = World()
    wd = _world
    night = float(ss(t, 4.8, HIT - .1))
    mnight = float(ss(t, 5.7, HIT - .05))
    p = t / END                                              # constant speed: no easing, no stop before the cut

    src = wd.dusk if night == 0 else wd.night if night == 1 else wd.dusk * (1 - night) + wd.night * night
    half, D = camera(wd, src, p)

    fw = fireworks(t)
    if fw is not None:
        behind = 1 - ss(D, SCENE["far"], SCENE["far"] + .08)  # only over the far background
        half = half * (1 + fw[1] * .85) + fw[1] * .035
        half = half + fw[0] * behind[..., None]
    a = snow(t)
    half = half * (1 - a) + (np.array([1, 1, 1], F32) * (1 - .42 * night)) * a

    f = np.concatenate([half[::-1, ::-1], half])

    al, col = mist(t, mnight)
    if fw is not None:
        g = fw[1][:300]
        col = col + np.concatenate([g[::-1, ::-1], g]) * .07
    mid = slice(HH - 300, HH + 300)
    f[mid] = f[mid] * (1 - al) + col * al

    if t >= HIT:                                             # short warm flash on the hit
        fl = .42 * np.exp(-(t - HIT) / .13)
        if fl > .004:
            f = f * (1 - fl) + np.array([1, .88, .68], F32) * fl

    a1 = float(ss(t, .5, 1.2) * (1 - ss(t, 6.0, 6.8)))
    f = put(f, "l1", a1, (.10, .14, .19), 0)
    f = put(f, "l2", float(ss(t, HIT + .15, HIT + .7)), (1, 1, 1), .55)
    if "logo" in layers():
        rgb, m = _layers["logo"]
        f = f * (1 - _layers["brand"][1] * .25)
        f = f * (1 - m) + rgb * m
    else:
        f = put(f, "brand", 1, (1, 1, 1), .62)

    grain = np.random.default_rng(n).standard_normal((H, W, 1), dtype=F32) * .0065   # also hides banding
    return (np.clip(f + grain, 0, 1) * 255 + .5).astype(np.uint8)


# ---------- chunks ----------
def signature(a, b):
    """Changes only when something visible in frames a..b changes."""
    t0, t1 = a / FPS, b / FPS
    stat = lambda p: [p.stat().st_size, p.stat().st_mtime_ns] if p.exists() else None
    s = [VERSION, HIT, END, stat(S.LOGO_FILE), S.BRAND]
    if t0 < END:
        s += [SCENE, stat(city_path()), stat(S.WORK / "depth.png"), S.FIREWORKS, TIMING["beats"]]
        s += [S.LINE_1] if t0 < 6.8 and t1 > .5 else []
        s += [S.LINE_2] if t1 > HIT else []
    if t1 > END:
        s += [S.END_CARD_LINE, S.PHONE, S.WEBSITE, S.BRAND_COLOR]
    return hashlib.sha1(json.dumps(s).encode()).hexdigest()[:10]


def render_chunk(job):
    a, b, path = job
    tmp = path.with_suffix(".part.mp4")
    p = subprocess.Popen(
        [FFMPEG, "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
         "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "medium",
         "-crf", "17", "-threads", "1", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709",
         "-color_trc", "bt709", "-color_range", "tv", "-video_track_timescale", "15360", str(tmp)], stdin=subprocess.PIPE)
    for n in range(a, b):
        p.stdin.write(frame(n).tobytes())
    p.stdin.close()
    if p.wait():
        raise RuntimeError(f"ffmpeg failed on frames {a}-{b}")
    tmp.replace(path)
    return path.name


def full():
    out = S.WORK / "chunks"
    out.mkdir(parents=True, exist_ok=True)
    total = S.SECONDS * FPS
    jobs = [(a, min(a + CHUNK, total)) for a in range(0, total, CHUNK)]
    jobs = [(a, b, out / f"{a:04d}_{signature(a, b)}.mp4") for a, b in jobs]
    todo = [j for j in jobs if not j[2].exists()]
    print(f"{len(todo)} of {len(jobs)} chunks to render", flush=True)
    with ProcessPoolExecutor(max(1, (os.cpu_count() or 2) - 1)) as ex:
        for name in ex.map(render_chunk, todo):
            print(name, flush=True)
    lst = S.WORK / "chunks.txt"
    lst.write_text("".join(f"file '{j[2].as_posix()}'\n" for j in jobs))
    S.OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([FFMPEG, "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-i",
                    str(S.WORK / "master.wav"), "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k",
                    "-t", str(S.SECONDS), "-movflags", "+faststart", str(S.OUTPUT)], check=True)
    print(S.OUTPUT)


def still(t):
    p = S.WORK / "stills" / f"{t:05.2f}.png"
    Image.fromarray(frame(round(t * FPS))).save(p)
    return p


if __name__ == "__main__":
    if sys.argv[1:2] == ["stills"]:
        (S.WORK / "stills").mkdir(parents=True, exist_ok=True)
        ts = [float(x) for x in sys.argv[2:]] or [2, 6.9, HIT + .2, 11, 14.8, 17.5]
        with ProcessPoolExecutor(3) as ex:
            for p in ex.map(still, ts):
                print(p)
    else:
        full()
