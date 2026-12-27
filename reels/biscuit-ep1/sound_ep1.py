"""python sound_ep1.py OUT.wav : the street, the crew, paws and music from numpy, plus the two voices."""
import sys, os, wave, subprocess, numpy as np
SR = 44100; LEN = 67.0; N = int(SR * LEN); r = np.random.default_rng(716); tt = np.arange(N) / SR
def band(n, lo, hi, g=r):
    """Noise kept between two pitches."""
    X = np.fft.rfft(g.normal(size=n)); f = np.fft.rfftfreq(n, 1 / SR); w = 1 / (1 + (lo / np.maximum(f, 1)) ** 4) / (1 + (f / hi) ** 4); y = np.fft.irfft(X * w, n); return y / (np.abs(y).max() + 1e-9)
def curve(pts): return np.interp(tt, *zip(*pts))
def slow(sp, k): return np.interp(tt, np.arange(0, 70, sp), np.random.default_rng(k).random(len(np.arange(0, 70, sp))))
fx = np.zeros((N, 2)); music = np.zeros((N, 2))
def add(buf, t, y, pan=0., vol=1.):
    i = int(t * SR); y = y[:max(0, N - i)]
    if i < 0 or len(y) == 0: return
    a = (pan + 1) * np.pi / 4; buf[i:i + len(y), 0] += y * np.cos(a) * vol * 1.2; buf[i:i + len(y), 1] += y * np.sin(a) * vol * 1.2
sys.path.insert(0, '../squirrel'); from config import STEPS_PER_SEC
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

def crunch(ln=.22, hi=2600):
    """A step in dry snow: many small squeaks and cracks under one soft push."""
    n = int(ln * SR); y = .5 * band(n, 180, 900) * np.sin(np.linspace(0, np.pi, n)) ** 1.5
    for _ in range(int(ln * 90)): i = r.integers(0, max(1, n - 700)); m = r.integers(120, 600); y[i:i + m] += band(m, 700, hi) * np.exp(-np.linspace(0, 6, m)) * r.uniform(.2, .8)
    return y * np.minimum(1, np.linspace(0, 10, n)) * np.linspace(1, 0, n) ** .5
def flump(ln=.5, f=70): n = int(ln * SR); t = np.arange(n) / SR; return np.sin(2 * np.pi * f * t * (1 - t * .5)) * np.exp(-t * 14) + 1.1 * band(n, 60, 900) * np.exp(-t * 10)
def fall(ln): n = int(ln * SR); return band(n, 900, 5200) * np.exp(-np.linspace(0, 4.5, n)) * np.minimum(1, np.linspace(0, 12, n))
S = {1: 0., 2: 6., 3: 12., 4: 17., 5: 21.6, 6: 27., 7: 31.4, 8: 36.6, 9: 41., 10: 46.4, 11: 51., 12: 53.6, 13: 57.6, 14: 63.}
sw = lambda ln: np.sin(np.linspace(0, np.pi, int(ln * SR)))
def clink(f, ln=.18, d=30): t = np.arange(int(ln * SR)) / SR; return sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * d * (1 + .4 * i)) for i, (k, a) in enumerate(((1, 1), (2.76, .5), (5.4, .25))))
def scrape(ln, lo=900, hi=5200): return band(int(ln * SR), lo, hi) * sw(ln) ** .8
def motor(a_, b_, rp, vol, pan):
    n = int((b_ - a_) * SR); t = np.arange(n) / SR + a_; ph = 2 * np.pi * np.cumsum(np.interp(t, *zip(*rp))) / SR; e = sum(np.sin(ph * k + k * k) * w for k, w in ((1, .8), (2, 1), (3, .6), (4, .5), (6, .3), (8, .16))) * (1 + .25 * band(n, 5, 60)) + .35 * band(n, 90, 500) + .25 * band(n, 500, 2200); add(fx, a_, e / np.abs(e).max() * np.interp(t, *zip(*vol)), pan, .34)
def boots(t0, t1, per, pan, v):
    k = t0
    while k < t1: add(fx, k, crunch(.24), pan + r.uniform(-.1, .1), v); add(fx, k, flump(.2, 95), pan, v * .5); k += per * r.uniform(.95, 1.05)
