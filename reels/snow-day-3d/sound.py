"""Score and foley for Snow Day, synthesised from scratch (no samples, no licences). python sound.py out.wav"""
import numpy as np, sys, wave
SR = 48000; SHOT = dict(s1=0, s2=4.25, s3=6.5, s4=8.625, s5=10.75, s6=13.75); DUR = 17.5; rs = np.random.RandomState(716)
L = np.zeros((int((DUR + 3) * SR), 2)); wet = np.zeros_like(L); T = lambda d: np.arange(int(d * SR)) / SR
def filt(x, lo=None, hi=None, o=2):
    f = np.fft.rfftfreq(len(x), 1 / SR); g = np.ones(len(f))
    if hi: g /= np.sqrt(1 + (f / hi) ** (2 * o))
    if lo: g /= np.sqrt(1 + (lo / np.maximum(f, 1)) ** (2 * o))
    return np.fft.irfft(np.fft.rfft(x) * g, len(x))
nz = lambda d: rs.randn(int(d * SR)); hz = lambda m: 440 * 2 ** ((m - 69) / 12)
def put(x, t, g=1, pan=0, rev=.15):
    i = int(t * SR); x = x[max(0, -i):]; i = max(i, 0); n = min(len(x), len(L) - i); a = (pan + 1) * np.pi / 4; s = np.stack([x[:n] * np.cos(a), x[:n] * np.sin(a)], 1) * g; L[i:i + n] += s; wet[i:i + n] += s * rev
def env(n, a, r): e = np.ones(n); k = max(1, int(a * SR)); e[:k] = np.linspace(0, 1, k); q = min(n, int(r * SR)); e[-q:] *= np.linspace(1, 0, q) ** 1.5; return e
def pluck(m, d=.45, b=1.):
    t = T(d); f = hz(m); x = sum(np.sin(2 * np.pi * f * k * t * (1 + .0004 * k * k)) * np.exp(-t * (7 + 4.5 * k)) / k ** (1.25 / b) for k in range(1, 9)); return (x + filt(nz(d), 900, 3500) * np.exp(-t * 180) * .35) * env(len(t), .002, .05)
def mallet(m, d=1.): t = T(d); f = hz(m); return (np.sin(2 * np.pi * f * t) * np.exp(-t * 5) + .35 * np.sin(2 * np.pi * f * 3.93 * t) * np.exp(-t * 16) + .12 * np.sin(2 * np.pi * f * 9.2 * t) * np.exp(-t * 40)) * env(len(t), .001, .1)
def brass(m, d, soft=0):
    t = T(d); f = hz(m) * (1 + .004 * np.sin(2 * np.pi * 5.4 * t) * np.clip(t * 3 - .6, 0, 1)); x = 0
    for dt in (-.05, .04, .0): ph = 2 * np.pi * np.cumsum(f * 2 ** (dt / 12)) / SR; x = x + sum(np.sin(k * ph) / k * np.exp(-k * .10 * (1 + 2.5 * np.exp(-t * 9) + soft)) for k in range(1, 15))
    return x / 3 * env(len(t), .018, min(.14, d * .5))
