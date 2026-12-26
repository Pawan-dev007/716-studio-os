"""python sound.py OUT.wav : the whole soundtrack from numpy. No sound files."""
import sys, wave, numpy as np
from config import *
SR = 44100; N = SR * 30; r = np.random.default_rng(SEED); tt = np.arange(N) / SR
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
# wind: filtered noise that rises and falls, faster air in the runs, shut out inside the tree
lvl = curve([(0, .4), (1, .6), (3.2, .7), (4.2, .32), (6.4, .4), (6.9, .95), (7.6, .4), (8.9, .5), (9.6, .95), (11.6, .9), (12.2, .3), (17, .2), (20.6, .25), (21.3, .8), (23.2, .7), (23.7, .22), (26.8, .2), (27.4, .34), (30, .3)]); inside = curve([(0, 0), (23.45, 0), (23.7, 1), (26.8, 1), (27.6, .55), (30, .5)])
for c in (0, 1):
    fx[:, c] += (band(N, 120, 650) * (1 - inside) + band(N, 50, 230) * inside * 1.2) * lvl * (.55 + .65 * slow(1.3, c + 1)) * .25
    fx[:, c] += band(N, 1800, 6500) * lvl * (1 - inside) * slow(.7, c + 9) ** 2 * .10
def rustle(ln=.16, lo=1500, hi=7500):
    n = int(ln * SR); y = np.zeros(n)
    for _ in range(r.integers(4, 9)): i = r.integers(0, max(1, n - 900)); m = r.integers(200, 900); y[i:i + m] += band(m, lo, hi) * np.exp(-np.linspace(0, 6, m)) * r.uniform(.3, 1)
    return 1.9 * y * np.minimum(1, np.linspace(0, 8, n)) * np.linspace(1, 0, n) ** .5
def pat(ln=.09, lo=60, hi=420): n = int(ln * SR); t = np.arange(n) / SR; return band(n, lo, hi) * np.exp(-t * 55) + .6 * np.sin(2 * np.pi * 95 * t * (1 - t * 2)) * np.exp(-t * 60)
def scrape(ln=.10): n = int(ln * SR); return band(n, 2200, 8000) * np.exp(-np.linspace(0, 5, n)) * (.6 + .4 * np.sign(np.sin(np.linspace(0, 190, n))))
def knock(f, ln=.22): t = np.arange(int(ln * SR)) / SR; return sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * d) for k, a, d in ((1, 1, 26), (2.41, .5, 40), (4.3, .25, 70))) + .3 * band(len(t), 900, 4000) * np.exp(-t * 160)
# steps on the frames where the paws land: the same clock as shots.py
cyc = STEPS_PER_SEC / 2.
def steps(t0, a, b, rate, kind, v0, v1):
    for side, off in ((-1, 0.), (1, .12)):
        k = 0
        while (k - off) / rate < b:
            t = (k - off) / rate; k += 1
            if t < a: continue
            v = v0 + (v1 - v0) * (t - a) / (b - a); p = side * .35
            if kind == 'moss': add(fx, t0 + t, pat(), p, .42 * v); add(fx, t0 + t + .01, rustle(.10, 900, 4200), p, .10 * v)
            if kind == 'leaves': add(fx, t0 + t, pat(.08), p, .34 * v); add(fx, t0 + t, rustle(.24), p, .50 * v)
            if kind == 'bark':
                add(fx, t0 + t, knock(230 + r.uniform(-30, 30), .1), p, .13 * v)
                for q in range(3): add(fx, t0 + t + .012 * q, scrape(.05), p, .16 * v)
steps(0, 0, 3.4, cyc, 'moss', .8, 1.); steps(9, 0, 2.75, cyc * 1.3, 'bark', 1., 1.)
def whoosh(ln, lo, hi): n = int(ln * SR); return band(n, lo, hi) * np.sin(np.linspace(0, np.pi, n)) ** 2
add(fx, 3.15, whoosh(.45, 500, 2600), -.4, .22)                                                                              # the glance down
for t, v in ((4.5, .22), (5.1, .18), (5.8, .22), (6.35, .3)): add(fx, t, rustle(.25), .1, v); add(fx, t, pat(), 0, .22)       # creeping up
add(fx, 6.6, whoosh(.85, 250, 1500), 0, .4); add(fx, 7.4, pat(.12), 0, .8); add(fx, 7.4, rustle(.45), 0, .9); add(fx, 8.0, rustle(.3), 0, .3)   # leap and landing
add(fx, 8.7, whoosh(.5, 300, 2200), .2, .4); add(fx, 11.75, pat(.12), 0, .7); add(fx, 11.78, rustle(.5), 0, .95)             # over the edge, down into the leaves
for t, v in ((13.35, .42), (13.6, .36), (15.05, .36), (15.35, .32), (16.6, .3)): add(fx, t, rustle(.28), .1, v); add(fx, t, pat(), 0, .25)
for i in range(6): add(fx, 14.1 + i * .16, whoosh(.09, 1400, 5200), 0, .10)                                                  # sniffing
add(fx, 17.05, rustle(.3), 0, .4)
for t, v in ((16.98, .30), (17.12, .22), (18.05, .14), (18.25, .10), (18.75, .13), (18.95, .10), (19.45, .12)): add(fx, t, knock(880 + 60 * r.random(), .07), .1, v)  # claws on the nut
add(fx, 20.62, whoosh(.55, 300, 2400), 0, .3); add(fx, 23.3, whoosh(.6, 140, 800), 0, .4)
def hawk():
    """One long falling, rasping scream, far away."""
    n = int(1.5 * SR); t = np.arange(n) / SR; f = 2900 - 1150 * (t / 1.5) ** 1.3 + 260 * np.exp(-t * 14); p = 2 * np.pi * np.cumsum(f) / SR; y = (np.sin(p) + .45 * np.sin(2 * p) + .2 * np.sin(3 * p)) * (.7 + .3 * np.sin(2 * np.pi * 88 * t)) * np.minimum(1, t / .06) * np.clip((1.5 - t) / .7, 0, 1); out = np.zeros(int(2.6 * SR)); out[:n] = y
    for d, a in ((.21, .35), (.43, .22), (.71, .12)): m = int(d * SR); out[m:] += out[:-m] * a
    return out
