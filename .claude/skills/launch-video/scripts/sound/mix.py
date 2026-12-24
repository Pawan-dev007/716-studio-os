#!/usr/bin/env python3
"""Cue-driven launch-film mix. Reads <project>/cues.json and index.html (duration), builds a 126 BPM
Apple Loops bed (filtered intro -> drop -> optional hard stop) + mapped UI SFX, masters to -14 LUFS / -1.5 dBTP
and muxes onto renders/silent.mp4.
usage: mix.py <project-dir> [--bed bright|dark|warm|pulse|airy] [--out file.mp4] [--bpm 126]
cues.json: {"drop": sec, "stop": sec|null, "cues": [{"t": sec, "s": type, "g": dB?}]}
"""
import sys, os, glob, math, json, re, argparse, subprocess
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from sdlib import load, SR, FF
from mixlib import Mix, norm, varispeed, filt, fades, anchor_time
import beds as synth

UI = os.path.expanduser("~/.claude/skills/media-use/audio/assets/sfx")
LOOPS = "/Library/Audio/Apple Loops/Apple/02 Electro House"
BEDS = {   # pad, beat, bass, topper (key-matched Electro House loops, 126 BPM)
    "bright": ("Lightspeed Lead Layers", "Deep Cycles Beat", "Gene Sequence Bass", "Sizzle Cymbal Beat"),
    "dark":   ("Hit the Lights Layers", "Tight Tech Beat", "Complex Loop Bass", "Sizzle Cymbal Beat"),
    "warm":   ("Mass Appeal Layers 01", "Disco Core Beat", "Melodic Silk Bass", "Small Shaker Beat"),
    "pulse":  ("Gold Disc Synth Layers", "Progressive Beat", "Megaton Pitch Bass", "Small Shaker Beat"),
    "airy":   ("Luminosity Synth Layers", "Small Shaker Beat", "Melodic Silk Bass", None),
}
MAP = {  # cue -> (sample, default dB, anchor, extra)
    "whoosh": ("whoosh-short", -12, "peak", {}), "whoosh_fast": ("sh_whoosh_fast", -10, "peak", {}),
    "whoosh_airy": ("sh_whoosh_airy", -11, "peak", {}), "whoosh_heavy": ("sh_whoosh_heavy", -10, "peak", {}),
    "passby": ("sh_passby_air", -11, "peak", {}), "pop": ("pop", -13, "onset", {}), "click": ("click", -5, "onset", {}),
    "click_soft": ("click-soft", -12, "onset", {}), "key": ("key-press", -13, "onset", {}), "ping": ("ping", -9, "onset", {}),
    "chime": ("chime", -11, "onset", {}), "sparkle": ("sparkle", -12, "onset", {}), "impact": ("impact-bass-2", -4, "onset", {}),
    "impact_soft": ("impact-bass-1", -9, "onset", {}), "riser_peak": ("sh_riser", -11, "peak", {}),
    "glitch": ("glitch-1", -14, "onset", {"maxdur": 0.25}), "notification": ("notification", -12, "onset", {}),
    "swipe": ("whoosh-short", -13, "onset", {}), "scrape": ("scrape", -12, "onset", {}), "clang": ("clang", -12, "onset", {}),
}
ap = argparse.ArgumentParser(); ap.add_argument("proj"); ap.add_argument("--bed", default="bright")
ap.add_argument("--out"); ap.add_argument("--bpm", type=float, default=126)
a = ap.parse_args()
B = 60 / a.bpm; LOOP_RATE = 7.57 / (16 * (60 / 126))
html = open(os.path.join(a.proj, "index.html")).read()
DUR = float(re.search(r'id="root"[^>]*data-duration="([\d.]+)"', html).group(1))

def sfx_path(name, take=0):
    p = f"{UI}/{name}.mp3"
    if os.path.exists(p): return p
    ts = sorted(glob.glob(f"{HERE}/sfx/{name}__*.mp3")); return ts[take % len(ts)]