# air: muffled in the hole, open on the street, muffled again at night
out = curve([(0, .08), (4.6, .1), (5.8, .7), (12, .7), (57.5, .55), (57.7, .22), (LEN, .16)]); muf = curve([(0, .6), (4.8, .6), (5.9, 0), (57.5, 0), (57.8, .35), (LEN, .3)])
for c in (0, 1): fx[:, c] += band(N, 140, 720) * out * (.4 + .6 * slow(1.7, c + 1)) * .15 + band(N, 1500, 5200) * out * slow(.9, c + 9) ** 2 * .04 + band(N, 30, 190) * muf * (.6 + .5 * slow(1.9, c + 4)) * .22
# 1: leaves, a stretch that ends in a shiver, treasures, out
for t0, v in ((.3, .18), (.7, .24), (1.2, .20), (2.1, .22), (2.6, .26), (3.6, .12), (4.4, .26), (4.75, .24)): add(fx, t0, rustle(.42, 900, 4600), r.uniform(-.3, .3), v)
for k in range(7): add(fx, 1.62 + k * .045, rustle(.06, 1400, 6000), (-1) ** k * .3, .14)
add(fx, 1.0, whoosh(.9, 300, 1500), 0, .10); add(fx, 3.45, knock(900, .1), .3, .22); add(fx, 3.6, clink(3100, .2, 34), .3, .035)
for t0 in (4.9, 5.15, 5.45): add(fx, t0, pat(.08, 120, 800), r.uniform(-.3, .3), .40)
# 2: the truck comes in and stops
motor(5.7, 16.9, [(5.7, 40), (8.4, 36), (10.2, 24), (10.7, 20), (17., 20)], [(5.7, 0), (6.4, .35), (8.6, 1.), (10.3, .55), (11.9, .4), (12.02, .10), (16.4, .06), (16.9, 0)], .2)
n = int(4.2 * SR); add(fx, 6.4, band(n, 700, 3000) * np.interp(np.arange(n) / SR, [0, 1.8, 3.2, 4.2], [0, 1, .4, 0]), .1, .14); add(fx, 10.55, band(int(.5 * SR), 2200, 6500) * np.exp(-np.linspace(0, 7, int(.5 * SR))), .1, .12); add(fx, 11.2, knock(110, .25), .1, .35)
# 3: paws on the fence
sys_cyc = STEPS_PER_SEC / 2. * 1.12
for side, off in ((-1, 0.), (1, .12)):
    for k in range(0, 14):
        t0 = 12. + (k - off) / sys_cyc
        if 12. <= t0 < 16.95: add(fx, t0, pat(.06, 150, 900), side * .3, .5); add(fx, t0, knock(420 + 60 * r.random(), .07), side * .3, .24); add(fx, t0 + .12, crunch(.10), side * .2, .14)
add(fx, 13.6, whoosh(1., 500, 3000), .4, .08)
# 4: the acorn goes in, four pats, and up
add(fx, 17.1, crunch(.4), 0, .30); add(fx, 17.35, rustle(.4, 500, 3000), 0, .26); add(fx, 17.75, knock(700, .1), 0, .24)
for a in (1.15, 1.5, 1.85, 2.2): add(fx, 17. + a - .02, flump(.22, 105), 0, .62); add(fx, 17. + a, crunch(.16, 1800), 0, .42); add(fx, 17. + a - .16, rustle(.14, 600, 3200), 0, .20)
add(fx, 19.5, whoosh(.5, 400, 2400), 0, .14); boots(18.6, 21.6, .56, .3, .13); boots(18.9, 21.6, .6, -.1, .11)
for t0 in (19.7, 20.3, 20.95, 21.4): add(fx, t0, clink(620 + 90 * r.random(), .3, 18), .35, .045)
# 5: wind, nylon, a small fan
n = int(5.4 * SR); t = np.arange(n) / SR; g_ = np.interp(t, [0, 1.2, 1.8, 2.3, 2.9, 3.5, 4.3, 5.4], [.25, .3, .8, .7, .3, .35, 1, .85]); add(fx, 21.6, band(n, 200, 1500) * g_ * np.clip(t / .1, 0, 1), 0, .34); add(fx, 21.6, band(n, 1200, 5200) * g_ ** 2 * (.4 + .6 * np.abs(np.sin(2 * np.pi * 7.3 * t + 2 * np.sin(5 * t)))), 0, .15); add(fx, 21.6, (np.sin(2 * np.pi * 118 * t) + .5 * np.sin(2 * np.pi * 236 * t) + .5 * band(n, 300, 900)) * .5 * np.clip((5.4 - t) / .1, 0, 1), -.3, .05)
for t0 in (22.9, 25.3, 25.6): add(fx, t0, whoosh(.35, 200, 900), .2, .24); add(fx, t0 + .05, crunch(.25), .3, .24)
boots(21.9, 26.6, .5, .1, .08); [add(fx, t0, clink(590 + 60 * r.random(), .3, 18), .2, .035) for t0 in (22.2, 23.1, 24.4, 25.2)]
# 6: a creaking hook and a lot of seed
def creak(f, ln=.5): n = int(ln * SR); t = np.arange(n) / SR; q = f * (1 + .10 * np.sin(2 * np.pi * 1.4 * t)); return np.sign(np.sin(2 * np.pi * np.cumsum(q / 9) / SR)) * np.sin(2 * np.pi * np.cumsum(q) / SR) * sw(ln) ** 2 * (.6 + .4 * band(n, 10, 80))
for t0, f in ((27.3, 720), (28.5, 640), (29.7, 700), (30.7, 630)): add(fx, t0, creak(f), -.1, .035)
def seeds(ln, v):
    y = np.zeros(int(ln * SR))
    for _ in range(int(ln * 70)): i = r.integers(0, len(y) - 500); y[i:i + 400] += knock(r.uniform(1500, 3200), .4)[:400] * r.uniform(.1, .6)
    return y * v
