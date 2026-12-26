"""python sound716.py OUT.wav : wind, leaves, truck, blower, rake, birds, music from numpy, plus the squirrel's voice (voice/squirrel.mp3)."""
import sys, os, wave, subprocess, numpy as np
SR = 44100; LEN = 26.6; N = int(SR * LEN); r = np.random.default_rng(716); tt = np.arange(N) / SR
def band(n, lo, hi, g=r):
    """Noise kept between two pitches."""
    X = np.fft.rfft(g.normal(size=n)); f = np.fft.rfftfreq(n, 1 / SR); w = 1 / (1 + (lo / np.maximum(f, 1)) ** 4) / (1 + (f / hi) ** 4); y = np.fft.irfft(X * w, n); return y / (np.abs(y).max() + 1e-9)
def curve(pts): return np.interp(tt, *zip(*pts))
def slow(sp, k): return np.interp(tt, np.arange(0, 31, sp), np.random.default_rng(k).random(len(np.arange(0, 31, sp))))
fx = np.zeros((N, 2)); music = np.zeros((N, 2))
def add(buf, t, y, pan=0., vol=1.):
    i = int(t * SR); y = y[:max(0, N - i)]
    if i < 0 or len(y) == 0: return
    a = (pan + 1) * np.pi / 4; buf[i:i + len(y), 0] += y * np.cos(a) * vol * 1.2; buf[i:i + len(y), 1] += y * np.sin(a) * vol * 1.2
def rustle(ln=.16, lo=1500, hi=7500):
    n = int(ln * SR); y = np.zeros(n)
    for _ in range(r.integers(4, 9)): i = r.integers(0, max(1, n - 900)); m = r.integers(200, 900); y[i:i + m] += band(m, lo, hi) * np.exp(-np.linspace(0, 6, m)) * r.uniform(.3, 1)
    return 1.9 * y * np.minimum(1, np.linspace(0, 8, n)) * np.linspace(1, 0, n) ** .5
def pat(ln=.09, lo=60, hi=420): n = int(ln * SR); t = np.arange(n) / SR; return band(n, lo, hi) * np.exp(-t * 55) + .6 * np.sin(2 * np.pi * 95 * t * (1 - t * 2)) * np.exp(-t * 60)
def knock(f, ln=.22): t = np.arange(int(ln * SR)) / SR; return sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * d) for k, a, d in ((1, 1, 26), (2.41, .5, 40), (4.3, .25, 70))) + .3 * band(len(t), 900, 4000) * np.exp(-t * 160)
def whoosh(ln, lo, hi): n = int(ln * SR); return band(n, lo, hi) * np.sin(np.linspace(0, np.pi, n)) ** 2
def bird(kind, k):
    g = np.random.default_rng(k); out = np.zeros(int(1.4 * SR)); t0 = 0
    for i in range(g.integers(3, 6)):
        ln = g.uniform(.07, .15); t = np.arange(int(ln * SR)) / SR; f = kind * g.uniform(.9, 1.1) * (1 + .22 * np.sin(2 * np.pi * t / ln * g.uniform(.6, 1.6) + g.uniform(0, 6)) + .04 * np.sin(2 * np.pi * 46 * t)); y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / ln) ** 1.2
        i0 = int(t0 * SR); out[i0:i0 + len(y)] += y[:len(out) - i0]; t0 += ln + g.uniform(.03, .13)
    for d, a in ((.13, .3), (.29, .18), (.47, .1)): n = int(d * SR); out[n:] += out[:-n] * a
    return out

lvl = curve([(0, .6), (3, .7), (3.6, .75), (6.6, .7), (6.9, .3), (10.6, .3), (11, .4), (15.6, .4), (16, .2), (19.4, .2), (20, .3), (26.6, .3)])
for c in (0, 1): fx[:, c] += band(N, 120, 650) * lvl * (.55 + .65 * slow(1.3, c + 1)) * .2 + band(N, 1800, 6500) * lvl * slow(.7, c + 9) ** 2 * .10
# 1: running through leaves, the same clock as the paws (shots.gait)
sys.path.insert(0, '../squirrel'); from config import STEPS_PER_SEC
for side, off in ((-1, 0.), (1, .12)):
    k = 0
    while (k - off) / (STEPS_PER_SEC / 2) < 2.9:
        t = (k - off) / (STEPS_PER_SEC / 2); k += 1
        if t >= 0: add(fx, t, pat(.08), side * .35, .30); add(fx, t, rustle(.24), side * .35, .55)