def epiano(m, d=2.6): t = T(d); f = hz(m); return (np.sin(2 * np.pi * f * t + 1.4 * np.exp(-t * 5) * np.sin(2 * np.pi * f * t)) * np.exp(-t * 1.5) + .06 * np.sin(2 * np.pi * f * 7 * t) * np.exp(-t * 18)) * env(len(t), .004, .4) * (1 + .12 * np.sin(2 * np.pi * 4.6 * t))
def kick(): t = T(.42); return np.tanh(1.7 * np.sin(2 * np.pi * (48 * t + 6.2 * (1 - np.exp(-t * 26)))) * np.exp(-t * 8.5)) + filt(nz(.42), 1500, 6000) * np.exp(-t * 230) * .25
def snare(): t = T(.3); return filt(nz(.3), 1200, 8500) * np.exp(-t * 17) * .8 + np.sin(2 * np.pi * 190 * t) * np.exp(-t * 26) * .7
def clap(): t = T(.28); e = sum(np.where(t > q, np.exp(-(t - q) * 60), 0) for q in (0, .012, .025)) + np.where(t > .034, np.exp(-(t - .034) * 16), 0); return filt(nz(.28), 900, 5200) * e
def bell(): t = T(.16); return sum(np.sin(2 * np.pi * f * t + i) for i, f in enumerate((5230, 6470, 7890, 9120))) * np.exp(-t * 32) * .25
def hat(): t = T(.06); return filt(nz(.06), 7000) * np.exp(-t * 85)
def thud(g=1): t = T(.9); return np.tanh(2 * np.sin(2 * np.pi * (42 * t + 4.5 * (1 - np.exp(-t * 20)))) * np.exp(-t * 6)) + filt(nz(.9), 90, 700) * np.exp(-t * 16) * 1.2
def snowcrunch(d=.35, s=1): t = T(d); gr = (rs.rand(len(t)) > .985) * rs.randn(len(t)) * 7; return filt(gr + nz(d) * .35, 500, 5200) * np.sin(np.pi * np.clip(t / d, 0, 1)) ** .6 * s
def plop(): t = T(.5); return np.sin(2 * np.pi * np.cumsum(150 + 330 * np.exp(-t * 24)) / SR) * np.exp(-t * 12) + filt(nz(.5), 120, 1500) * np.exp(-t * 13) * 1.1
def whoosh(d, lo, hi, pk=.6): t = T(d); u = t / d; e = np.where(u < pk, (u / pk) ** 2.2, ((1 - u) / (1 - pk)) ** 1.6); return filt(nz(d), lo, hi) * e
def slide(f0, f1, d): t = T(d); u = t / d; f = f0 * (f1 / f0) ** (u ** (.75 if f1 > f0 else 1.4)); ph = 2 * np.pi * np.cumsum(f * (1 + .007 * np.sin(2 * np.pi * 7 * t))) / SR; return (np.sin(ph) + .18 * np.sin(2 * ph) + filt(nz(d), 1500, 5000) * .05) * env(len(t), .02, .05)
def horn(d): t = T(d); return np.tanh(1.2 * sum(np.sin(2 * np.pi * f * k * t) / k for f in (349, 440) for k in range(1, 9))) * env(len(t), .012, .06)
def engine(d, f0, f1, amp):
    t = T(d); f = np.interp(t / d, np.linspace(0, 1, len(f0)), f0) if hasattr(f0, '__len__') else np.linspace(f0, f1, len(t)); ph = 2 * np.pi * np.cumsum(f) / SR; x = np.tanh(1.8 * (np.sin(ph) + .7 * np.sin(2 * ph + .4) + .5 * np.sin(3 * ph) + .35 * np.sin(4.5 * ph) + .2 * nz(d))); return filt(x, 38, 620) * np.interp(t / d, np.linspace(0, 1, len(amp)), amp)