for t0, ln in ((27.9, .45), (28.55, .3), (29.25, .35), (30.15, .3)): add(fx, t0, seeds(ln, 1.), .05, .22)
# 7: slippers, a peanut on boards
for t0 in (31.5, 32.0): add(fx, t0, pat(.12, 60, 500), 0, .22)
add(fx, 31.8, rustle(.5, 600, 2600), 0, .09); add(fx, 32.82, knock(560, .09), 0, .40); add(fx, 32.93, knock(610, .07), 0, .20); add(fx, 33.3, rustle(.5, 600, 2600), 0, .08)
# 8: the peanut
for t0, v in ((36.75, .3), (37.05, .4), (37.5, .16), (38.4, .22), (38.62, .16), (39.75, .3), (39.86, .24), (39.97, .26), (40.08, .2)): add(fx, t0, knock(720 + 160 * r.random(), .06), r.uniform(-.2, .2), v); add(fx, t0, rustle(.08, 2000, 7000), 0, v * .35)
# 9: a string of glass bulbs coming off the bark, then the plug
for k in range(20):
    t0 = 41.1 + k * .235 + r.uniform(-.05, .05)
    if t0 < 43.9 or r.random() < .25: add(fx, t0, clink(2500 + 900 * r.random(), .14, 42), -.3 + r.uniform(-.1, .2), .05); add(fx, t0, rustle(.1, 1200, 5000), -.3, .14)
