"""Original soundtrack, made from scratch with numpy: 120 BPM, first downbeat at 1.0 s, 44 s. python3 sound.py out.wav"""
import sys, wave, numpy as np
SR, DUR, B0, BT = 48000, 44.0, 1.0, 0.5
N = int(SR * DUR); rng = np.random.default_rng(716576)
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
def pluck(m, d=.9):   # Karplus-Strong string
    n = int(SR * d); p = int(round(SR / hz(m))); buf = filt(rng.uniform(-1, 1, p), 80, 5200); out = np.empty(n)
    for k in range(0, n, p):
        e = min(p, n - k); out[k:k + e] = buf[:e]; buf = .994 * (.52 * buf + .48 * np.roll(buf, 1))
    return fade(out / (np.abs(out).max() + 1e-9), .001, .08)
def kalimba(m):
    t = tt(1.1); f = hz(m); return fade(np.sin(2 * np.pi * f * t) * np.exp(-t / .38) + .22 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t / .03) + .12 * np.sin(2 * np.pi * f * 2.01 * t) * np.exp(-t / .16), .001, .08)
def brush(): t = tt(.3); return fade(filt(rng.standard_normal(len(t)), 1400, 7000) * (np.exp(-t / .012) + .35 * np.sin(np.pi * np.minimum(1, t / .22)) ** 2 * np.exp(-t / .12)), .001, .05)
def rustle(d):   # leaves: many tiny grains that swell and die away
    n = int(SR * d); x = np.zeros(n + SR)
    for _ in range(int(150 * d)):
        i = int(np.clip(rng.normal(.5, .19), 0, .98) * n); g = tt(rng.uniform(.01, .035)); x[i:i + len(g)] += rng.standard_normal(len(g)) * np.sin(np.pi * g / g[-1]) ** 2 * rng.uniform(.3, 1)
    return fade(filt(x[:n], 2200, 9000), .02, .05)
def bird(notes):   # a short chirp: quick glides
    out = [];
    for f0, f1, d in notes: t = tt(d); f = f0 + (f1 - f0) * (t / d) ** .7; out += [np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / d) ** 1.5, np.zeros(int(.025 * SR))]
    return np.concatenate(out)
def knock(f=820): t = tt(.12); return fade(np.sin(2 * np.pi * f * t) * np.exp(-t / .014) + .5 * np.sin(2 * np.pi * f * 1.53 * t) * np.exp(-t / .008) + .25 * filt(rng.standard_normal(len(t)), 1200, 6000) * np.exp(-t / .003), .0005, .02)
# harmony, one bar each: a ukulele in F
CH = [([60, 65, 69, 72], 41), ([60, 64, 69, 72], 45), ([62, 65, 70, 74], 46), ([60, 64, 67, 72], 36)]
def level(bar):   # which layers play, by bar (bar 0 starts at 1.0 s)
    if bar < 2: return 'k u b s'                    # hero
    if bar < 4: return 'u e b s'                    # your yard: drums step back
    if bar < 7: return 'k c u b h s m l'            # cards sliding
    if bar < 10: return 'k c u b s m'               # four steps
    if bar < 13: return 'k c u b e h s l'           # seasons
    if bar < 15: return 'k c u b h s m l'           # gallery
    if bar < 17: return 'k c u b s'                 # counters
    if bar < 20: return 'u e s b'                   # typing: room for the keys
    if bar < 21: return 'k c u b h s m l'           # last call
    return ''
