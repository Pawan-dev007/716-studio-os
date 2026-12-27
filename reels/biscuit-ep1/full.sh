#!/bin/bash
# full.sh OUTDIR [shots, e.g. '2|6|7'] : draws every frame, three jobs at a time. Finished frames are skipped, so it can be started again.
S=/tmp/claude-0/s/371896340450/scratchpad; cd $(dirname $0); mkdir -p $1
JOBS=$(python3 - <<'P'
for s, n in {1: 144, 2: 144, 3: 120, 4: 111, 5: 130, 6: 106, 7: 125, 8: 106, 9: 130, 10: 111, 11: 63, 12: 96, 13: 212}.items():
    for a in range(0, n, 72): print(s, a, min(n, a + 72), .55)
P
)
echo "$JOBS" | grep -E "^(${2:-.*}) " | xargs -P${J:-3} -L1 bash -c $S'/bl/bin/python render1.py '$1' $0 $1 $2 1 $3 8 2>&1 | grep --line-buffered -E "^BUILD|^FRAME|Error|, line "'
echo ALLDONE $(ls $1 | wc -l)