add(fx, 44.98, knock(210, .12), .1, .75); add(fx, 44.98, clink(1300, .08, 70), .1, .10)
# 10: clips on the gutter, ladders, coil
for t0 in np.arange(46.55, 51., .37): add(fx, t0 + r.uniform(-.06, .06), knock(1700 + 500 * r.random(), .05), r.uniform(-.1, .5), .22); add(fx, t0 + .08, clink(2700 + 700 * r.random(), .12, 45), r.uniform(-.1, .5), .035)
for t0 in (47.6, 49.4): add(fx, t0, clink(520, .35, 14), .3, .05)
for t0 in np.arange(46.6, 51., 1.16): add(fx, t0, rustle(.25, 900, 4200), .5, .10)
# 11: one bulb, very quietly
add(fx, 51.12, crunch(.2), 0, .22); add(fx, 51.3, clink(3000, .3, 22), 0, .11); add(fx, 51.75, clink(3300, .25, 26), 0, .06); add(fx, 52.95, rustle(.35, 700, 3000), 0, .22)
# 12: a very long sigh
n = int(2.4 * SR); t = np.arange(n) / SR; add(fx, 53.6, (band(n, 500, 3800) * .8 + band(n, 120, 500) * .7) * np.interp(t, [0, .15, .9, 2., 2.4], [0, 1, .8, .2, 0]), -.05, .34); add(fx, 53.65, np.sin(2 * np.pi * np.cumsum(np.interp(t, [0, 2.2], [310, 92]) * (1 + .03 * np.sin(2 * np.pi * 17 * t))) / SR) * np.interp(t, [0, .1, 1., 2.], [0, .5, .3, 0]), -.05, .10); add(fx, 55.2, flump(.6, 60), 0, .5)
for t0 in (54.9, 55.7, 56.5, 57.2): add(fx, t0, scrape(.4, 900, 4500), -.4, .10)
# 13: a switch across the street, his paws, snow
add(fx, 58.75, knock(1300, .06), -.1, .14); add(fx, 59.1, rustle(.5, 900, 3800), .1, .14); add(fx, 60.1, clink(3000, .3, 24), 0, .06); add(fx, 61.7, rustle(.6, 700, 3000), 0, .16); add(fx, 62.4, rustle(.5, 600, 2600), 0, .10)
for t0, f, p, v, k in ((.5, 3300, -.4, .025, 1), (6.3, 4100, .6, .06, 2), (8.9, 3300, -.7, .05, 3), (13.2, 3700, .7, .06, 4), (20.6, 2900, -.6, .05, 5), (28.1, 4300, .5, .05, 6), (35.9, 3500, -.6, .05, 7), (43.2, 3000, .6, .05, 8), (49.9, 4000, -.5, .05, 9)): add(fx, t0, bird(f, k), p, v)
# music: plucked strings over soft chords, a walking tune in G that stops for the bulb
G_, C_, D_, Em, Am = (98., 146.8, 196., 246.9), (65.4, 130.8, 196., 261.6, 329.6), (73.4, 146.8, 220., 293.7), (82.4, 123.5, 164.8, 196.), (110., 164.8, 220., 261.6)
CH = [(0, 3.2, G_), (3., 6.2, C_), (5.8, 9.2, G_), (9., 12.2, D_), (11.8, 14.4, C_), (14.2, 17.2, G_), (16.8, 19.4, Em), (19.2, 21.8, D_), (21.4, 24.2, C_), (24., 27.2, D_), (26.8, 29.2, Em), (29., 31.6, C_), (31.2, 34., G_), (33.8, 36.8, C_), (36.4, 39., Em), (38.8, 41.2, D_), (40.8, 43.2, G_), (43., 45.1, C_), (45.2, 46.6, Am), (46.2, 48.8, Em), (48.6, 51.1, D_), (53.4, 55.4, C_), (55.2, 57.8, D_), (57.4, 60.4, Em), (60.2, 63.2, C_), (62.8, LEN, (98., 146.8, 196., 246.9, 392.))]
for a, b, fs in CH:
    n = int((b - a) * SR); t = np.arange(n) / SR; e = np.clip(t / .5, 0, 1) * np.clip((b - a - t) / .6, 0, 1); e = e * e * (3 - 2 * e)
    for c in (0, 1): y = sum(np.sin(2 * np.pi * f * (1 + d) * t + c * 1.3 + 3 * d * 1e3) * w / (1 + i * .55) + .16 * np.sin(4 * np.pi * f * (1 + d) * t) / (1 + i) for i, f in enumerate(fs) for d, w in ((-.0016, 1), (.0019, 1), (0, .7))); i0 = int(a * SR); q = min(n, N - i0); music[i0:i0 + q, c] += (y * e)[:q] * .8
pl = lambda f, ln=1.2, d=4.: np.exp(-np.arange(int(ln * SR)) / SR * d) * (np.sin(2 * np.pi * f * np.arange(int(ln * SR)) / SR) + .35 * np.sin(4 * np.pi * f * np.arange(int(ln * SR)) / SR) * np.exp(-np.arange(int(ln * SR)) / SR * 6))
def chord(t): return [c for c in CH if c[0] <= t + .21][-1][2]
B = .3; k = 0
for t0 in np.arange(5.9, 50.8, B):                       # oom-pah: a low note, then two light ones
    f = chord(t0); j = k % 4; k += 1
    if 44.95 < t0 < 46.3: continue
    if j == 0: add(music, t0, pl(f[0] * 2 if f[0] < 80 else f[0], .7, 7.), -.2, 2.6)
    elif j == 2: [add(music, t0, pl(q, .5, 9.), .25, .9) for q in f[-2:]]
    elif j == 3 and 12 < t0 < 17: add(music, t0, pl(f[-1] * 2, .4, 9.), .3, .9)
