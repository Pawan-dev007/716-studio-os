#!/usr/bin/env bash
# Renders every frame, then builds film.mp4. Safe to stop and run again: finished frames are kept.
#   BL=/path/to/python-with-bpy ./render.sh        (pip install bpy==5.2.6, Python 3.13)
#   PCT=100 SPP=24 ./render.sh                     full HD, for a machine with a graphics card
cd "$(dirname "${BASH_SOURCE[0]}")"; export BL="${BL:-python3}" PCT="${PCT:-67}" SPP="${SPP:-}" JOBS="${JOBS:-4}"; mkdir -p renders/frames renders/text renders/log
job() { local s=${SPP:-$3}; "$BL" film.py $1 --part $2 --pct $PCT --spp $s --threads 1 > renders/log/$1_${2%/*}.txt 2>&1; echo "$(date +%T) $1 $2 exit $?"; }; export -f job
txt() { "$BL" film.py $1 --text --frames $2 --threads 1 --out renders/text > renders/log/text_$1.txt 2>&1; echo "text $1 exit $?"; }; export -f txt
printf '%s\n' "s1 0,26,27,28,29,30,31,32" "s3 5,6,7,8,9,10,11,12,13,14,15,16" "s5 4,5,6,7,8,9,10,11,12,13,14,15" "s6 33,34,35,36,37,38,39,40,41,42,43,44" | xargs -P"$JOBS" -L1 bash -c 'txt $0 $1'
for s in "s1 6 8" "s2 3 8" "s5 5 8" "s3 3 6" "s4 3 6" "s6 5 6"; do set -- $s; for i in $(seq 0 $(($2 - 1))); do echo "$1 $i/$2 $3"; done; done | xargs -P"$JOBS" -L1 bash -c 'job $0 $1 $2'
echo "frames: $(ls renders/frames/*.png | wc -l)"
