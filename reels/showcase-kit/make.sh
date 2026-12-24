#!/bin/bash
# from a reel's folder: ../showcase-kit/make.sh <workDir>  captures both screens, composes the board in parallel parts, adds the sound, writes showcase.mp4
set -e; K="$(cd "$(dirname "$0")" && pwd)"; W=${1:?work folder}; mkdir -p "$W"; N=$(node -p 'const j=require(process.cwd()+"/journey.js");j.FPS*j.DUR'); P=4
export VDIR="$W/v"; mkdir -p "$VDIR"
for u in $(node -p '(require(process.cwd()+"/journey.js").VIDEOS||[]).join(" ")'); do f="$VDIR/$(basename "$u")"; [ -f "$f" ] || { curl -sSf -o "$VDIR/src" "$u"; ffmpeg -v error -y -i "$VDIR/src" -an -c:v libx264 -preset fast -crf 14 -g 1 -pix_fmt yuv420p -movflags +faststart "$f"; }; done   # every frame a key frame
if [ -z "$SKIP_CAPTURE" ]; then for d in desktop mobile; do node "$K/capture.js" $d "$W/f/$d" 0 $((N/2)) & node "$K/capture.js" $d "$W/f/$d" $((N/2)) $N & done; wait; fi
rm -f "$W/list.txt"; for i in $(seq 0 $((P-1))); do node "$K/compose.js" "$W/f" "$W/p$i.mp4" $((N*i/P)) $((N*(i+1)/P)) & echo "file 'p$i.mp4'" >> "$W/list.txt"; done; wait
python3 sound.py "$W/s.wav"
L=$(ffmpeg -hide_banner -nostats -i "$W/s.wav" -af ebur128=framelog=quiet -f null - 2>&1 | awk '/ I:/{print -14-$2}')   # to -14 LUFS
ffmpeg -v error -y -f concat -safe 0 -i "$W/list.txt" -i "$W/s.wav" -c:v libx264 -preset slow -crf 18 -maxrate 14M -bufsize 28M -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -af "volume=${L}dB" -c:a aac -b:a 256k -movflags +faststart showcase.mp4
ffmpeg -v error -y -ss $(node -p 'require(process.cwd()+"/journey.js").COVER||2.9') -i showcase.mp4 -frames:v 1 -vf scale=in_color_matrix=bt709:out_color_matrix=bt601:out_range=pc,format=yuvj444p -q:v 2 cover.jpg   # JPEG viewers expect bt601
