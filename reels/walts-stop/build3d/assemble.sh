#!/bin/bash
# assemble.sh : puts episode 1 together. needs s1 s2 s3b s3a s4 s5 frames, ov/*.png, caps.json, ep1.wav
set -e; cd /tmp/claude-0/s/371896340450/scratchpad/tsg; U="scale=1080:1920:flags=lanczos,unsharp=5:5:.55:3:3:0"
IN=""; for d in s1 s2 s3b s3a s4 s5; do IN="$IN -framerate 24 -i $d/f%04d.png"; done
N=$(python3 -c "import json;print(len(json.load(open('caps.json'))))"); OV="-loop 1 -framerate 24 -t 4 -i ov/title.png -loop 1 -framerate 24 -t 2.5 -i ov/end.png"; for i in $(seq 0 $((N-1))); do OV="$OV -loop 1 -framerate 24 -t 29 -i ov/cap$i.png"; done
F=$(python3 - <<'P'
import json; L=json.load(open('caps.json')); n=[106,128,126,62,104,100]; U="scale=1080:1920:flags=lanczos,unsharp=5:5:.55:3:3:0"; o=[]
for i,k in enumerate(n):
    g=f"[{i}:v]trim=end_frame={k},setpts=PTS-STARTPTS,{U}"
    if i==1: g+=f",format=gbrp,split[q{i}a][q{i}b];[q{i}b]colorlevels=rimin=.62:gimin=.62:bimin=.62,gblur=sigma=26[q{i}c];[q{i}a][q{i}c]blend=all_mode=screen:all_opacity=.35"
    o.append(g+f",format=yuv420p,setsar=1[v{i}]")
# the end card sits on the house, blurred and darkened
o.append(f"[v3]split[v3a][v3b];[v3b]trim=start_frame=61:end_frame=62,setpts=PTS-STARTPTS,crop=810:1440:135:60,scale=1080:1920,gblur=sigma=15,colorlevels=romax=.42:gomax=.50:bomax=.72,loop=loop=59:size=1,setpts=N/24/TB,fps=24,format=yuv420p[bg];[7:v]format=rgba,fade=in:st=0:d=.35:alpha=1[ec];[bg][ec]overlay=shortest=1,trim=end_frame=60,setpts=PTS-STARTPTS,format=yuv420p,setsar=1[v6]")
o.append("[v0][v1][v2][v3a][v4][v5][v6]concat=n=7:v=1,fps=24,noise=alls=3:allf=t[m0]"); o.append("[6:v]format=rgba,fade=in:st=.55:d=.5:alpha=1,fade=out:st=3.1:d=.5:alpha=1[t];[m0][t]overlay=eof_action=pass[clean]"); o.append("[clean]split[p0][nocap];[nocap]null[nc]")
p="p0"
for i,c in enumerate(L): o.append(f"[{8+i}:v]format=rgba,fade=in:st={c['a']}:d=.12:alpha=1,fade=out:st={c['b']}:d=.15:alpha=1[k{i}];[{p}][k{i}]overlay=enable='between(t,{c['a']},{c['b']+.2})':eof_action=pass[p{i+1}]"); p=f"p{i+1}"
o.append(f"[{p}]format=yuv420p[out]"); o.append(f"[{8+len(L)}:a]loudnorm=I=-15:TP=-1.8:LRA=11,asplit[a1][a2]"); import re; print(re.sub(r'([=:])\.(\d)',r'\g<1>0.\2',';'.join(o)))
P
)
X="-c:v libx264 -preset medium -crf 20 -c:a aac -b:a 192k -ar 48000 -movflags +faststart -t 28.5833"
ffmpeg -nostdin -v error -y $IN $OV -i ep1.wav -filter_complex "$F" -map "[out]" -map "[a1]" $X "$1.mp4" -map "[nc]" -map "[a2]" $X "$1-no-captions.mp4"
