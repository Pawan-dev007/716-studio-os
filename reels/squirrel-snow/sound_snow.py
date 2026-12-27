"""python sound_snow.py OUT.wav : wind, snow, plow truck, shovels, paws, music from numpy, plus the squirrel's voice (voice/squirrel.mp3)."""
import sys, os, wave, subprocess, numpy as np
SR = 44100; LEN = 60.8; N = int(SR * LEN); r = np.random.default_rng(716); tt = np.arange(N) / SR
def band(n, lo, hi, g=r):
    """Noise kept between two pitches."""
    X = np.fft.rfft(g.normal(size=n)); f = np.fft.rfftfreq(n, 1 / SR); w = 1 / (1 + (lo / np.maximum(f, 1)) ** 4) / (1 + (f / hi) ** 4); y = np.fft.irfft(X * w, n); return y / (np.abs(y).max() + 1e-9)
def curve(pts): return np.interp(tt, *zip(*pts))
def slow(sp, k): return np.interp(tt, np.arange(0, 66, sp), np.random.default_rng(k).random(len(np.arange(0, 66, sp))))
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
S = {1: 0., 2: 5.4, 3: 10., 4: 11.4, 5: 13.8, 6: 16.6, 7: 23., 8: 29.4, 9: 33.4, 10: 35.2, 11: 42., 12: 46.4, 13: 49., 14: 52.6, 15: 57.}
# wind: muffled in the hole, open after the burst, gone under the snow
out = curve([(0, 0), (2.93, 0), (3.02, 1), (11.38, .9), (11.42, 0), (13.98, 0), (14.05, .9), (29.4, .7), (41.8, .45), (42.2, .3), (56.8, .3), (57.2, .12), (LEN, .1)]); muf = curve([(0, .7), (2.9, .8), (3.0, 0), (11.38, 0), (11.45, .55), (13.9, .5), (14.0, 0), (LEN, 0)])
for c in (0, 1): fx[:, c] += band(N, 140, 720) * out * (.5 + .7 * slow(1.7, c + 1)) * .24 + band(N, 1500, 5200) * out * slow(.9, c + 9) ** 2 * .07 + band(N, 30, 190) * muf * (.6 + .5 * slow(1.9, c + 4)) * .30
# 1: a stretch, two pushes, the burst
for t0 in (.35, .75): add(fx, t0, rustle(.4, 900, 4200), -.1, .20)
for t0, v in ((1.45, .8), (2.2, 1.)): add(fx, t0 - .02, flump(.35, 88), 0, .62 * v); add(fx, t0, crunch(.3, 1900), 0, .45 * v); add(fx, t0 + .12, fall(.35), .1, .10)
add(fx, 2.93, flump(.6, 66), 0, 1.); add(fx, 2.94, crunch(.5), 0, .9); add(fx, 2.98, whoosh(.9, 400, 5200), 0, .34); add(fx, 3.1, fall(1.3), .1, .24)
for t0 in (3.5, 3.85, 4.2): add(fx, t0, crunch(.14), r.uniform(-.3, .3), .20)
# 2: the wiggle
for k in range(7): add(fx, 5.4 + 3.25 + k * .155, crunch(.10), (-1) ** k * .3, .16)
# 3-4: the leap, then nothing but blue
add(fx, 10.18, crunch(.2), 0, .45); add(fx, 10.2, whoosh(1.25, 250, 2600) * np.linspace(.3, 1.3, int(1.25 * SR)), 0, .62); add(fx, 11.36, flump(.9, 52), 0, 1.25); add(fx, 11.38, crunch(.4, 1500), 0, .6)
for k, t0 in enumerate((12.2, 12.85, 13.3)): add(fx, t0, fall(.5) * .5 + knock(1400 + 300 * k, .5) * .10, r.uniform(-.6, .6), .06)
for t0 in (12.15, 13.0): add(fx, t0, knock(48, .3), 0, .20); add(fx, t0 + .2, knock(44, .3), 0, .15)     # its own heart
# 5: out again, a shake
add(fx, 13.96, flump(.4, 90), 0, .7); add(fx, 13.97, crunch(.5), 0, .85); add(fx, 14.1, fall(1.), 0, .30)
for k in range(8): add(fx, 14.75 + k * .068, rustle(.07, 1200, 6000), (-1) ** k * .4, .28)
# 6: hop, sink, hop, sink
for a_, b_ in ((.30, .95), (1.45, 2.12), (2.65, 3.35)): add(fx, S[6] + a_ - .04, crunch(.2), 0, .5); add(fx, S[6] + a_, whoosh(.5, 300, 2200), 0, .16); add(fx, S[6] + b_ - .03, flump(.4, 78), 0, .7); add(fx, S[6] + b_, crunch(.4), 0, .75); add(fx, S[6] + b_ + .1, fall(.6), 0, .14)
for k in range(5): t0 = S[6] + 3.6 + k * .42; add(fx, t0, band(int(.2 * SR), 700, 3200) * np.sin(np.linspace(0, np.pi, int(.2 * SR))), 0, .05 * (1 - k * .12))
add(fx, S[6] + 4.3, crunch(.6), -.2, .28)
# 7: one shovel of snow
def scrape(ln, lo=900, hi=5200): n = int(ln * SR); return band(n, lo, hi) * np.sin(np.linspace(0, np.pi, n)) ** .8 * (.7 + .3 * np.sin(np.linspace(0, 200 * ln, n)))
add(fx, 23.1, scrape(.45, 500, 3200), .15, .26); add(fx, 23.12, crunch(.4), .15, .30); add(fx, 24.85, flump(.35, 95), .35, .30); add(fx, 24.95, fall(.6), .35, .14); add(fx, 25.4, crunch(.3), .1, .25); add(fx, 25.62, knock(150, .2), .1, .16)
n = int(1.1 * SR); add(fx, 26.7, band(n, 300, 1500) * np.sin(np.linspace(0, np.pi, n)) ** 2, .1, .10)                      # a long breath
# 8-10: diesel, plow on asphalt
a_, b_ = 28.6, 42.2; n = int((b_ - a_) * SR); t = np.arange(n) / SR + a_; rpm = np.interp(t, [28.6, 30, 32, 33.4, 35.2, 38, 40.5, 42.2], [30, 38, 33, 39, 37, 41, 33, 28]); ph = 2 * np.pi * np.cumsum(rpm) / SR; eng = sum(np.sin(ph * k + k * k) * w for k, w in ((1, .8), (2, 1), (3, .6), (4, .5), (6, .3), (8, .16))) * (1 + .25 * band(n, 5, 60)) + .35 * band(n, 90, 500); eng = eng / np.abs(eng).max() * np.interp(t, [28.6, 29.6, 31.5, 33.3, 33.5, 35.1, 35.3, 37.8, 39.4, 41.8, 42.2], [0, .22, .7, 1, .55, .5, .9, .8, .42, .30, 0]); add(fx, a_, eng, .3, .40)
grd = (band(n, 700, 3600) * .8 + band(n, 90, 380) * .8) * (.75 + .25 * np.interp(t, np.arange(28, 43, .05), np.random.default_rng(5).random(300))) * np.interp(t, [28.6, 30.6, 31.4, 33.3, 33.5, 35.1, 35.3, 37.8, 39.4, 41.8, 42.2], [0, 0, .6, 1, .45, .4, .95, .75, .35, .25, 0]); add(fx, a_, grd, .35, .30); add(fx, 30.75, knock(74, .5), .35, .75); add(fx, 30.76, scrape(.25, 1500, 6000), .35, .20)
for t0 in (29.55, 29.7, 30.9): add(fx, t0, fall(.5), r.uniform(-.5, .5), .14); add(fx, t0 + .1, flump(.25, 110), r.uniform(-.5, .5), .16)
for k in range(15): add(fx, 33.42 + k * .118, rustle(.09, 1400, 6500), (-1) ** k * .35, .55); add(fx, 33.42 + k * .118, knock(240 + 60 * r.random(), .05), (-1) ** k * .35, .20)
for per, ph_, pan in ((2.3, .15, .15), (2.6, .55, -.4)):
    for k in range(-1, 5):
        t0 = 35.2 + (k + 0. - ph_) * per
        if t0 > 37.4 and t0 < 41.4: add(fx, t0, scrape(.42, 700, 4200), pan, .24); add(fx, t0 + .05, crunch(.3), pan, .18)
        if 37.6 < t0 + .62 * per < 41.8: add(fx, t0 + .66 * per, flump(.3, 100), pan, .22)
