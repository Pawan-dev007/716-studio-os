"""python audio.py analyze  -> work/timing.json  (HIT, beats, end-card beat)
   python audio.py master   -> work/master.wav   (-14 LUFS, true peak <= -1 dB, 19 s)"""
import json
import re
import subprocess
import sys
import numpy as np
import librosa
import soundfile as sf
import settings as S
from tools import FFMPEG

SRC = S.MUSIC_FILE if S.MUSIC_FILE.exists() else S.WORK / "music.mp3"


def analyze():
    y, sr = librosa.load(SRC, sr=22050, mono=True)
    hop = 256
    on = librosa.onset.onset_strength(y=y, sr=sr, hop_length=hop)
    t = librosa.times_like(on, sr=sr, hop_length=hop)
    # the main hit: strongest onset, weighted by the jump in level it causes
    rms = librosa.feature.rms(y=y, frame_length=2048, hop_length=hop)[0][:len(on)]
    n = int(0.6 * sr / hop)
    jump = np.array([rms[i:i + n].mean() - rms[max(0, i - n):i + 1].mean() for i in range(len(on))])
    score = on / on.max() * np.clip(jump, 0, None)
    score[(t < 6) | (t > 10.5)] = 0
    hit = float(t[score.argmax()])
    tempo, beats = librosa.beat.beat_track(onset_envelope=on, sr=sr, hop_length=hop, units="time")
    late = [float(b) for b in beats if b > hit + 0.25]
    s = np.interp(late, t, on)
    near = [(b, v) for b, v in zip(late, s) if 14.0 <= b <= 16.2]
    end = max(near, key=lambda q: q[1] / on.max() - 1.0 * abs(q[0] - 15))[0] if near else 15.0
    info = dict(hit=hit, beats=late, end=round(end * S.FPS) / S.FPS,
                tempo=float(np.atleast_1d(tempo)[0]), duration=len(y) / sr)
    (S.WORK / "timing.json").write_text(json.dumps(info, indent=1))
    print(json.dumps(info))


def loudness(path):
    r = subprocess.run([FFMPEG, "-hide_banner", "-i", str(path), "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    r = r[r.rindex("Summary"):]
    return float(re.search(r"I:\s+(-?[\d.]+)", r)[1]), float(re.search(r"Peak:\s+(-?[\d.]+)", r)[1])


def master():
    hit = json.loads((S.WORK / "timing.json").read_text())["hit"]
    y, sr = librosa.load(SRC, sr=48000, mono=False)
    y = np.atleast_2d(y)
    y = np.repeat(y, 2, 0) if len(y) == 1 else y[:2]
    n = S.SECONDS * sr
    y = np.pad(y, ((0, 0), (0, max(0, n - y.shape[1]))))[:, :n]
    db = lambda a: 20 * np.log10(np.sqrt((a ** 2).mean()) + 1e-9)
    h = int(hit * sr)
    t = np.arange(n) / sr
    # Lift the intro to 9 dB under the main section. The boost eases off before the hit so the hit still lands.
    boost = np.clip(db(y[:, h:h + 6 * sr]) - 9 - db(y[:, :int(h * .8)]), 0, 14)
    g = boost * (1 - np.clip((t - (hit - 2.0)) / 1.9, 0, 1))
    y = y * 10 ** (g / 20) * np.clip((S.SECONDS - t) / 1.0, 0, 1) * np.clip(t / 0.02, 0, 1)
    pre, out = S.WORK / "premaster.wav", S.WORK / "master.wav"
    sf.write(pre, y.T, sr, subtype="FLOAT")
    gain = -14 - loudness(pre)[0]
    for _ in range(6):
        subprocess.run([FFMPEG, "-y", "-v", "error", "-i", str(pre), "-af",
                        f"volume={gain}dB,aresample=192000,alimiter=limit=0.83:attack=4:release=80:level=false,"
                        "aresample=48000", "-c:a", "pcm_s24le", str(out)], check=True)
        lufs, peak = loudness(out)
        if abs(lufs + 14) < 0.15:
            break
        gain += -14 - lufs
    print(f"intro boost {boost:.1f} dB, {lufs} LUFS, true peak {peak} dB")


if __name__ == "__main__":
    {"analyze": analyze, "master": master}[sys.argv[1]]()