# --- 1: tiptoe pizzicato, a cocky shovel, gravity
t0 = 0
for i, m in enumerate((43, 50, 46, 50, 43, 50)): put(pluck(m, .5), t0 + i * .25, .50, -.15)
for i, m in ((1, 67), (3, 70), (5, 74)): put(pluck(m, .3), t0 + i * .25, .22, .3)
put(snowcrunch(.42), .12, .5, -.2); put(snowcrunch(.3), .5, .4, -.2); put(whoosh(.45, 300, 3000), 1.0, .5, 0)
put(slide(420, 1500, .58), 1.28, .16, 0, .3); put(slide(1500, 260, .56), 1.86, .18, 0, .3)
for i, m in enumerate((67, 71, 74)): put(mallet(m + 12), 1.72 + i * .085, .16, .25, .4)
put(plop(), 2.42, 1.0, 0, .1); put(snowcrunch(.5), 2.44, .8); put(thud(), 2.42, .35)
put(brass(41, .34, .8), 3.02, .26, -.1); put(brass(40, .62, .8), 3.36, .28, -.1); put(mallet(91, .4), 3.84, .13, .1, .3)
# --- 2: a look, a blink, a rumble
t0 = SHOT['s2']; put(pluck(43, .5), t0 + .02, .4); put(pluck(46, .5), t0 + .30, .34); put(mallet(88, .35), t0 + .60, .12, -.1); put(mallet(84, .35), t0 + .71, .12, .35)
put(engine(2.45, 34, 58, (0, .12, .35, .7, 1)), t0 - .1, .50, -.35); put(whoosh(1.35, 200, 5000, .97), t0 + .9, .85, -.1, .3); u = T(1.3); put(filt(nz(1.3), 4000) * (u / 1.3) ** 3, t0 + .95, .16)
for i, m in enumerate((55, 58, 62, 67)): put(brass(m, 1.12, .3) * np.linspace(.15, 1, int(1.12 * SR)) ** 2, t0 + 1.1, .13, (i - 1.5) * .3)
# --- 3 + 4: the truck. eight beats
B = 4.25 / 8; t0 = SHOT['s3']
for b in range(8): put(kick(), t0 + b * B, .95, 0, .03); put(hat(), t0 + (b + .5) * B, .3, .3); [put(bell(), t0 + (b + q / 4) * B, .22 if q % 2 else .32, -.35) for q in range(4)]
for b in (1, 3, 5, 7): put(snare(), t0 + b * B, .55); put(clap(), t0 + b * B, .45)
put(kick(), t0 + 6.5 * B, .8); put(kick(), t0 + 2.75 * B, .6)
for b, m in ((0, 31), (.75, 31), (1.5, 34), (2, 36), (2.75, 36), (3.5, 38), (4, 39), (4.75, 39), (5.5, 38), (6, 36), (6.75, 38), (7.5, 30)): x = brass(m + 12, .24, .2); put(filt(x, None, 900) * 1.3 + np.sin(2 * np.pi * hz(m) * T(.24)) * env(len(x), .005, .08), t0 + b * B, .55, 0, .02)
for b, d, ch in ((0, .34, (55, 62, 67, 70, 74)), (.75, .2, (55, 62, 67, 70, 74)), (2, .34, (60, 63, 67, 72, 75)), (2.75, .2, (60, 63, 67, 72, 75)), (4, .34, (58, 63, 67, 70, 75)), (4.75, .2, (58, 63, 67, 70, 75)), (6, .3, (57, 60, 66, 69, 74)), (6.75, .2, (57, 60, 66, 69, 74)), (7.25, .34, (57, 60, 66, 72, 78))): [put(brass(m, d), t0 + b * B, .15, (i - 2) * .28, .25) for i, m in enumerate(ch)]
put(thud(), t0, .9); put(engine(4.0, (52, 66, 74, 70, 62, 48, 38, 32), 0, (.8, 1, 1.1, .8, .9, .7, .4, .15)), t0, .46); x = filt(nz(4.0), 350, 6500) * np.interp(np.linspace(0, 1, int(4.0 * SR)), (0, .42, .5, .54, .8, .92, 1), (.25, .8, 1.3, .5, .55, .12, 0)); put(x, t0, .34)
put(whoosh(.5, 300, 9000, .8), t0 + 1.72, .8); put(whoosh(.6, 200, 2500, .3), t0 + 3.7, .4)
# --- 5: cocoa
t0 = SHOT['s5']
for t, ch in ((0, (43, 59, 62, 66, 69)), (1.5, (48, 59, 64, 67, 71))): [put(epiano(m), t0 + t + .012 * i, .17, (i - 2) * .2, .35) for i, m in enumerate(ch)]
for t, m in ((.25, 74), (.5, 78), (.75, 81), (1.75, 79), (2.0, 83), (2.25, 86)): put(pluck(m, .5), t0 + t, .20, .25, .3)
for t, m in ((0, 43), (.75, 50), (1.5, 48), (2.25, 50)): put(pluck(m, .6), t0 + t, .42, -.1)
put(horn(.13), t0 + 1.15, .24, -.45); put(horn(.24), t0 + 1.36, .24, -.45); put(engine(1.4, 30, 30, (.3, .3, .2, 0)), t0, .16, -.5); u = T(.38); put(filt(nz(.38), 1400, 5200) * np.sin(np.pi * u / .38) ** 2, t0 + 2.55, .10, -.1)
for i, m in enumerate((86, 83, 79)): put(mallet(m, .9), t0 + 2.35 + i * .13, .10, .4, .5)
# --- 6: the name lands
t0 = SHOT['s6']
for i, (t, ch) in enumerate(((.28, (43, 55)), (.72, (47, 59, 62)), (.958, (50, 62, 66)), (1.196, (43, 55, 59, 62, 67, 71, 74)))): put(whoosh(.24, 300, 5000, .95), t0 + t - .24, .4); put(thud(), t0 + t, .8 if i in (0, 3) else .6); put(snowcrunch(.3), t0 + t, .4); [put(brass(m, .22 if i < 3 else 1.9, .1 if i < 3 else .5), t0 + t, .15, (j - 2) * .22, .35) for j, m in enumerate(ch)]
put(clap(), t0 + 1.196, .6); [put(epiano(m, 2.6), t0 + 1.2, .13, (i - 2) * .25, .4) for i, m in enumerate((55, 59, 62, 66, 69, 74))]
for i, m in enumerate((79, 83, 86, 91, 95, 98)): put(mallet(m, 1.4), t0 + 1.42 + i * .1, .13, (i - 3) * .2, .6)
for q in range(8): put(bell(), t0 + 1.7 + q * .25, .16 * (1 - q / 9), -.35)
# --- a small room, the wind, and the master
w = filt(nz(DUR + 3), 180, 900) * (.6 + .4 * np.sin(np.arange(len(L)) / SR * 1.1)); g = np.interp(np.arange(len(L)) / SR, (0, 6.3, 6.6, 10.6, 11, DUR), (1, 1, .3, .3, .6, .4)); L[:, 0] += w * g * .022; L[:, 1] += np.roll(w, 4000) * g * .022
n = int(1.3 * SR); t = np.arange(n) / SR; N = len(L) + n; M = np.fft.rfft(wet, N, axis=0)
for c in (0, 1): ir = filt(rs.randn(n), 250, 5200) * np.exp(-t * 4.6); ir /= np.sqrt((ir ** 2).sum()); L[:, c] += np.fft.irfft(M[:, c] * np.fft.rfft(ir, N), N)[:len(L)] * 1.0
X = np.tanh(L[:int(DUR * SR)] * .9); k = int(.55 * SR); X[-k:] *= np.linspace(1, 0, k)[:, None] ** 1.3; X /= np.abs(X).max() / .89
o = wave.open(sys.argv[1], 'wb'); o.setnchannels(2); o.setsampwidth(2); o.setframerate(SR); o.writeframes((X * 32767).astype('<i2').tobytes()); o.close()