add(fx, 21.55, hawk(), -.25, .05)
add(fx, 24.85, knock(520), 0, .75); add(fx, 25.0, knock(610), .15, .38); add(fx, 25.1, knock(560), -.1, .18)                 # acorn on the pile
for t in (24.95, 25.2, 25.4): add(fx, t, pat(.06), 0, .2)
add(fx, 25.0, whoosh(1.2, 500, 3000), -.5, .16); add(fx, 25.5, rustle(.5, 1200, 5000), -.3, .22); add(fx, 26.7, whoosh(.45, 200, 1200), 0, .3)   # tail, then the turn to the hole
def bird(kind, k):
    g = np.random.default_rng(k); out = np.zeros(int(1.4 * SR)); t0 = 0
    for i in range(g.integers(3, 6)):
        ln = g.uniform(.07, .15); t = np.arange(int(ln * SR)) / SR; f = kind * g.uniform(.9, 1.1) * (1 + .22 * np.sin(2 * np.pi * t / ln * g.uniform(.6, 1.6) + g.uniform(0, 6)) + .04 * np.sin(2 * np.pi * 46 * t)); y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / ln) ** 1.2
        i0 = int(t0 * SR); out[i0:i0 + len(y)] += y[:len(out) - i0]; t0 += ln + g.uniform(.03, .13)
    for d, a in ((.13, .3), (.29, .18), (.47, .1)): n = int(d * SR); out[n:] += out[:-n] * a
    return out
for t, f, p, v, k in ((.8, 3300, -.7, .10, 1), (2.6, 4100, .6, .08, 2), (4.6, 2700, -.5, .10, 3), (12.9, 3700, .8, .07, 4), (15.7, 3000, -.8, .09, 5), (18.4, 4300, .5, .06, 6), (27.4, 2900, .1, .07, 7), (28.5, 3400, -.2, .05, 8)): add(fx, t, bird(f, k), p, v * .95)
# warm low pad: slow chords under the film, quieter than the effects
CH = [(0, 6.8, (98., 146.8, 196., 246.9)), (6.6, 12.2, (82.4, 123.5, 196., 246.9)), (12.0, 17.2, (65.4, 130.8, 196., 246.9, 329.6)), (17.0, 21.2, (73.4, 146.8, 220., 293.7)), (21.0, 23.8, (82.4, 123.5, 164.8, 233.1)), (23.5, 30, (98., 146.8, 196., 246.9, 392.))]
for a, b, fs in CH:
    n = int((b - a) * SR); t = np.arange(n) / SR; e = np.clip(t / .9, 0, 1) * np.clip((b - a - t) / .7, 0, 1); e = e * e * (3 - 2 * e)
    for c in (0, 1):
        y = sum(np.sin(2 * np.pi * f * (1 + d) * t + c * 1.3 + 3 * d * 1e3) * w / (1 + i * .55) + .16 * np.sin(4 * np.pi * f * (1 + d) * t) / (1 + i) for i, f in enumerate(fs) for d, w in ((-.0016, 1), (.0019, 1), (0, .7))); i0 = int(a * SR); music[i0:i0 + n, c] += (y * e * (.85 + .15 * np.sin(2 * np.pi * .23 * t + c)))[:N - i0]
music *= curve([(0, .6), (6.4, .6), (9, .7), (11.8, .6), (13, .85), (17.5, 1.1), (20.6, 1.), (21.1, .55), (23.5, .5), (24.6, .8), (27, 1.15), (30, 1.)])[:, None] * .017
mix = fx * .9 + music; mix *= (np.clip(tt / .4, 0, 1) * np.clip((30 - tt) / FADE_OUT, 0, 1) ** 1.3)[:, None]
print('effects rms %.4f  music rms %.4f' % (np.sqrt((fx ** 2).mean()), np.sqrt((music ** 2).mean())))
mix = np.tanh(mix * 2.6) / 1.12; mix *= .89 / np.abs(mix).max()
w = wave.open(sys.argv[1], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype('<i2').tobytes()); w.close()
