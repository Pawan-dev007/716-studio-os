#!/bin/bash
# full.sh OUTDIR [shots, e.g. '2|6|7'] : draws every frame, three jobs at a time. Finished frames are skipped, so it can be started again.
S=/tmp/claude-0/s/371896340450/scratchpad; cd $(dirname $0); mkdir -p $1
JOBS="1 0 65 .5
1 65 130 .5
2 0 111 .5
3 0 34 .5
4 0 58 .5
5 0 68 .5
6 0 77 .5
6 77 154 .5
7 0 77 .5
7 77 154 .5
8 0 48 .55
8 48 96 .55
9 0 44 .5
10 0 55 .55
10 55 110 .55
10 110 164 .55
11 0 53 .55
11 53 106 .55
12 0 63 .5
13 0 87 .55
14 0 53 .55
14 53 106 .55"
echo "$JOBS" | grep -E "^(${2:-.*}) " | xargs -P${J:-3} -L1 bash -c $S'/bl/bin/python render_snow.py '$1' $0 $1 $2 1 $3 8 2>&1 | grep --line-buffered -E "^BUILD|^FRAME|Error|, line "'
echo ALLDONE $(ls $1 | wc -l)
