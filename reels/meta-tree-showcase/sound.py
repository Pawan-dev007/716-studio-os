"""Original soundtrack, made from scratch with numpy: 120 BPM, first downbeat at 1.0 s, 44 s. python3 sound.py out.wav"""
import sys, wave, numpy as np
SR, DUR, B0, BT = 48000, 44.0, 1.0, 0.5
N = int(SR * DUR); rng = np.random.default_rng(716333)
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
# harmony, one bar each
CH = [([55, 59, 62, 67], 43), ([54, 57, 62, 66], 38), ([55, 59, 64, 67], 40), ([55, 60, 64, 67], 36)]
def level(bar):   # which layers play, by bar (bar 0 starts at 1.0 s)
    if bar < 2: return 'k a m b s'                  # hero
    if bar < 4: return 'a m e s'                    # who we are: drums step back
    if bar < 8: return 'k c a m b h s w'            # service cards
    if bar < 10: return 'k c a b e s l'             # the flower
    if bar < 13: return 'k c a m b h s l w'         # tips
    if bar < 14: return 'k a b e s l'               # flower button
    if bar < 18: return 'a e s w b'                 # typing: room for the keys
    if bar < 20: return 'k c a m b s'               # questions
    if bar < 21: return 'k c a m b h s l'           # footer
    return ''
RIFF = [(0, 3), (.75, 2), (1.5, 1), (2, 3), (2.75, 1), (3.5, 2)]
ARP = [0, 2, 1, 3, 2, 1, 3, 2]                      # guitar, in eighths
MEL = [[(0, 79), (.5, 83), (1.5, 86), (2.5, 83), (3.5, 81)], [(0, 78), (1, 81), (1.5, 86), (3, 81)], [(0, 83), (.5, 88), (1.5, 86), (2.5, 83), (3.5, 79)], [(0, 79), (1, 76), (1.5, 79), (2.5, 84), (3.5, 83)]]
KNOCK = [(.75, 700), (2.25, 700), (3.25, 520), (3.75, 700)]
for bar in range(21):
    L = level(bar).split(); T = B0 + bar * 4 * BT; notes, root = CH[bar % 4]; sw = lambda q: T + q * BT + (.03 if (q * 4) % 2 == 1 else 0)
    if 'k' in L: [put('drums', sw(q), kick(), g) for q, g in ((0, .95), (1.75, .5), (2, .85), (3.5, .4))]
    if 'c' in L: [put('drums', sw(q), brush(), .55) for q in (1, 3)]
    if 'h' in L: [put('drums', sw(q), hat(q % 1 == .5), .2 if q % 1 == .5 else .11, .25) for q in np.arange(0, 4, .5)]
    if 'w' in L: [put('drums', sw(q), knock(f), .2, .4 if f > 700 else -.4) for q, f in KNOCK]
    if 's' in L: [put('drums', sw(q), shaker(), .13 if q % .5 else .07, -.35) for q in np.arange(0, 4, .25)]
    if 'b' in L:
        up = CH[(bar + 1) % 4][1]
        for q, n, d in [(0, root, .32), (.75, root + 12, .1), (1.5, root, .2), (2, root + 7 if root < 41 else root - 5, .22), (2.75, root + 12, .1), (3, root, .2), (3.5, up - 1, .2)]: put('bass', sw(q), bass(n, d), .5)
    if 'e' in L:
        for q, d in ([(0, 1.7)] if 'k' not in L else [(.5, .16), (1.5, .3), (2.5, .16), (3.25, .2)]):
            for j, n in enumerate(notes): put('keys', sw(q) + j * .004, ep(n + 12, d), .115, (j - 1.5) * .3)
    if 'a' in L: [put('keys', sw(q / 2) + .004 * (q % 3), pluck(notes[i] + (12 if q in (3, 6) else 0), 1.1), .4 if q % 4 == 0 else .29, -.22) for q, i in enumerate(ARP)]
    if 'm' in L: [put('keys', sw(q), kalimba(notes[i] + 12), .15, .3 if i % 2 else -.3) for q, i in RIFF]
    if 'l' in L: [put('lead', sw(q), kalimba(n), .3, .15) for q, n in MEL[bar % 4]]
# pick-up before the first bar, and the last chord
for k, n in enumerate((62, 67, 71)): put('keys', .25 + k * .25, kalimba(n + 12), .2, k * .3 - .3)
T = B0 + 21 * 4 * BT                                   # 43.0 s
put('drums', T, kick(), 1); put('drums', T, brush(), .6); put('bass', T, bass(31, .6), .6)
for j, n in enumerate((55, 59, 62, 67, 71)): put('keys', T + j * .02, pluck(n, .95), .42, (j - 2) * .25)
# effects on the picture's own beats
def whoosh(d, a=300, b=5000, up=.6):
    t = tt(d); n = rng.standard_normal(len(t)); X = filt(n, a, 1400), filt(n, 1200, b); p = t / d
    return fade((X[0] * (1 - p) + X[1] * p) * np.where(p < up, (p / up) ** 2, ((1 - p) / (1 - up)) ** 1.6), .01, .03)
def pop(m): t = tt(.16); f = hz(m) * (1 + .5 * np.exp(-t / .012)); return fade(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / .04), .001, .02) + fade(filt(rng.standard_normal(len(t)), 2500, 9000) * np.exp(-t / .004), .0005, .02) * .4
def key(): t = tt(.05); return fade(filt(rng.standard_normal(len(t)), 1600, 6500) * np.exp(-t / .006), .0005, .01)
def bell(d=.9): t = tt(d); return fade(sum(a * np.sin(2 * np.pi * f * t) for f, a in ((1318, 1), (1661, .8), (2640, .4), (3960, .2))) * np.exp(-t / .35) * (.6 + .4 * np.sign(np.sin(2 * np.pi * 21 * t))), .002, .05)
def boing(): t = tt(1.1); f = 150 + 120 * np.exp(-t / .3) * np.sin(2 * np.pi * 5.2 * t + 1.2); return fade(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / .32), .004, .1)
put('fx', .9, whoosh(.95), .45); put('fx', .9, rustle(1.3), .13); put('fx', 43.1, whoosh(.8), .35); put('fx', 43.1, rustle(.85), .11)
CHIRP = [(3100, 4300, .06), (4300, 3300, .07), (3500, 4700, .05), (4700, 3600, .09)]
put('fx', .12, bird(CHIRP), .16, .6); put('fx', 3.35, bird(CHIRP[:3]), .12, -.6); put('fx', 7.6, bird(CHIRP[1:] + CHIRP[:2]), .13, .55); put('fx', 42.6, bird(CHIRP), .12, .5)
for a, d in ((4.4, 2), (8.6, 2), (13.5, 1.6), (16.6, 2.2), (21.4, 2.2), (26.6, 1.4), (29.4, 1.6), (36.6, 1.4), (41, 1.4)): put('fx', a, whoosh(d, up=.5), .13, -.2); put('fx', a, rustle(d), .07, .2)
for t, m in ((11.0, 67), (11.75, 71), (12.5, 74), (13.25, 79), (15.6, 74), (24.0, 71), (25.0, 74), (26.0, 79)): put('fx', t - .12, pop(m), .2)      # cards turning under the pointer
for t, m in ((31.3, 74), (32.3, 79), (33.3, 74), (34.5, 79), (38.5, 81), (40, 86)): put('fx', t, pop(m), .42)
for t0, n, c in ((31.48, 3, 9), (32.48, 6, 14), (33.48, 10, 16), (34.68, 15, 18)): [put('fx', t0 + k / c, key(), .45, .1) for k in range(n)]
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