add(fx, 3.0, rustle(.5), 0, .35)
# 2: leaves coming down
for t in np.sort(r.uniform(3.6, 6.7, 16)): add(fx, t, rustle(.14, 2500, 8000), r.uniform(-.8, .8), r.uniform(.05, .16))
# 3: digging, one scratch per stroke, then nothing
for i in range(9): t = 6.8 + .42 + .27 * i; s = -1 if i % 2 else 1; add(fx, t - .02, rustle(.26), s * .4, .8); add(fx, t, whoosh(.16, 700, 3800), s * .4, .30); add(fx, t + .02, pat(.07), s * .3, .3)
for t in (9.75, 9.95): add(fx, t, rustle(.3, 2500, 8000), .2, .10)
# 4: up out of the leaves, the truck arrives and brakes
add(fx, 10.8, rustle(.55), 0, .8)
n = int(5.0 * SR); t = np.arange(n) / SR; rpm = np.interp(t, [0, .8, 1.95, 2.3, 4.4, 5], [44, 40, 27, 24, 24, 20]); ph = 2 * np.pi * np.cumsum(rpm) / SR; eng = sum(np.sin(ph * k + k * k) * w for k, w in ((1, .8), (2, 1), (3, .6), (4, .5), (6, .3), (8, .16))) * (1 + .25 * band(n, 5, 60)) + .35 * band(n, 90, 500); eng = eng / np.abs(eng).max() * np.interp(t, [0, .3, 1.6, 2.2, 4.0, 4.4], [.0, .5, 1, .62, .5, 0])
add(fx, 10.75, eng, .35, .36); tire = band(n, 500, 2600) * np.interp(t, [0, .3, 1.2, 1.95, 2.05], [0, .5, 1, .25, 0]); add(fx, 10.8, tire, .3, .16)
u = np.arange(int(.5 * SR)) / SR; add(fx, 12.35, (np.sin(2 * np.pi * (1850 + 90 * u) * u) * .5 + band(len(u), 1500, 4000)) * np.sin(np.pi * u / .5) ** 2, .3, .035); add(fx, 12.76, knock(62, .4), .3, .45)
for t0 in (13.05, 13.22): add(fx, t0, knock(95, .25), .4, .55); add(fx, t0, pat(.12, 90, 900), .4, .5)              # doors
# 5: three people walking in leaves
for v, p, q in ((1.42, 0, 0.), (1.38, -.5, .37), (1.45, .5, .71)):
    for k in range(9):
        t0 = 13.2 + (k * .70 - q % .70) / v
        if 13.2 < t0 < 15.85: near = .35 + .5 * (t0 - 13.2) / 2.6; add(fx, t0, pat(.12, 50, 300), p, .45 * near); add(fx, t0 + .01, rustle(.32), p, .7 * near)
add(fx, 13.9, bird(2300, 12), .1, .05)
# 6: blower and rake
n = int(4.3 * SR); t = np.arange(n) / SR; f0 = np.interp(t, [0, .5, 4.3], [95, 172, 172]) * (1 + .035 * np.sin(2 * np.pi * t / 1.7)); ph = 2 * np.pi * np.cumsum(f0) / SR; blow = sum(np.sin(ph * k + k) / k ** .8 for k in range(1, 9)) * .16 + band(n, 350, 3400) * .9 + band(n, 60, 240) * .4; blow = blow / np.abs(blow).max() * np.interp(t, [0, .35, .9, 1.4, 3.9, 4.3], [0, .25, .4, .85, .85, 0]) * (.85 + .15 * np.sin(2 * np.pi * t / 1.7))
add(fx, 15.45, blow, -.1, .42)
for t0 in np.arange(15.9, 19.4, .085): add(fx, t0, rustle(r.uniform(.12, .3)), r.uniform(-.9, .3), r.uniform(.1, .32))
for k in range(4):
    t0 = 15.8 + (k + .18) * 1.55 - .3
    if 15.9 < t0 < 19.2: q = int(.7 * SR); add(fx, t0, band(q, 1600, 6500) * np.sin(np.linspace(0, np.pi, q)) * (.65 + .35 * np.sign(np.sin(np.linspace(0, 330, q)))), .6, .20)
