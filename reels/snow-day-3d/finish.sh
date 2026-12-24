#!/usr/bin/env bash
# frames + caption layer + score -> film.mp4 and cover.jpg
set -euo pipefail; cd "$(dirname "${BASH_SOURCE[0]}")"; BL="${BL:-python3}"; R=renders; rm -rf $R/seq; mkdir -p $R/seq
"$BL" - <<'PY'
import os, re
S = dict(re.findall(r"(s\d)=([\d.]+)", next(l for l in open('film.py') if l.startswith('SHOTS')))); k = 0; blank = None
from PIL import Image
Image.new('RGBA', (1080, 1920), (0, 0, 0, 0)).save('renders/seq/blank.png')
import numpy as np
from PIL import ImageFilter
def outlined(src, dst, r=9):
    im = np.asarray(Image.open(src).convert('RGBA')).astype('f') / 255; c = np.clip((im[..., 0] * im[..., 3] - .08) / .80, 0, 1); soft = Image.fromarray((c * 255).astype('u1')).filter(ImageFilter.GaussianBlur(r))
    g = np.clip((np.asarray(soft).astype('f') / 255 - .045) * 14, 0, 1); a = np.maximum(c, g); w = (c / np.maximum(a, 1e-4))[..., None]; rgb = w * np.array([1, 1, 1]) + (1 - w) * np.array([.043, .18, .07]); Image.fromarray((np.dstack([rgb, a]) * 255).round().astype('u1'), 'RGBA').save(dst)
os.makedirs('renders/text2', exist_ok=True)
for n in os.listdir('renders/text'): outlined('renders/text/' + n, 'renders/text2/' + n)
for s, d in S.items():
    n = round(float(d) * 24); T = sorted(int(f[5:9]) for f in os.listdir('renders/text') if f.startswith(f't_{s}_'))
    for f in range(n):
        p = f'../frames/{s}_{f:04d}.png'; assert os.path.exists('renders/seq/' + p), p; os.symlink(p, f'renders/seq/f_{k:04d}.png')
        past = [t for t in T if t <= f]; q = f'../text2/t_{s}_{past[-1]:04d}.png' if past else 'blank.png'; os.symlink(q, f'renders/seq/t_{k:04d}.png'); k += 1
print(k, 'frames', k / 24, 's')
PY
"$BL" sound.py $R/raw.wav
G=$(ffmpeg -hide_banner -nostats -i $R/raw.wav -af ebur128 -f null - 2>&1 | awk '/I:/{i=$2} END{print -14-i}')
ffmpeg -v error -y -framerate 24 -i $R/seq/f_%04d.png -framerate 24 -i $R/seq/t_%04d.png -i $R/raw.wav -filter_complex \
 "[0:v]scale=1080:1920:flags=lanczos,unsharp=5:5:0.45:3:3:0,format=gbrp[v];[1:v]format=gbrap[t];[v][t]overlay=format=gbrp,noise=alls=2:allf=t,format=yuv420p[o];[2:a]volume=${G}dB,alimiter=limit=0.79:level=false[a]" \
 -map "[o]" -map "[a]" -c:v libx264 -preset slow -crf 16 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -ar 48000 -movflags +faststart -shortest film.mp4
ffmpeg -v error -y -ss 15.9 -i film.mp4 -frames:v 1 -q:v 2 cover.jpg; ls -la film.mp4 cover.jpg