# 11: paws on a hard road, quick and light
sys_cyc = STEPS_PER_SEC / 2. * 1.05
for side, off in ((-1, 0.), (1, .12)):
    for k in range(0, 12):
        t0 = 42. + (k - off) / sys_cyc
        if 42. <= t0 < 46.3: add(fx, t0, pat(.06, 150, 900), side * .35, .55); add(fx, t0, knock(1500 + 200 * r.random(), .03), side * .35, .10); add(fx, t0 + .12, pat(.05, 100, 600), side * .2, .25)
add(fx, 43.0, whoosh(.9, 500, 3000), -.4, .10); add(fx, 42.7, scrape(.4, 700, 4000), .5, .14); add(fx, 44.9, scrape(.4, 700, 4000), .6, .07)
# 12: digging, then the acorn
for i in range(8): t0 = 46.4 + .18 + .20 * i; s_ = -1 if i % 2 else 1; add(fx, t0 - .02, crunch(.2, 3600), s_ * .4, .55); add(fx, t0, whoosh(.14, 800, 4200), s_ * .4, .20)
for t0, v in ((48.25, .5), (48.36, .3), (49.25, .16), (49.42, .12), (50.6, .08)): add(fx, t0, knock(880 + 60 * r.random(), .07), .1, v)
# 14: a car leaves, a head pops up, a head goes down
n = int(3.4 * SR); t = np.arange(n) / SR; ph = 2 * np.pi * np.cumsum(np.interp(t, [0, 1.2, 2.2, 3.4], [38, 62, 52, 60])) / SR; car = (sum(np.sin(ph * k + k) / k for k in (1, 2, 3, 4)) * .5 + band(n, 200, 1600) * .8) * np.interp(t, [0, .25, 1.1, 2.4, 3.4], [0, .8, .6, .16, 0]); add(fx, 52.45, car, -.2, .26)
add(fx, 54.3, whoosh(.5, 300, 2600), .2, .20); add(fx, 54.94, flump(.3, 120), 0, .6); add(fx, 54.96, crunch(.4), 0, .6); add(fx, 55.1, fall(.6), 0, .16); add(fx, 56.42, flump(.45, 74), 0, .75); add(fx, 56.45, fall(.8), 0, .20)
for t0, f, p, v, k in ((43.6, 3300, -.7, .07, 1), (45.7, 4100, .6, .05, 2), (50.3, 3700, .7, .08, 4), (51.8, 2900, -.6, .06, 5), (53.6, 4300, .5, .05, 6), (58.9, 3000, -.3, .05, 7)): add(fx, t0, bird(f, k), p, v)
# music: thin and cold, off under the snow, opens with the clean road
CH = [(0, 3.1, (65.4, 130.8, 196.)), (2.9, 5.9, (110., 164.8, 220., 329.6)), (5.5, 10.2, (98., 146.8, 196., 246.9)), (13.9, 17., (110., 164.8, 220., 261.6)), (16.6, 23.4, (87.3, 130.8, 174.6, 220.)), (23., 29.7, (82.4, 123.5, 164.8, 196.)), (29.3, 35.4, (98., 146.8, 196., 293.7)), (35., 39.3, (65.4, 130.8, 196., 246.9)), (39., 42.2, (73.4, 146.8, 220., 293.7)), (41.8, 44.4, (98., 146.8, 246.9, 392.)), (44.1, 46.7, (65.4, 130.8, 196., 329.6)), (46.4, 49.2, (73.4, 146.8, 220.)), (48.9, 52.9, (98., 146.8, 196., 246.9, 392.)), (52.5, 57.3, (65.4, 130.8, 196., 246.9)), (56.8, LEN, (98., 146.8, 196., 246.9, 392.))]
for a, b, fs in CH:
    n = int((b - a) * SR); t = np.arange(n) / SR; e = np.clip(t / .5, 0, 1) * np.clip((b - a - t) / .6, 0, 1); e = e * e * (3 - 2 * e)
    for c in (0, 1): y = sum(np.sin(2 * np.pi * f * (1 + d) * t + c * 1.3 + 3 * d * 1e3) * w / (1 + i * .55) + .16 * np.sin(4 * np.pi * f * (1 + d) * t) / (1 + i) for i, f in enumerate(fs) for d, w in ((-.0016, 1), (.0019, 1), (0, .7))); i0 = int(a * SR); q = min(n, N - i0); music[i0:i0 + q, c] += (y * e)[:q]