STRUM = [(0, 1, .36), (1, 1, .3), (1.5, -1, .2), (2.5, -1, .22), (3, 1, .3), (3.5, -1, .2)]   # down, down-up, up, down-up
RIFF = [(0, 0), (.5, 2), (1.5, 3), (2, 2), (3, 1), (3.5, 2)]
MEL = [[(0, 81), (1, 84), (1.5, 81), (2, 79), (3, 77)], [(0, 76), (.5, 79), (1.5, 81), (3, 84)], [(0, 86), (1, 84), (1.5, 81), (2.5, 82), (3.5, 81)], [(0, 79), (1.5, 76), (2, 79), (3, 84)]]
for bar in range(21):
    L = level(bar).split(); T = B0 + bar * 4 * BT; notes, root = CH[bar % 4]; sw = lambda q: T + q * BT + (.03 if (q * 4) % 2 == 1 else 0)
    if 'k' in L: [put('drums', sw(q), kick(), g) for q, g in ((0, .95), (2, .85), (2.5, .4))]
    if 'c' in L: [put('drums', sw(q), clap(), .34) for q in (1, 3)]
    if 'h' in L: [put('drums', sw(q), hat(q == 3.5), .16 if q % 1 == .5 else .09, .25) for q in np.arange(0, 4, .5)]
    if 's' in L: [put('drums', sw(q), shaker(), .13 if q % .5 else .07, -.35) for q in np.arange(0, 4, .25)]
    if 'b' in L:
        lo = root if root < 44 else root - 12
        for q, n, d in [(0, lo, .4), (1, lo + 7, .2), (2, lo + 12, .3), (3, lo + 7, .2), (3.5, lo + 9 if bar % 4 != 1 else lo + 10, .15)]: put('bass', sw(q), bass(n, d), .46)
    if 'u' in L:
        for q, way, g in STRUM: [put('keys', sw(q) + k * .011, pluck(n, .55), g * .62, -.25 + k * .06) for k, n in enumerate(notes[::way])]
    if 'e' in L: [put('keys', sw(0) + j * .004, ep(n, 1.7), .1, (j - 1.5) * .3) for j, n in enumerate(notes)]
    if 'm' in L: [put('keys', sw(q), marimba(notes[i] + 12), .15, .35 if i % 2 else -.1) for q, i in RIFF]
    if 'l' in L: 
        M = MEL[bar % 4]; [put('lead', sw(q), whistle(n, (M[k + 1][0] if k + 1 < len(M) else 4) * BT - q * BT - .06), .15, .12) for k, (q, n) in enumerate(M)]
# pick-up before the first bar, and the last chord
for k, n in enumerate((60, 65, 69)): put('keys', .25 + k * .25, marimba(n + 12), .24, k * .3 - .3)
T = B0 + 21 * 4 * BT                                   # 43.0 s
put('drums', T, kick(), 1); put('drums', T, clap(), .4); put('bass', T, bass(29, .6), .6)
for j, n in enumerate((60, 65, 69, 72, 77)): put('keys', T + j * .02, pluck(n, .95), .36, (j - 2) * .25)
# effects on the picture's own beats
def whoosh(d, a=300, b=5000, up=.6):
    t = tt(d); n = rng.standard_normal(len(t)); X = filt(n, a, 1400), filt(n, 1200, b); p = t / d
    return fade((X[0] * (1 - p) + X[1] * p) * np.where(p < up, (p / up) ** 2, ((1 - p) / (1 - up)) ** 1.6), .01, .03)