# 7: quiet clean lawn, soft steps, the acorn
for t0 in (19.75, 19.98, 20.22, 20.46, 20.70): add(fx, t0, pat(.07), r.uniform(-.3, .3), .30); add(fx, t0, rustle(.12, 900, 3600), 0, .10)
for t0, v in ((21.28, .4), (21.38, .25), (22.0, .14), (22.15, .1)): add(fx, t0, knock(880 + 60 * r.random(), .07), .1, v)
for t, f, p, v, k in ((1.2, 3300, -.7, .07, 1), (4.4, 4100, .6, .06, 2), (5.9, 2700, -.5, .06, 3), (19.9, 3700, .7, .09, 4), (20.9, 3000, -.7, .08, 5), (22.4, 4300, .5, .07, 6), (24.8, 2900, -.3, .05, 7)): add(fx, t, bird(f, k), p, v)
CH = [(0, 6.9, (98., 146.8, 196., 246.9)), (6.6, 11.0, (82.4, 123.5, 196., 246.9)), (10.7, 15.9, (65.4, 130.8, 196., 246.9, 329.6)), (15.6, 19.9, (73.4, 146.8, 220., 293.7)), (19.5, 23.4, (65.4, 130.8, 196., 246.9, 329.6)), (23.1, LEN, (98., 146.8, 196., 246.9, 392.))]
for a, b, fs in CH:
    n = int((b - a) * SR); t = np.arange(n) / SR; e = np.clip(t / .5, 0, 1) * np.clip((b - a - t) / .6, 0, 1); e = e * e * (3 - 2 * e)
    for c in (0, 1): y = sum(np.sin(2 * np.pi * f * (1 + d) * t + c * 1.3 + 3 * d * 1e3) * w / (1 + i * .55) + .16 * np.sin(4 * np.pi * f * (1 + d) * t) / (1 + i) for i, f in enumerate(fs) for d, w in ((-.0016, 1), (.0019, 1), (0, .7))); i0 = int(a * SR); q = min(n, N - i0); music[i0:i0 + q, c] += (y * e)[:q]
for i, f in enumerate((392., 493.9, 587.3, 784.)): add(music, 23.2 + i * .13, np.exp(-np.arange(int(2.5 * SR)) / SR * 2.2) * np.sin(2 * np.pi * f * np.arange(int(2.5 * SR)) / SR), -.3 + .2 * i, 1.8)
music *= curve([(0, .7), (6.6, .7), (9.6, .5), (10.2, .12), (10.9, .5), (13.2, 1.), (19.5, 1.), (23.2, 1.3), (LEN, 1.1)])[:, None] * .020
# voice: cut from one take, laid on the picture
raw = np.frombuffer(subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', 'voice/squirrel.mp3', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32); vo = np.zeros(N)
from lines import LINES
for a, b, at, _ in LINES:
    y = raw[int(max(0, a - .06) * SR):int((b + .16) * SR)].copy(); m = int(.02 * SR); y[:m] *= np.linspace(0, 1, m); m = int(.08 * SR); y[-m:] *= np.linspace(1, 0, m); y *= .16 / np.sqrt((y[np.abs(y) > .012] ** 2).mean()) * (.8 if b - a < 1 else 1.); i = int((at - .06) * SR); y = y[:N - i]; vo[i:i + len(y)] += y
m = int(.12 * SR); duck = np.convolve(np.abs(vo) > .015, np.ones(m) / m, 'same').clip(0, 1); m = int(.2 * SR); duck = np.convolve(duck, np.ones(m) / m, 'same')
mix = (fx * .75 + music) * (1 - .62 * np.clip(duck * 1.5, 0, 1))[:, None] + vo[:, None] * 1.0; mix *= (np.clip(tt / .15, 0, 1) * np.clip((LEN - tt) / .9, 0, 1))[:, None]; mix = np.tanh(mix * 1.7) / 1.05; mix *= .89 / np.abs(mix).max()
w = wave.open(sys.argv[1], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype('<i2').tobytes()); w.close()
for a, b, at, x in LINES: s_, e_ = int(at * SR), int((at + b - a) * SR); bed = (mix[s_:e_].mean(1) - 0); print('%5.1f %-42s voice %.3f' % (at, x, np.sqrt((vo[s_:e_] ** 2).mean())), 'bed %.3f' % np.sqrt((((fx * .75 + music) * (1 - .62 * np.clip(duck * 1.5, 0, 1))[:, None])[s_:e_] ** 2).mean()))
