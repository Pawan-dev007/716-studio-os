#!/usr/bin/env python3
"""Synthesise every launch-film sound effect in code (numpy only, no samples, nothing to license).
Already run once: the results are in ./sfx. Run again to rebuild:  python3 make_sfx.py"""
import os, subprocess, numpy as np
from scipy import signal
from sdlib import SR, FF
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sfx"); os.makedirs(OUT, exist_ok=True)
T = lambda d: np.arange(int(d * SR)) / SR
def lp(x, f, o=2): return signal.sosfilt(signal.butter(o, f, "low", fs=SR, output="sos"), x)
def hp(x, f, o=2): return signal.sosfilt(signal.butter(o, f, "high", fs=SR, output="sos"), x)
def sweep(rng, d, f, q=1.2):
    """stereo noise through a band-pass whose centre follows f(0..1)"""
    n = int(d * SR); out = []
    for _ in range(2):
        x = rng.standard_normal(n); y = np.zeros(n); lo = bp = 0.0; fc = f(np.linspace(0, 1, n)); k = 2 * np.sin(np.pi * np.clip(fc, 30, 7500) / SR)
        for i in range(n):
            lo += k[i] * bp; h = x[i] - lo - bp / q; bp += k[i] * h; y[i] = bp
        out.append(y)
    return np.stack(out, 1)
def bell(d, peak, up=2.2, down=2.6):
    u = np.linspace(0, 1, int(d * SR)); return np.where(u < peak, (u / peak) ** up, ((1 - u) / (1 - peak)) ** down)
def st(x): return np.stack([x, x], 1)
def soft(x, f): return signal.sosfilt(signal.butter(3, f, "low", fs=SR, output="sos"), x, axis=0)   # takes the hiss off
def tone(d, parts, decay, att=.002):
    t = T(d); return st(sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * decay * (1 + .25 * i)) for i, (f, a) in enumerate(parts)) * np.minimum(1, t / att))
