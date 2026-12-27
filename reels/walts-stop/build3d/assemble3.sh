#!/bin/bash
# assemble3.sh OUT : puts episode 3 together. needs ep3f/* frames, ov3/*.png, caps3.json, ep3.wav
set -e; cd /tmp/claude-0/s/371896340450/scratchpad/tsg; U="scale=1080:1920:flags=lanczos,unsharp=5:5:.55:3:3:0"
IN=""; for d in ep3f/s1a ep3f/s1b ep3f/s2 ep3f/s3 ep3f/s3m ep3f/s3 ep3f/s4 ep3f/s5; do IN="$IN -framerate 24 -i $d/f%04d.png"; done
N=$(python3 -c "import json;print(len(json.load(open('caps3.json'))))"); OV="-loop 1 -framerate 24 -t 4 -i ov3/title.png -loop 1 -framerate 24 -t 2.5 -i ov3/end.png"; for i in $(seq 0 $((N-1))); do OV="$OV -loop 1 -framerate 24 -t 29 -i ov3/cap$i.png"; done
F=$(python3 - <<'P'
import json; L=json.load(open('caps3.json')); n=[62,58,114,47,50,50,74,139]; st=[0,0,0,0,0,47,0,0]; U="scale=1080:1920:flags=lanczos,unsharp=5:5:.55:3:3:0"; o=[]
for i,k in enumerate(n):
    g=f"[{i}:v]trim=start_frame={st[i]}:end_frame={st[i]+k},setpts=PTS-STARTPTS,{U}"
    o.append(g+f",format=yuv420p,setsar=1[v{i}]")
# the end card sits on the hat, blurred and darkened
o.append(f"[v7]split[v7a][v7b];[v7b]trim=start_frame=138:end_frame=139,setpts=PTS-STARTPTS,gblur=sigma=34,colorlevels=romax=.34:gomax=.42:bomax=.66,loop=loop=59:size=1,setpts=N/24/TB,fps=24,format=yuv420p[bg];[9:v]format=rgba,fade=in:st=0:d=.35:alpha=1[ec];[bg][ec]overlay=shortest=1,trim=end_frame=60,setpts=PTS-STARTPTS,format=yuv420p,setsar=1[v8]")
o.append("[v0][v1][v2][v3][v4][v5][v6][v7a][v8]concat=n=9:v=1,fps=24,noise=alls=3:allf=t[m0]"); o.append("[8:v]format=rgba,fade=in:st=.55:d=.5:alpha=1,fade=out:st=3.1:d=.5:alpha=1[t];[m0][t]overlay=0:-20:eof_action=pass[clean]"); o.append("[clean]split[p0][nocap];[nocap]null[nc]")
p="p0"
for i,c in enumerate(L): o.append(f"[{10+i}:v]format=rgba,fade=in:st={c['a']}:d=.12:alpha=1,fade=out:st={c['b']}:d=.15:alpha=1[k{i}];[{p}][k{i}]overlay=enable='between(t,{c['a']},{c['b']+.2})':eof_action=pass[p{i+1}]"); p=f"p{i+1}"
o.append(f"[{p}]format=yuv420p[out]"); o.append(f"[{10+len(L)}:a]volume=5dB,aresample=192000,alimiter=limit=0.80:attack=4:release=60:level=0,aresample=48000,asplit[a1][a2]"); import re; print(re.sub(r'([=:])\.(\d)',r'\g<1>0.\2',';'.join(o)))
P
)
X="-c:v libx264 -preset medium -crf 20 -c:a aac -b:a 192k -ar 48000 -movflags +faststart -t 27.25"
ffmpeg -nostdin -v error -y $IN $OV -i ep3.wav -filter_complex "$F" -map "[out]" -map "[a1]" $X "$1.mp4" -map "[nc]" -map "[a2]" $X "$1-no-captions.mp4"