def pop(m): t = tt(.16); f = hz(m) * (1 + .5 * np.exp(-t / .012)); return fade(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / .04), .001, .02) + fade(filt(rng.standard_normal(len(t)), 2500, 9000) * np.exp(-t / .004), .0005, .02) * .4
def key(): t = tt(.05); return fade(filt(rng.standard_normal(len(t)), 1600, 6500) * np.exp(-t / .006), .0005, .01)
def bell(d=.9): t = tt(d); return fade(sum(a * np.sin(2 * np.pi * f * t) for f, a in ((1318, 1), (1661, .8), (2640, .4), (3960, .2))) * np.exp(-t / .35) * (.6 + .4 * np.sign(np.sin(2 * np.pi * 21 * t))), .002, .05)
def boing(): t = tt(1.1); f = 150 + 120 * np.exp(-t / .3) * np.sin(2 * np.pi * 5.2 * t + 1.2); return fade(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / .32), .004, .1)
soft = lambda q: next(p for p in np.linspace(0, 1, 2001) if (p * p / (.32 * .84) if p < .16 else 1 - (1 - p) ** 2 / (.32 * .84) if p > .84 else (p - .08) / .84) >= q)   # when a 'soft' scroll has gone q of its way
put('fx', .9, whoosh(.95), .45); put('fx', .9, rustle(1.3), .1); put('fx', 43.1, whoosh(.8), .35); put('fx', 43.1, rustle(.85), .09)
CHIRP = [(3100, 4300, .06), (4300, 3300, .07), (3500, 4700, .05), (4700, 3600, .09)]
put('fx', .12, bird(CHIRP), .15, .6); put('fx', 3.35, bird(CHIRP[:3]), .11, -.6); put('fx', 7.0, bird(CHIRP[1:] + CHIRP[:2]), .12, .55); put('fx', 42.6, bird(CHIRP), .11, .5)
for a, d in ((4.4, 1.8), (8, 1.4), (15.2, 1.4), (20.8, 1.6), (26, 1.6), (31.2, 1.8), (34.6, 1.6), (40.6, 1.6)): put('fx', a, whoosh(d, up=.5), .14, -.2); put('fx', a, rustle(d), .05, .2)
for k in range(1, 19): put('fx', 9.6 + 5.2 * soft(k / 19) + .3, knock(560 + 26 * k), .16, -.5 + k / 19)          # a card passes: the counter goes up by one
for k, m in enumerate((77, 81, 84)): put('fx', 16.8 + 3.4 * soft(.1 + .3 * k) + .1, pop(m), .3)                    # next step lights up
for i in range(4): put('fx', 27.8 + i * .8, knock(700), .14, .3)                                                  # gallery swipes
for k in range(16): put('fx', 32.5 + 1.4 * (1 - (1 - k / 16) ** .5), knock(900 + 30 * k), .1, .2)                  # counters
for t, m in ((36.5, 77), (37.3, 81), (38.2, 77), (39.3, 81), (42.5, 84)): put('fx', t, pop(m), .4)
for t0, n, c in ((36.68, 3, 9), (37.48, 6, 14), (38.38, 10, 16), (39.48, 15, 18)): [put('fx', t0 + k / c, key(), .45, .1) for k in range(n)]
# mix: the kick ducks the rest a little, a short room, then level
duck = np.ones(N)
for bar in range(21):
    if 'k' in level(bar).split():
        for q in range(4): i = int((B0 + (bar * 4 + q) * BT) * SR); m = min(N - i, int(.22 * SR)); duck[i:i + m] = np.minimum(duck[i:i + m], .55 + .45 * np.linspace(0, 1, m) ** .7)
for k in ('bass', 'keys', 'lead'): bus[k] *= duck[:, None]
ir = rng.standard_normal((int(.9 * SR), 2)) * np.exp(-tt(.9) / .2)[:, None]; ir = filt(ir, 350, 5500); ir /= np.sqrt((ir ** 2).sum(0))
send = bus['keys'] * .5 + bus['lead'] * .8 + bus['fx'] * .3 + bus['drums'] * .08; M = N + len(ir)
wet = np.fft.irfft(np.fft.rfft(send, M, axis=0) * np.fft.rfft(ir, M, axis=0), M, axis=0)[:N]
G = dict(drums=.72, bass=.62, keys=2.0, lead=1.8, fx=1.5)
mix = sum(bus[k] * G[k] for k in bus) + wet * .5; mix = filt(mix, 32); mix = np.tanh(mix / np.abs(mix).max() * 1.25); mix *= .89 / np.abs(mix).max()
mix[-int(.35 * SR):] *= np.linspace(1, 0, int(.35 * SR))[:, None]
with wave.open(sys.argv[1], 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype('<i2').tobytes())
r = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9); print({k: round(r(v), 1) for k, v in bus.items()})
