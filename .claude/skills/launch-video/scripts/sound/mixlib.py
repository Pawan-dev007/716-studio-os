"""Small numpy sound-design mixer: place sound effects on a video timeline."""
import numpy as np, subprocess, re, os
from scipy import signal
from scipy.ndimage import minimum_filter1d, uniform_filter1d
from sdlib import load, SR, takes, env, FF

def pick(name, take=None):
    ts = takes(name)
    if not ts: raise FileNotFoundError(name)
    if take is None: return ts[0]
    if isinstance(take, int): return ts[take % len(ts)]
    for t in ts:
        if os.path.basename(t).split('__')[1].startswith(take): return t
    raise FileNotFoundError(f"{name} {take}")

def norm(a, target=-20.0, ceiling=-1.0):
    m = np.abs(a).max(axis=1)
    pk = m.max() + 1e-9
    act = a[m > pk * 10 ** (-40 / 20)]
    rms = 20 * np.log10(np.sqrt((act ** 2).mean()) + 1e-9)
    g = min(target - rms, ceiling - 20 * np.log10(pk))
    return a * 10 ** (g / 20)

def varispeed(a, rate):
    if rate == 1: return a
    n = len(a); m = int(n / rate)
    x = np.arange(m) * rate
    return np.stack([np.interp(x, np.arange(n), a[:, c]) for c in range(2)], 1)

def speed_ramp(a, r0, r1, dur):
    """play at rate r0 ramping to r1 over `dur` seconds of output (engine spin-down)."""
    m = int(dur * SR)
    r = np.linspace(r0, r1, m)
    x = np.cumsum(r); x = x[x < len(a) - 1]
    return np.stack([np.interp(x, np.arange(len(a)), a[:, c]) for c in range(2)], 1)

def filt(a, hp=None, lp=None):
    if hp: a = signal.sosfilt(signal.butter(2, hp, 'hp', fs=SR, output='sos'), a, axis=0)
    if lp: a = signal.sosfilt(signal.butter(2, lp, 'lp', fs=SR, output='sos'), a, axis=0)
    return a

_IR = {}
def ir(kind):
    if kind in _IR: return _IR[kind]
    spec = {'garage': (1.9, 0.018, 5000), 'alley': (0.9, 0.008, 7000),
            'street': (0.5, 0.006, 8000), 'hall': (2.6, 0.03, 4000)}[kind]
    rt, pre, lpf = spec
    rng = np.random.default_rng(7)
    n = int(SR * rt * 1.2); t = np.arange(n) / SR
    decay = np.exp(-6.91 * t / rt)
    h = rng.standard_normal((n, 2)) * decay[:, None]
    h = filt(h, hp=120, lp=lpf)
    h = np.vstack([np.zeros((int(pre * SR), 2)), h])
    h /= np.sqrt((h ** 2).sum(axis=0, keepdims=True))
    _IR[kind] = h
    return h

def reverb(a, kind, wet):
    h = ir(kind)
    tail = np.zeros((len(h), 2))
    x = np.vstack([a, tail])
    y = np.stack([signal.fftconvolve(x[:, c], h[:, c])[:len(x)] for c in range(2)], 1)
    return x + wet * y

def pan(a, p0, p1=None):
    p1 = p0 if p1 is None else p1
    p = np.linspace(p0, p1, len(a))
    th = (p + 1) * np.pi / 4
    return a * np.stack([np.cos(th), np.sin(th)], 1) * np.sqrt(2)

def fades(a, fi, fo):
    n = len(a)
    i = min(int(fi * SR), n); o = min(int(fo * SR), n)
    if i > 0: a[:i] *= np.linspace(0, 1, i)[:, None] ** 2
    if o > 0: a[n - o:] *= np.linspace(1, 0, o)[:, None] ** 2
    return a

def anchor_time(a, anchor):
    if anchor in (None, 'start'): return 0.0
    if anchor == 'onset':
        e = env(a, 0.005); pk = e.max()
        return np.argmax(e > pk * 10 ** (-24 / 20)) * 0.005
    if anchor == 'peak': return np.argmax(env(a, 0.01)) * 0.01
    return float(anchor)

def looped(a, length, xf=0.08):
    """tile a loop to at least `length` samples with short crossfades."""
    if len(a) >= length: return a
    x = int(xf * SR); out = a.copy()
    while len(out) < length:
        seg = a.copy()
        r = np.linspace(0, 1, x)[:, None]
        out[-x:] = out[-x:] * (1 - r) + seg[:x] * r
        out = np.vstack([out, seg[x:]])
    return out

