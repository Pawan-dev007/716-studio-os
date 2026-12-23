#!/bin/bash
# ./make.sh <workDir>  captures both screens, composes the board in parallel parts, adds the sound, writes showcase.mp4
set -e; cd "$(dirname "$0")"; W=${1:?work folder}; mkdir -p "$W"; N=$(node -p 'const j=require("./journey.js");j.FPS*j.DUR'); P=4
if [ -z "$SKIP_CAPTURE" ]; then for d in desktop mobile; do node capture.js $d "$W/f/$d" 0 $((N/2)) & node capture.js $d "$W/f/$d" $((N/2)) $N & done; wait; fi
rm -f "$W/list.txt"; for i in $(seq 0 $((P-1))); do node compose.js "$W/f" "$W/p$i.mp4" $((N*i/P)) $((N*(i+1)/P)) & echo "file 'p$i.mp4'" >> "$W/list.txt"; done; wait
python3 sound.py "$W/s.wav"
ffmpeg -v error -y -f concat -safe 0 -i "$W/list.txt" -i "$W/s.wav" -c:v libx264 -preset slow -crf 18 -maxrate 14M -bufsize 28M -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -af volume=-1.5dB -c:a aac -b:a 256k -movflags +faststart showcase.mp4
ffmpeg -v error -y -ss 2.9 -i showcase.mp4 -frames:v 1 -q:v 2 cover.jpg