def save(name, x, take=1):
    x = x / (np.abs(x).max() + 1e-9) * .8; n = min(len(x), int(.012 * SR)); x[-n:] *= np.linspace(1, 0, n)[:, None]
    subprocess.run([FF, "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "libmp3lame", "-b:a", "192k", f"{OUT}/{name}__{take}.mp3"], input=x.astype(np.float32).tobytes(), check=True)
def whoosh(seed, d, lo, hi, peak, q=1.2, pan=.35):
    r = np.random.default_rng(seed); f = lambda u: lo + (hi - lo) * np.exp(-((u - peak) / .22) ** 2); x = soft(sweep(r, d, f, q), .28 * hi) * bell(d, peak)[:, None]
    p = np.linspace(-pan, pan, len(x)); return x * np.stack([1 - p, 1 + p], 1)
def click(seed, f, d=.05, body=.6):
    r = np.random.default_rng(seed); t = T(d); return st(hp(r.standard_normal(len(t)), 1800) * np.exp(-t * 520) * .5 + body * np.sin(2 * np.pi * f * t) * np.exp(-t * 170))
def boom(seed, d, f0, f1, dec, grit=.25):
    r = np.random.default_rng(seed); t = T(d); f = f1 + (f0 - f1) * np.exp(-t * 26); b = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * dec)
    return st(np.tanh(1.7 * b) + grit * lp(r.standard_normal(len(t)), 900) * np.exp(-t * 30))
def scrape(seed, d):
    """steel blade on asphalt: a low grind with a gritty, juddering edge"""
    r = np.random.default_rng(seed); t = T(d); u = np.linspace(0, 1, len(t)); out = []
    j = .62 + .38 * lp(np.sign(np.sin(2 * np.pi * np.cumsum(21 + 5 * np.sin(2 * np.pi * 1.7 * t)) / SR)), 60)
    for _ in range(2):
        n = r.standard_normal(len(t)); low = lp(hp(n, 70), 260, 3) * 3.2; mid = hp(lp(n, 1900, 3), 520) * .8 * j; out.append(low + mid)
    return np.stack(out, 1) * (np.minimum(1, u / .08) * np.clip((1 - u) / .35, 0, 1) ** 1.3)[:, None]
def clang(d=.8):
    return tone(d, [(523, .8), (1187, .7), (1863, .45), (2790, .28), (4120, .12)], 11) + boom(8, d, 160, 70, 14, .5) * .7
def riser(seed, d):
    r = np.random.default_rng(seed); x = soft(sweep(r, d, lambda u: 250 * (22 ** u), 1.6), 4200); u = np.linspace(0, 1, len(x)); t = T(d)[:len(x)]
    s = np.sin(2 * np.pi * np.cumsum(110 * 4 ** u) / SR) * .25; return (x / np.abs(x).max() + s[:, None]) * (u ** 2.4)[:, None]
if __name__ == "__main__":
    save("scrape", scrape(81, 1.75)); save("clang", clang())
    for k in (1, 2, 3):
        save("sh_whoosh_fast", whoosh(10 + k, .42 + .03 * k, 350, 4200 + 400 * k, .45), k)
        save("sh_whoosh_airy", whoosh(20 + k, .95 + .08 * k, 700, 5600 - 300 * k, .48, .8), k)
        save("sh_whoosh_heavy", whoosh(30 + k, .75 + .05 * k, 90, 1100 + 150 * k, .5, 1.5), k)
        save("sh_passby_air", whoosh(40 + k, .55 + .05 * k, 300, 2600 + 300 * k, .5, 1.0, .8), k)
        save("sh_bass_impact", boom(50 + k, 1.1, 150 + 12 * k, 44 + 2 * k, 4.2), k)
        save("sh_riser", riser(60 + k, 1.5 + .2 * k), k)
    save("whoosh-short", whoosh(71, .30, 500, 4000, .42)); save("click", click(1, 1500)); save("click-soft", click(2, 900, .06, .8)); save("key-press", click(3, 420, .07, .9))
    save("impact-bass-1", boom(4, .8, 130, 50, 6.5, .15)); save("impact-bass-2", boom(5, 1.3, 180, 42, 3.6, .35))
    t = T(.12); save("pop", st(np.sin(2 * np.pi * np.cumsum(380 + 620 * np.exp(-t * 60)) / SR) * np.exp(-t * 42) * np.minimum(1, t / .002)))
    save("ping", tone(.9, [(1318.5, 1), (2637, .35), (3951, .12)], 6)); a = tone(1.3, [(1046.5, 1), (2093, .3)], 4.5); b = tone(1.3, [(1568, .9), (3136, .25)], 4.5); s = int(.09 * SR); c = a.copy(); c[s:] += b[:-s]; save("chime", c)
    a = tone(.7, [(880, 1), (1760, .3)], 7); b = tone(.7, [(1174.7, 1), (2349, .3)], 7); s = int(.12 * SR); c = a.copy(); c[s:] += b[:-s]; save("notification", c)
    r = np.random.default_rng(6); x = np.zeros((int(1.1 * SR), 2))
    for i in range(14):
        g = tone(.35, [(2093 * 2 ** (r.choice([0, 2, 4, 7, 9, 12]) / 12), 1)], 14); s = int((i * .045 + r.random() * .02) * SR); p = r.uniform(-.6, .6); x[s:s + len(g)] += g * [1 - p, 1 + p] * (1 - i / 18)
    save("sparkle", x)
    x = np.sign(np.sin(2 * np.pi * 180 * T(.25))) * .4 + r.standard_normal(int(.25 * SR)) * .5; h = np.repeat(r.random(25) > .4, len(x) // 25 + 1)[:len(x)]; save("glitch-1", st(np.repeat(x[::9], 9)[:len(x)] * h))
    x = np.zeros((int(2.4 * SR), 2)); at = 0.0
    while at < 2.25:
        g = click(int(at * 1e4), r.uniform(360, 520), .07, .9) * r.uniform(.55, 1); s = int(at * SR); x[s:s + len(g)] += g; at += r.uniform(.075, .15)
    save("typing", x); print(len(os.listdir(OUT)), "sounds in", OUT)