class Mix:
    def __init__(self, dur):
        self.dur = dur; self.n = int(round(dur * SR))
        self.buf = np.zeros((self.n, 2)); self.log = []

    def _write(self, a, start_s):
        i0 = int(round(start_s * SR))
        if i0 < 0: a = a[-i0:]; i0 = 0
        i1 = min(self.n, i0 + len(a))
        if i1 > i0: self.buf[i0:i1] += a[:i1 - i0]

    def _proc(self, a, gain, rate, hp, lp, p, rev, wet):
        a = varispeed(a, rate)
        a = filt(a, hp, lp)
        if p is not None: a = pan(a, *(p if isinstance(p, tuple) else (p,)))
        if rev: a = reverb(a, rev, wet)
        return a * 10 ** (gain / 20)

    def hit(self, name, t, take=None, anchor='onset', gain=0, src=None, maxdur=None,
            fi=0.003, fo=0.06, rate=1.0, hp=None, lp=None, p=None, rev=None, wet=0.25, ramp=None):
        """one-shot: `anchor` point of the clip lands exactly on timeline time t."""
        a = norm(load(pick(name, take)))
        if src: a = a[int(src[0] * SR):int((src[0] + src[1]) * SR)]
        if ramp: a = speed_ramp(a, *ramp)
        at = anchor_time(varispeed(a, rate), anchor)
        if maxdur: a = a[:int(maxdur * rate * SR)]
        a = fades(a.copy(), fi, fo)
        a = self._proc(a, gain, rate, hp, lp, p, rev, wet)
        self._write(a, t - at)
        self.log.append((round(t, 3), name, take, gain))

    def bed(self, name, t0, t1, take=None, gain=0, base=None, fi=0.012, fo=0.012, rate=1.0,
            hp=None, lp=None, p=None, rev=None, wet=0.25):
        """continuous layer from t0..t1; segments sharing `base` read one continuous source."""
        a = norm(load(pick(name, take)), target=-20, ceiling=0)
        base = t0 if base is None else base
        need = int((t1 - base) * rate * SR) + SR
        a = looped(a, need)
        s = int((t0 - base) * rate * SR)
        a = a[s:s + int((t1 - t0) * rate * SR) + 1]
        a = fades(a.copy(), fi, fo)
        a = self._proc(a, gain, rate, hp, lp, p, rev, wet)
        a = a[:int((t1 - t0) * SR) + (len(ir(rev)) if rev else 0)]
        self._write(a, t0)
        self.log.append((round(t0, 3), name + ' [bed]', take, gain))

    def accents(self, cuts, gain=-13, lp=320):
        """quiet sub thump exactly on each picture cut (onset-anchored), rotating takes."""
        for i, c in enumerate(cuts):
            self.hit('sh_bass_impact', c, take=i % 3, anchor='onset', gain=gain - (i % 2) * 2,
                     lp=lp, maxdur=0.7, fo=0.35, fi=0.0)

    def master(self, out_wav, lufs=-14.0, ceiling_db=-1.5, comp_thr=-16, ratio=2.5):
        x = filt(self.buf, hp=28)
        # glue compressor
        lvl = np.sqrt(signal.lfilter([1 - np.exp(-1 / (0.03 * SR))], [1, -np.exp(-1 / (0.03 * SR))],
                                     (x ** 2).max(axis=1)) + 1e-12)
        ldb = 20 * np.log10(lvl)
        gr = np.minimum(0, (comp_thr - ldb) * (1 - 1 / ratio))
        gr = signal.lfilter([1 - np.exp(-1 / (0.06 * SR))], [1, -np.exp(-1 / (0.06 * SR))], gr)
        x = x * 10 ** (gr / 20)[:, None]
        # loudness to target (measure, gain), then lookahead peak limiter
        tmp = out_wav + '.tmp.wav'; write_wav(tmp, x)
        i = measure_lufs(tmp); os.remove(tmp)
        g = lufs - i
        for _ in range(3):                      # limiting costs loudness: re-measure and re-aim
            y = limiter(x * 10 ** (g / 20), 10 ** (ceiling_db / 20))
            write_wav(tmp, y); i2 = measure_lufs(tmp); os.remove(tmp)
            if abs(i2 - lufs) < 0.15: break
            g += lufs - i2
        x = y
        x[-int(0.01 * SR):] *= np.linspace(1, 0, int(0.01 * SR))[:, None]
        write_wav(out_wav, x)
        return measure_lufs(out_wav, full=True)

def limiter(x, ceil, look=0.004, rel=0.06):
    # true-peak-aware: detect peaks on a 4x oversampled copy, take the worst of each 4 samples
    up = signal.resample_poly(x, 4, 1, axis=0)
    pk = np.abs(up).max(axis=1)
    pk = pk[:len(x) * 4].reshape(-1, 4).max(axis=1)
    pk = np.maximum(pk, np.abs(x).max(axis=1))
    g0 = np.minimum(1.0, ceil / (pk + 1e-12))
    L = int(look * SR)
    g = minimum_filter1d(g0, size=2 * L + 1, origin=-L)         # look ahead
    g = minimum_filter1d(g, size=int(rel * SR))                  # hold
    g = uniform_filter1d(g, size=L)                              # smooth ramps
    g = np.minimum(g, minimum_filter1d(g0, 3))
    return x * g[:, None]

def write_wav(path, x):
    from scipy.io import wavfile
    wavfile.write(path, SR, x.astype(np.float32))

def measure_lufs(path, full=False):
    r = subprocess.run([FF, '-hide_banner', '-nostats', '-i', path, '-af', 'ebur128=peak=true', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    i = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', r)[-1])
    if not full: return i
    tp = re.findall(r'Peak:\s+(-?[\d.]+) dBFS', r)
    lra = re.findall(r'LRA:\s+(-?[\d.]+) LU', r)
    return dict(I=i, TP=float(tp[-1]) if tp else None, LRA=float(lra[-1]) if lra else None)

def mux(video, wav, out):
    subprocess.run([FF, '-v', 'error', '-y', '-i', video, '-i', wav, '-map', '0:v', '-map', '1:a',
                    '-c:v', 'copy', '-tag:v', 'hvc1', '-c:a', 'aac', '-b:a', '320k', '-ar', '48000',
                    '-movflags', '+faststart', '-shortest', out], check=True)