def hit(m, name, t, gain, anchor="onset", take=0, maxdur=None):
    s = norm(load(sfx_path(name, take)))
    if maxdur: s = s[: int(maxdur * SR)]
    at = anchor_time(s, anchor); s = fades(s.copy(), 0.003, 0.06)
    m._write(m._proc(s, gain, 1.0, None, None, None, None, 0.25), t - at)
def span(m, name, t0, t1, gain):
    s = norm(load(sfx_path(name))); n = int(max(0.05, t1 - t0) * SR)
    if len(s) < n: s = np.tile(s, (n // len(s) + 1, 1))
    m._write(fades(s[:n].copy(), 0.01, 0.04) * 10 ** (gain / 20), t0)
def bed(m, loop, t0, t1, gain, hp=None, lp=None, fi=0.012, fo=0.012):
    if loop is None or t1 <= t0: return
    if isinstance(loop, str):
        s = norm(load(f"{LOOPS}/{loop}.caf"), target=-20, ceiling=0)
        if abs(len(s) / SR - 7.57) < 0.05: s = varispeed(s, LOOP_RATE)
    else: s = norm(loop, target=-20, ceiling=0)
    s = np.tile(s, (int(math.ceil(t1 * SR / len(s))) + 1, 1))[int(t0 * SR): int(t1 * SR)]
    m._write(fades(filt(s, hp, lp).copy(), fi, fo) * 10 ** (gain / 20), t0)
snap = lambda t: round(t / B) * B

cfg = json.load(open(os.path.join(a.proj, "cues.json")))
drop = snap(cfg.get("drop") or 10 * B); stop = cfg.get("stop"); stop = snap(stop) if stop else DUR
m = Mix(DUR)
if os.path.isdir(LOOPS): pad, beat, bass, top = BEDS[a.bed]
else:                                   # no Apple Loops (Linux / cloud): synthesise the same four stems
    print("bed: synthesised", a.bed); pad, beat, bass, top = (synth.stem(a.bed, k, a.bpm) for k in ("pad", "beat", "bass", "top"))
    if a.bed == "airy": top = None
bed(m, pad, 0, drop, -4, lp=1500, fi=0.25); bed(m, pad, drop, DUR, -4, fo=0.6)
bed(m, beat, min(drop, 8 * B), drop, -10, hp=420)
bed(m, beat, drop, stop, -5, fo=0.02 if stop < DUR else 0.5); bed(m, bass, drop, stop, -8, fo=0.02 if stop < DUR else 0.5)
if top is not None: bed(m, top, drop + 16 * B, stop, -13, hp=2500, fo=0.5)
cues = sorted(cfg.get("cues", []), key=lambda c: c["t"]); cuts, last, typing = [], {}, None
for c in cues:
    s, t = c["s"], float(c["t"])
    if s == "typing_start": typing = t; continue
    if s == "typing_end":
        if typing is not None: span(m, "typing", typing, t, c.get("g", -11)); typing = None
        continue
    if s not in MAP or (s in last and t - last[s] < 0.035): continue
    last[s] = t; name, g, anchor, ex = MAP[s]
    hit(m, name, t, c.get("g", g), anchor=anchor, take=len(cuts) % 3, **ex)
    if s.startswith("whoosh") or s == "passby": cuts.append(t)
hit(m, "impact-bass-2", drop, -5); m.accents(cuts, gain=-16)
rd = os.path.join(a.proj, "renders"); os.makedirs(rd, exist_ok=True); wav = os.path.join(rd, "mix.wav")
print(len(cues), "cues ->", m.master(wav, lufs=-14.0, ceiling_db=-1.5))
silent = os.path.join(rd, "silent.mp4"); out = a.out or os.path.join(rd, os.path.basename(os.path.abspath(a.proj)) + ".mp4")
if os.path.exists(silent):
    subprocess.run([FF, "-v", "error", "-y", "-i", silent, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac",
                    "-b:a", "320k", "-ar", "48000", "-movflags", "+faststart", "-shortest", out], check=True)
    print("muxed", out)