TUNE = [(0, 493.9), (2, 587.3), (3, 659.3), (4, 587.3), (6, 493.9), (8, 440.), (10, 392.), (12, 440.), (14, 493.9)]
for s0 in (5.9, 11.9, 26.9, 31.4, 46.4):
    for j, f in TUNE: t0 = s0 + j * B; (44.9 < t0 < 46.3 or t0 > 50.8) or add(music, t0, pl(f if min(abs(f / q * 2 ** o - 1) for q in chord(t0) for o in (-2, -1, 0, 1)) < .03 or j % 4 else chord(t0)[-1] * 2, 1.2, 3.8), .1, 1.7)
for t0, f in ((.9, 392.), (3., 493.9), (4.6, 587.3), (36.8, 392.), (38.4, 493.9), (39.4, 587.3), (41.2, 784.), (41.8, 987.8), (42.4, 784.), (43., 659.3), (43.6, 784.), (44.2, 1046.5), (55.4, 523.3), (56., 587.3), (56.6, 659.3), (57.2, 587.3), (58.8, 659.3), (59.8, 493.9), (60.6, 523.3), (61.6, 659.3), (62.2, 784.)): add(music, t0, pl(f, 1.8, 2.4), .15, 1.8)
for i, f in enumerate((392., 493.9, 587.3, 784.)): add(music, 63.05 + i * .13, pl(f, 2.8, 2.), -.3 + .2 * i, 1.9)
music *= curve([(0, .5), (5.5, .6), (6., 1.1), (12, 1.2), (17, 1.), (21.6, 1.), (31.2, 1.05), (36.6, .9), (41, 1.2), (44.9, 1.2), (45.05, .35), (46.3, .8), (50.7, 1.), (51., .0), (53.4, 0.), (53.8, .9), (57.4, .9), (58, 1.), (63, 1.4), (LEN, 1.1)])[:, None] * .026
# voices: cut from the recordings, laid on the picture
from lines import LINES
RAW = {n: np.frombuffer(subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', f'voice/{n}.mp3', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32) for n in ('squirrel', 'rose')}; vo = np.zeros(N)
for a, b, at, _, who in LINES:
    y = RAW[who][int(max(0, a - .06) * SR):int((b + .16) * SR)].copy(); m = int(.02 * SR); y[:m] *= np.linspace(0, 1, m); m = int(.08 * SR); y[-m:] *= np.linspace(1, 0, m); y *= .16 / np.sqrt((y[np.abs(y) > .012] ** 2).mean()) * (.72 if who == 'rose' else .85 if b - a < 1 else 1.)
    if who == 'rose': n_ = int(.031 * SR); y = np.r_[y, np.zeros(n_ * 3)]; y[n_:] += .22 * y[:-n_]; y[n_ * 2:] += .10 * y[:-n_ * 2]                       # she is a few steps away, under a porch roof
    i = int((at - .06) * SR); y = y[:N - i]; vo[i:i + len(y)] += y
m = int(.12 * SR); duck = np.convolve(np.abs(vo) > .015, np.ones(m) / m, 'same').clip(0, 1); m = int(.2 * SR); duck = np.convolve(duck, np.ones(m) / m, 'same')
bed = (fx * .75 + music) * (1 - .62 * np.clip(duck * 1.5, 0, 1))[:, None]; mix = bed + vo[:, None]; mix *= (np.clip(tt / .15, 0, 1) * np.clip((LEN - tt) / .9, 0, 1))[:, None]; mix = np.tanh(mix * 1.7) / 1.05; mix *= .89 / np.abs(mix).max()
w = wave.open(sys.argv[1], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype('<i2').tobytes()); w.close()
rms = lambda x: np.sqrt((x ** 2).mean())
for a, b, at, x, who in LINES: s_, e_ = int(at * SR), int((at + b - a) * SR); print('%5.1f-%5.1f %-52s voice %.3f bed %.3f' % (at, at + b - a, x, rms(vo[s_:e_]), rms(bed[s_:e_])))
print('fx / music per shot', [(k, round(rms(fx[int(S[k] * SR):int(S[k + 1] * SR)]) * .75, 3), round(rms(music[int(S[k] * SR):int(S[k + 1] * SR)]), 3)) for k in range(1, 14)])
