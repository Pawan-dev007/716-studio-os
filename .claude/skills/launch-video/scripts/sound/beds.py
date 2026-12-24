"""Synthesised 126 BPM music beds (numpy only, nothing to license). Used by mix.py when Apple Loops are absent.
stem(mood, part, bpm) -> stereo loop of exactly 16 beats; part: pad | beat | bass | top. Tails wrap, so loops are seamless."""
import numpy as np
from scipy import signal
from sdlib import SR

# one chord per bar (midi notes), bass root, pad brightness (Hz), pluck level, swing
MOODS = {
    "warm":   dict(ch=[[53,57,60,64,67],[52,57,60,64,67],[50,57,60,65,69],[46,58,62,65,69]], root=[41,45,38,34], cut=2100, pluck=.55, minor=0),
    "bright": dict(ch=[[53,57,60,64,72],[55,59,62,67,74],[57,60,64,67,72],[52,59,64,67,71]], root=[41,43,45,40], cut=3200, pluck=.75, minor=0),
    "dark":   dict(ch=[[45,57,60,64],[41,57,60,65],[38,57,62,65],[40,56,59,64]],             root=[33,29,38,28], cut=1300, pluck=.45, minor=1),
    "pulse":  dict(ch=[[52,59,62,67],[48,59,64,67],[55,59,62,69],[50,57,62,66]],             root=[40,36,43,38], cut=2000, pluck=.70, minor=0),
    "airy":   dict(ch=[[48,59,62,64,67],[45,60,64,67,71],[41,57,60,64,67],[43,60,62,67,69]], root=[36,33,41,43], cut=1800, pluck=.35, minor=0),
}
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
def filt(x, kind, f, o=2): return signal.sosfilt(signal.butter(o, f, kind, fs=SR, output="sos"), x, axis=0)
class Loop:
    def __init__(s, n): s.n = n; s.b = np.zeros((n, 2))
    def add(s, x, at, pan=0.0, g=1.0):
        if x.ndim == 1: x = np.stack([x * (1 - pan), x * (1 + pan)], 1)
        i = (int(at * SR) + np.arange(len(x))) % s.n
        np.add.at(s.b, i, x * g)
def saw(f, t, ph, top):
    y = np.zeros(len(t))
    for k in range(1, max(2, min(24, int(top / f)))): y += np.sin(2 * np.pi * f * k * t + ph * k) / k * np.exp(-(f * k / top) ** 2)
    return y
def duck(n, B, depth):
    p = (np.arange(n) / SR % B) / B
    return (1 - depth * np.exp(-p * 5.5))[:, None]

def stem(mood, part, bpm=126.0):
    M = MOODS[mood]; B = 60 / bpm; n = int(round(16 * B * SR)); L = Loop(n); r = np.random.default_rng(11)
    if part == "pad":
        d = 4 * B + .5; t = np.arange(int(d * SR)) / SR; e = np.minimum(1, t / .12) * np.minimum(1, (d - t) / .5)
        for b, ch in enumerate(M["ch"]):
            for m in ch:
                for det, pan in ((-.0035, -.5), (.0035, .5), (0, 0)):
                    L.add(saw(hz(m) * (1 + det), t, r.uniform(0, 6.28), M["cut"]) * e, b * 4 * B, pan, .16)
        L.b *= duck(n, B, .45)
        pat = [0, 1.5, 2, 3, 3.5] if mood in ("warm", "airy") else [0, .75, 1.5, 2, 2.75, 3.5]
        t = np.arange(int(.55 * SR)) / SR
        for b, ch in enumerate(M["ch"]):
            for i, p in enumerate(pat):
                f = hz(ch[(i * 2 + b) % len(ch)] + 12)
                x = (np.sin(2 * np.pi * f * t) + .35 * np.sin(4 * np.pi * f * t) * np.exp(-t * 14) + .12 * np.sin(8 * np.pi * f * t) * np.exp(-t * 30)) * np.exp(-t * 8) * np.minimum(1, t / .003)
                for k, g in enumerate((1, .38, .16)):          # dotted-eighth echo
                    L.add(x, (b * 4 + p + k * .75) * B, (-1) ** (i + k) * .35, g * M["pluck"] * .6)
        return L.b
    if part == "beat":
        t = np.arange(int(.32 * SR)) / SR
        kick = np.tanh(1.6 * np.sin(2 * np.pi * np.cumsum(48 + 110 * np.exp(-t * 38)) / SR) * np.exp(-t * 11)) + .15 * r.standard_normal(len(t)) * np.exp(-t * 400)
        tc = np.arange(int(.22 * SR)) / SR; nz = filt(r.standard_normal((len(tc), 2)), "band", [900, 5200])
        clap = nz * (np.exp(-tc * 24) * .8 + sum(np.exp(-np.clip(tc - o, 0, 9) * 220) * (tc >= o) for o in (0, .011, .023)) * .5)[:, None]
        th = np.arange(int(.09 * SR)) / SR; hat = filt(r.standard_normal((len(th), 2)), "high", 6500) * np.exp(-th * 46)[:, None]
        for b in range(16):
            L.add(kick, b * B, 0, 1.0)
            if b % 2: L.add(clap, b * B, 0, .42)
            L.add(hat, (b + .5) * B, 0, .20)
            if b % 4 == 3: L.add(hat, (b + .75) * B, 0, .10)
        return L.b
    if part == "bass":
        for b, m in enumerate(M["root"]):
            for p, d, o in ((.5, .42, 0), (1.5, .42, 0), (2.25, .22, 0), (2.5, .42, 0), (3.5, .40, 12)):
                t = np.arange(int(d * B * SR)) / SR; f = hz(m + o if m >= 33 else m + 12 + o)
                x = np.tanh(1.5 * (np.sin(2 * np.pi * f * t) + .3 * np.sin(4 * np.pi * f * t) + .1 * np.sin(6 * np.pi * f * t))) * np.minimum(1, t / .006) * np.minimum(1, (t[-1] - t) / .03)
                L.add(x, (b * 4 + p) * B, 0, .7)
        return filt(L.b, "low", 900)
    if part == "top":
        t = np.arange(int(.07 * SR)) / SR; sh = filt(r.standard_normal((len(t), 2)), "band", [5200, 11000]) * (np.minimum(1, t / .012) * np.exp(-t * 52))[:, None]
        for i in range(64): L.add(sh, (i / 4 + (.02 if i % 2 else 0)) * B, 0, (1, .35, .65, .4)[i % 4] * .5)
        return L.b
    raise ValueError(part)
