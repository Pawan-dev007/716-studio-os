#!/usr/bin/env bash
# builds renders/page/ (index.html + media/) from posts.json and out/, ready to publish as the content calendar
set -euo pipefail
H="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"; P="$H/renders/page"; mkdir -p "$P/media"; cd "$H"
python3 - "$H" "$P" <<'PY'
import sys; h,p=sys.argv[1:]; s=open(h+'/page/template.html').read(); j=open(h+'/posts.json').read().strip().replace('<','\\u003c'); assert '/*POSTS*/[]' in s; open(p+'/index.html','w').write(s.replace('/*POSTS*/[]',j))
PY
enc() { ffmpeg -v error -y -i "$1" -c:v libx264 -preset medium -crf 21 -maxrate 8M -bufsize 12M -pix_fmt yuv420p -c:a aac -b:a 160k -movflags +faststart "$P/media/$2.mp4"; }
enc ../put-the-shovel-down/film.mp4 pilot; enc ../one-crew-all-year/film.mp4 finale
ffmpeg -v error -y -ss 6.9 -i ../put-the-shovel-down/film.mp4 -frames:v 1 -q:v 3 "$P/media/pilot.jpg"; ffmpeg -v error -y -ss 19 -i ../one-crew-all-year/film.mp4 -frames:v 1 -q:v 3 "$P/media/finale.jpg"
for f in out/day??.mp4; do b="$(basename "$f" .mp4)"; cp "$f" "$P/media/"; cp "out/$b-cover.jpg" "$P/media/$b.jpg"; done; cp out/tip?.jpg "$P/media/"
for f in "$P"/media/[!s]*.jpg; do ffmpeg -v error -y -i "$f" -vf "scale=300:-2" -q:v 4 "$P/media/s-$(basename "$f")"; done; du -sh "$P"; ls -la "$P/media" | awk '{print $5,$9}'
