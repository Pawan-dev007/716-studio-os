#!/bin/bash
# assemble2.sh OUT : puts episode 2 together. needs e2/* frames, ov2/*.png, caps2.json, ep2.wav
set -e; cd /tmp/claude-0/s/371896340450/scratchpad/tsg; U="scale=1080:1920:flags=lanczos,unsharp=5:5:.55:3:3:0"
IN=""; for d in ep2z/s1a ep2z/s1b ep2z/s2 ep2f/s3a ep2f/s3b2 ep2f/s5; do IN="$IN -framerate 24 -i $d/f%04d.png"; done
N=$(python3 -c "import json;print(len(json.load(open('caps2.json'))))"); OV="-loop 1 -framerate 24 -t 4 -i ov2/title.png -loop 1 -framerate 24 -t 2.5 -i ov2/end.png"; for i in $(seq 0 $((N-1))); do OV="$OV -loop 1 -framerate 24 -t 29 -i ov2/cap$i.png"; done
F=$(python3 - <<'P'
import json; L=json.load(open('caps2.json')); n=[96,100,88,76,176,84]; U="scale=1080:1920:flags=lanczos,unsharp=5:5:.55:3:3:0"; o=[]
for i,k in enumerate(n):
    g=f"[{i}:v]trim=end_frame={k},setpts=PTS-STARTPTS,{U}"
    o.append(g+f",format=yuv420p,setsar=1[v{i}]")
# the end card sits on the hat, blurred and darkened
o.append(f"[v5]split[v5a][v5b];[v5b]trim=start_frame=83:end_frame=84,setpts=PTS-STARTPTS,gblur=sigma=34,colorlevels=romax=.34:gomax=.42:bomax=.66,loop=loop=59:size=1,setpts=N/24/TB,fps=24,format=yuv420p[bg];[7:v]format=rgba,fade=in:st=0:d=.35:alpha=1[ec];[bg][ec]overlay=shortest=1,trim=end_frame=60,setpts=PTS-STARTPTS,format=yuv420p,setsar=1[v6]")
o.append("[v0][v1][v2][v3][v4][v5a][v6]concat=n=7:v=1,fps=24,noise=alls=3:allf=t[m0]"); o.append("[6:v]format=rgba,fade=in:st=.55:d=.5:alpha=1,fade=out:st=3.1:d=.5:alpha=1[t];[m0][t]overlay=0:-56:eof_action=pass[clean]"); o.append("[clean]split[p0][nocap];[nocap]null[nc]")
p="p0"
for i,c in enumerate(L): o.append(f"[{8+i}:v]format=rgba,fade=in:st={c['a']}:d=.12:alpha=1,fade=out:st={c['b']}:d=.15:alpha=1[k{i}];[{p}][k{i}]overlay=enable='between(t,{c['a']},{c['b']+.2})':eof_action=pass[p{i+1}]"); p=f"p{i+1}"
o.append(f"[{p}]format=yuv420p[out]"); o.append(f"[{8+len(L)}:a]volume=5dB,aresample=192000,alimiter=limit=0.80:attack=4:release=60:level=0,aresample=48000,asplit[a1][a2]"); import re; print(re.sub(r'([=:])\.(\d)',r'\g<1>0.\2',';'.join(o)))
P
)
X="-c:v libx264 -preset medium -crf 20 -c:a aac -b:a 192k -ar 48000 -movflags +faststart -t 28.3333"
ffmpeg -nostdin -v error -y $IN $OV -i ep2.wav -filter_complex "$F" -map "[out]" -map "[a1]" $X "$1.mp4" -map "[nc]" -map "[a2]" $X "$1-no-captions.mp4"
