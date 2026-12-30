"""Original soundtrack, written in code: slow, dark, orchestral pads at 68 BPM that swell and land on the logo cut."""
import subprocess
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve
SR, DUR, CUT = 48000, 23.5, 21.2
N = int(SR * DUR); t = np.arange(N) / SR
rng = np.random.default_rng(716)
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
lp = lambda x, f: sosfilt(butter(2, f, fs=SR, output="sos"), x)


def section(m, a, b, amp, bright, voices=7):
    """A string section: detuned saws with slow bows and vibrato, one note from a to b seconds."""
    i, j = int(a * SR), min(N, int((b + 1.6) * SR)); n = j - i; u = np.arange(n) / SR
    out = np.zeros((2, n))
    for v in range(voices):
        det = rng.normal(0, .0028); vib = .0022 * np.sin(2 * np.pi * rng.uniform(4.3, 5.4) * u + rng.uniform(0, 6)) * np.clip(u / 1.5, 0, 1)
        ph = 2 * np.pi * np.cumsum(hz(m) * (1 + det + vib)) / SR + rng.uniform(0, 6)
        s = sum(np.sin(k * ph) / k ** 1.25 for k in range(1, 13) if k * hz(m) < 9000)
        pan = rng.uniform(.2, .8); out += np.stack([s * np.sqrt(1 - pan), s * np.sqrt(pan)])
    e = np.clip(u / 1.3, 0, 1) ** 1.4 * np.clip((b + 1.6 - a - u) / 1.6, 0, 1) ** 1.5
    e *= .66 + .34 * np.sin(2 * np.pi * (u + a) / (4 * 60 / 68) - 1.2)
    return i, j, np.stack([lp(c, bright) for c in out]) * e * amp / voices


mix = np.zeros((2, N))
bar = 4 * 60 / 68
# D minor, B flat, G minor, A sus, B flat, C, then D at the cut
chords = [(38, 50, 57, 62, 65), (34, 50, 58, 62, 65), (31, 50, 55, 58, 62), (33, 52, 57, 62, 64), (34, 53, 58, 62, 70), (36, 55, 60, 64, 72)]
edge = np.linspace(0, CUT, 7)
for c, (notes, a, b) in enumerate(zip(chords, edge[:-1], edge[1:])):
    grow = .34 + .66 * (c / 5) ** 1.2
    for k, m in enumerate(notes):
        i, j, s = section(m, max(0, a - .15), b, (.55 if k == 0 else .30) * grow, (420 if k == 0 else 900 + 260 * c))
        mix[:, i:j] += s
for m, a in ((26, .5), (38, .5), (50, .34), (57, .3), (62, .3), (66, .26), (74, .16)):       # the landing, in the major
    i, j, s = section(m, CUT - .35, DUR - .4, a * 1.15, 2300 if m > 50 else 500); mix[:, i:j] += s


def boom(at, amp):
    i = int(at * SR); u = np.arange(min(N - i, int(3 * SR))) / SR
    b = np.sin(2 * np.pi * (34 * u + 20 * (1 - np.exp(-u * 9)) / 9)) * np.exp(-u * 1.7) + lp(rng.normal(size=len(u)), 160) * np.exp(-u * 7) * 1.6
    mix[:, i:i + len(u)] += b * amp


for k, at in enumerate(edge[:-1]):
    boom(at + .02, .16 + .035 * k)
boom(CUT, .62)
air = np.stack([lp(rng.normal(size=N), 2600) for _ in (0, 1)]) * .010 * (1 + 3.2 * np.clip((t - 17.6) / 3.6, 0, 1) ** 2 * (t < CUT))
mix += air
ir = np.arange(int(3.4 * SR)) / SR
wet = np.stack([fftconvolve(mix[c], lp(rng.normal(size=len(ir)), 4200) * np.exp(-ir * 1.9))[:N] for c in (0, 1)])
mix = mix + wet * .9 * np.abs(mix).max() / np.abs(wet).max()
mix *= np.clip(t / .12, 0, 1) * np.clip((DUR - t) / 1.1, 0, 1) ** 1.3
sf.write("score_raw.wav", (mix / np.abs(mix).max() * .8).T, SR)
import re
gain = 0.0
for _ in range(5):                                             # plain gain into a limiter keeps the swells
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", "score_raw.wav", "-af",
                "highpass=f=30,equalizer=f=70:t=q:w=1:g=-3,equalizer=f=1400:t=q:w=.8:g=4,volume=%.2fdB,aresample=192000,alimiter=limit=0.82:attack=5:release=120:level=false,aresample=48000" % gain, "-ar", "48000", "score.wav"], check=True)
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", "score.wav", "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    gain += -14 - float(re.search(r"I:\s+(-?[\d.]+)", r[r.rindex("Summary"):])[1])
