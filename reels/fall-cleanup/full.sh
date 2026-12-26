#!/bin/bash
# full.sh OUTDIR : draws every frame, three at a time. Finished frames are skipped, so it can be started again.
S=/tmp/claude-0/s/371896340450/scratchpad; cd $(dirname $0); mkdir -p $1
printf '%s\n' "5 0 31 .6" "5 31 62 .6" "6 0 46 .6" "7 0 43 .6" "6 46 91 .6" "7 43 86 .6" "4 0 58 .6" "3 0 48 .5" "3 48 96 .5" "1 0 41 .5" "1 41 82 .5" "2 0 41 .5" "2 41 82 .5" | xargs -P3 -L1 bash -c $S'/bl/bin/python render_ad.py '$1' $0 $1 $2 1 $3 8 2>&1 | grep --line-buffered -E "^BUILD|^FRAME|Error|, line "'
echo ALLDONE $(ls $1 | wc -l)
