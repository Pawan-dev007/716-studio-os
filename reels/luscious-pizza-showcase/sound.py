"""Original soundtrack, made from scratch with numpy: 120 BPM, first downbeat at 1.0 s, 44 s. python3 sound.py out.wav"""
import sys, wave, numpy as np
SR, DUR, B0, BT = 48000, 44.0, 1.0, 0.5
N = int(SR * DUR); rng = np.random.default_rng(716)
bus = {k: np.zeros((N, 2)) for k in ('drums', 'bass', 'keys', 'lead', 'fx')}
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
tt = lambda d: np.arange(int(SR * d)) / SR
def put(b, t, x, g=1.0, pan=0.0):
    i = int(round(t * SR)); x = x[:max(0, N - i)]
    if i < 0 or not len(x): return
    a = (pan + 1) * np.pi / 4; bus[b][i:i + len(x)] += (g * x)[:, None] * [np.cos(a) * 1.414, np.sin(a) * 1.414]
def filt(x, lo=None, hi=None):
    X = np.fft.rfft(x, axis=0); f = np.fft.rfftfreq(len(x), 1 / SR); h = np.ones_like(f)
    if lo: h *= 1 / np.sqrt(1 + (lo / np.maximum(f, 1)) ** 4)
    if hi: h *= 1 / np.sqrt(1 + (f / hi) ** 4)
    return np.fft.irfft(X * (h[:, None] if x.ndim > 1 else h), len(x), axis=0)
def fade(x, a=.003, r=.01):
    n, m = int(a * SR), int(r * SR); x = x.copy(); x[:n] *= np.linspace(0, 1, n); x[-m:] *= np.linspace(1, 0, m); return x
# instruments
def kick(): t = tt(.32); return fade(np.sin(2 * np.pi * (48 * t + 95 * .032 * (1 - np.exp(-t / .032)))) * np.exp(-t / .11), .001, .05)
def clap():
    t = tt(.26); n = filt(rng.standard_normal(len(t)), 900, 5200)
    e = sum(np.where(t >= d, np.exp(-np.maximum(t - d, 0) / .007), 0) for d in (0, .011, .022)) * .6 + np.where(t >= .03, np.exp(-np.maximum(t - .03, 0) / .06), 0)
    return fade(n * e, .001, .03)
def hat(o=False): t = tt(.22 if o else .06); return fade(filt(rng.standard_normal(len(t)), 7500) * np.exp(-t / (.07 if o else .015)), .001, .01)
def shaker(): t = tt(.09); return fade(filt(rng.standard_normal(len(t)), 4500, 11000) * np.sin(np.pi * t / .09) ** 2)
def bass(m, d):
    t = tt(d + .05); f = hz(m); br = 1 + 5 * np.exp(-t / .06)
    x = sum(np.sin(2 * np.pi * f * k * t) / k * np.minimum(1, np.exp(-(k - br) * .7)) for k in range(1, 12))
    return fade(np.tanh(1.3 * x) * np.exp(-t / .55) * np.where(t < d, 1, np.exp(-(t - d) / .015)), .003, .02)
def ep(m, d, v=1.):
    t = tt(d + .5); f = hz(m); ix = 1.5 * v * np.exp(-t / .22)
    x = np.sin(2 * np.pi * f * t + ix * np.sin(2 * np.pi * f * t)) + .16 * np.sin(2 * np.pi * f * 7 * t) * np.exp(-t / .035)
    return fade(x * np.exp(-t / .9) * np.where(t < d, 1, np.exp(-(t - d) / .07)), .002, .05)
def marimba(m):
    t = tt(.7); f = hz(m); return fade(np.sin(2 * np.pi * f * t) * np.exp(-t / .2) + .35 * np.sin(2 * np.pi * f * 3.93 * t) * np.exp(-t / .045) + .1 * np.sin(2 * np.pi * f * 9.2 * t) * np.exp(-t / .015), .001, .05)