pl = lambda f, ln=1.2, d=4.: np.exp(-np.arange(int(ln * SR)) / SR * d) * (np.sin(2 * np.pi * f * np.arange(int(ln * SR)) / SR) + .35 * np.sin(4 * np.pi * f * np.arange(int(ln * SR)) / SR) * np.exp(-np.arange(int(ln * SR)) / SR * 6))
for i, t0 in enumerate(np.arange(42.0, 46.3, .238)): add(music, t0, pl((392., 493.9, 587.3, 784., 587.3, 493.9)[i % 6] if t0 < 44.2 else (329.6, 392., 523.3, 659.3, 523.3, 392.)[i % 6], .8, 6.), (-1) ** i * .4, 1.7)          # the run
for t0, f in ((6.2, 587.3), (7.4, 493.9), (8.75, 784.), (17., 440.), (18.2, 392.), (19.5, 349.2), (23.6, 392.), (25.2, 329.6), (28.9, 246.9), (49.5, 587.3), (49.8, 784.), (52.7, 392.), (55.1, 311.1), (56.5, 196.)): add(music, t0, pl(f, 1.6, 2.6), .15, 1.8)
for i, f in enumerate((392., 493.9, 587.3, 784.)): add(music, 57.05 + i * .13, pl(f, 2.5, 2.2), -.3 + .2 * i, 1.8)
music *= curve([(0, .3), (2.9, .3), (3.2, .9), (10., .9), (11.3, .3), (13.8, .3), (14.2, .7), (29, .7), (33, .7), (37.5, .8), (39.2, 1.1), (42, 1.35), (46.2, 1.3), (46.6, .5), (48.2, .3), (49, 1.2), (52.6, 1.), (54.6, .7), (56.9, 1.3), (LEN, 1.1)])[:, None] * .020
# voice: cut from one take, laid on the picture
raw = np.frombuffer(subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', 'voice/squirrel.mp3', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32); vo = np.zeros(N)
from lines import LINES
for a, b, at, _ in LINES:
    y = raw[int(max(0, a - .06) * SR):int((b + .16) * SR)].copy(); m = int(.02 * SR); y[:m] *= np.linspace(0, 1, m); m = int(.08 * SR); y[-m:] *= np.linspace(1, 0, m); y *= .16 / np.sqrt((y[np.abs(y) > .012] ** 2).mean()) * (.8 if b - a < 1 else 1.); i = int((at - .06) * SR); y = y[:N - i]; vo[i:i + len(y)] += y
m = int(.12 * SR); duck = np.convolve(np.abs(vo) > .015, np.ones(m) / m, 'same').clip(0, 1); m = int(.2 * SR); duck = np.convolve(duck, np.ones(m) / m, 'same')
mix = (fx * .75 + music) * (1 - .62 * np.clip(duck * 1.5, 0, 1))[:, None] + vo[:, None] * 1.0; mix *= (np.clip(tt / .15, 0, 1) * np.clip((LEN - tt) / .9, 0, 1))[:, None]; mix = np.tanh(mix * 1.7) / 1.05; mix *= .89 / np.abs(mix).max()
w = wave.open(sys.argv[1], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype('<i2').tobytes()); w.close()
for a, b, at, x in LINES: s_, e_ = int(at * SR), int((at + b - a) * SR); bed = (mix[s_:e_].mean(1) - 0); print('%5.1f %-42s voice %.3f' % (at, x, np.sqrt((vo[s_:e_] ** 2).mean())), 'bed %.3f' % np.sqrt((((fx * .75 + music) * (1 - .62 * np.clip(duck * 1.5, 0, 1))[:, None])[s_:e_] ** 2).mean()))