def whistle(m, d):
    t = tt(d + .08); f = hz(m) * (1 + .006 * np.sin(2 * np.pi * 5.6 * t) * np.clip((t - .12) / .15, 0, 1)) * (1 - .03 * np.exp(-t / .02))
    x = np.sin(2 * np.pi * np.cumsum(f) / SR); x += .07 * filt(rng.standard_normal(len(t)), 1800, 5000)
    return fade(x * np.where(t < d, 1, np.exp(-(t - d) / .025)), .02, .03)
# harmony: Dm9 G13 Cmaj9 A7, one bar each
CH = [([53, 57, 60, 64], 38), ([53, 57, 59, 64], 43), ([52, 55, 59, 62], 36), ([49, 55, 59, 64], 45)]
def level(bar):   # which layers play, by bar (bar 0 starts at 1.0 s)
    if bar < 2: return 'k m b e'
    if bar < 3: return 'k m b e h'
    if bar < 5: return 'm e s'                      # the story inks in: drums step back
    if bar < 10: return 'k c m b e h s l'           # menu
    if bar < 12: return 'k b e s h'                 # box: room for the taps
    if bar < 16: return 'k c m b e h s l'           # courier, shop front
    if bar < 19: return 'k b e s m'                 # order
    if bar < 21: return 'k c m b e h s l'           # list ready, footer
    return ''
RIFF = [(0, 0), (.75, 2), (1.5, 1), (2, 3), (2.75, 2), (3.5, 1)]
MEL = [[(0, 81, .7), (1, 79, .3), (1.5, 77, .4), (2.5, 76, .3), (3, 77, .7)], [(0, 76, .9), (1.5, 74, .3), (2, 71, .7), (3, 74, .7)],
       [(0, 76, .4), (.5, 79, .4), (1.5, 83, .8), (3, 81, .3), (3.5, 79, .3)], [(0, 81, 1.3), (2, 76, .3), (2.5, 73, .3), (3, 76, .7)]]
for bar in range(21):
    L = level(bar).split(); T = B0 + bar * 4 * BT; notes, root = CH[bar % 4]; sw = lambda q: T + q * BT + (.03 if (q * 4) % 2 == 1 else 0)
    if 'k' in L: [put('drums', sw(q), kick(), .95) for q in (0, 1, 2, 3)]; bar % 4 == 3 and put('drums', sw(3.5), kick(), .6)
    if 'c' in L: [put('drums', sw(q), clap(), .5) for q in (1, 3)]
    if 'h' in L: [put('drums', sw(q), hat(q % 1 == .5), .2 if q % 1 == .5 else .11, .25) for q in np.arange(0, 4, .5)]
    if 's' in L: [put('drums', sw(q), shaker(), .13 if q % .5 else .07, -.35) for q in np.arange(0, 4, .25)]
    if 'b' in L:
        up = CH[(bar + 1) % 4][1]
        for q, n, d in [(0, root, .32), (.75, root + 12, .1), (1.5, root, .2), (2, root + 7 if root < 43 else root - 5, .22), (2.75, root + 12, .1), (3, root, .2), (3.5, up - 1, .2)]: put('bass', sw(q), bass(n, d), .5)
    if 'e' in L:
        for q, d in ([(0, 1.7)] if 'k' not in L else [(.5, .16), (1.5, .3), (2.5, .16), (3.25, .2)]):
            for j, n in enumerate(notes): put('keys', sw(q) + j * .004, ep(n + 12, d), .115, (j - 1.5) * .3)
    if 'm' in L: [put('keys', sw(q), marimba(notes[i] + 24), .17, .3 if i % 2 else -.3) for q, i in RIFF]
    if 'l' in L: [put('lead', sw(q), whistle(n, d * BT), .17, .08) for q, n, d in MEL[bar % 4]]
# pick-up before the first bar, and the last chord
for k, n in enumerate((69, 72, 76)): put('keys', .25 + k * .25, marimba(n + 12), .2, k * .3 - .3)
T = B0 + 21 * 4 * BT                                   # 43.0 s
put('drums', T, kick(), 1); put('drums', T, clap(), .5); put('bass', T, bass(36, .6), .6)
for j, n in enumerate((60, 64, 67, 71, 74)): put('keys', T + j * .012, ep(n, .8), .17, (j - 2) * .25)
# effects on the picture's own beats
def whoosh(d, a=300, b=5000, up=.6):
    t = tt(d); n = rng.standard_normal(len(t)); X = filt(n, a, 1400), filt(n, 1200, b); p = t / d
    return fade((X[0] * (1 - p) + X[1] * p) * np.where(p < up, (p / up) ** 2, ((1 - p) / (1 - up)) ** 1.6), .01, .03)
def pop(m): t = tt(.16); f = hz(m) * (1 + .5 * np.exp(-t / .012)); return fade(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / .04), .001, .02) + fade(filt(rng.standard_normal(len(t)), 2500, 9000) * np.exp(-t / .004), .0005, .02) * .4
def key(): t = tt(.05); return fade(filt(rng.standard_normal(len(t)), 1600, 6500) * np.exp(-t / .006), .0005, .01)
def bell(d=.9): t = tt(d); return fade(sum(a * np.sin(2 * np.pi * f * t) for f, a in ((1318, 1), (1661, .8), (2640, .4), (3960, .2))) * np.exp(-t / .35) * (.6 + .4 * np.sign(np.sin(2 * np.pi * 21 * t))), .002, .05)
def boing(): t = tt(1.1); f = 150 + 120 * np.exp(-t / .3) * np.sin(2 * np.pi * 5.2 * t + 1.2); return fade(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / .32), .004, .1)
put('fx', .85, whoosh(.95), .5); put('fx', 43.15, whoosh(.75), .35)
for a, d, g in ((4.4, 1.9, .16), (11.2, 1.9, .14), (16.0, 1.7, .16), (18.9, 1.3, .16), (25.0, 1.8, .2), (30.9, 1.5, .16), (33.9, 1.4, .18), (40.8, 1.5, .2)): put('fx', a, whoosh(d, up=.5), g, -.2)
for t, m in ((14, 81), (15, 76), (21, 81), (22, 84), (23, 88), (35.8, 76), (36.8, 79)): put('fx', t, pop(m), .42)
for t0, n, c in ((35.98, 6, 11), (36.98, 4, 9)): [put('fx', t0 + k / c, key(), .5, .1) for k in range(n)]
put('fx', 38.5, pop(88), .5); put('fx', 38.62, bell(), .11); put('fx', 39.0, bell(.7), .09); put('fx', 42.25, boing(), .22)
# mix: the kick ducks the rest a little, a short room, then level
duck = np.ones(N)
for bar in range(21):
    if 'k' in level(bar).split():
        for q in range(4): i = int((B0 + (bar * 4 + q) * BT) * SR); m = min(N - i, int(.22 * SR)); duck[i:i + m] = np.minimum(duck[i:i + m], .55 + .45 * np.linspace(0, 1, m) ** .7)
for k in ('bass', 'keys', 'lead'): bus[k] *= duck[:, None]
ir = rng.standard_normal((int(.9 * SR), 2)) * np.exp(-tt(.9) / .2)[:, None]; ir = filt(ir, 350, 5500); ir /= np.sqrt((ir ** 2).sum(0))
send = bus['keys'] * .5 + bus['lead'] * .8 + bus['fx'] * .3 + bus['drums'] * .08; M = N + len(ir)
wet = np.fft.irfft(np.fft.rfft(send, M, axis=0) * np.fft.rfft(ir, M, axis=0), M, axis=0)[:N]
G = dict(drums=.72, bass=.72, keys=1.5, lead=1.45, fx=1.35)
mix = sum(bus[k] * G[k] for k in bus) + wet * .5; mix = filt(mix, 32); mix = np.tanh(mix / np.abs(mix).max() * 1.25); mix *= .89 / np.abs(mix).max()
mix[-int(.35 * SR):] *= np.linspace(1, 0, int(.35 * SR))[:, None]
with wave.open(sys.argv[1], 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype('<i2').tobytes())
r = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9); print({k: round(r(v), 1) for k, v in bus.items()})
