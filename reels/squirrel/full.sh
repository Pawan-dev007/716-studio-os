#!/bin/bash
# full.sh OUT : draws all 720 frames in two queues. Safe to stop and start again.
# Shots 5 and 6 at 960x540, the others at 832x468, enlarged to 1280x720 in finish.py.
P=/tmp/claude-0/s/371896340450/scratchpad/bl/bin/python; O=$1; mkdir -p $O
( $P render.py $O 4 0 96 1 .65 8; $P render.py $O 3 0 120 1 .65 8; $P render.py $O 6 0 156 1 .75 8 ) > $O/a.log 2>&1 &
( $P render.py $O 1 0 216 1 .65 8; $P render.py $O 2 0 72 1 .65 8; $P render.py $O 5 0 60 1 .75 8 ) > $O/b.log 2>&1 &
wait; echo done > $O/done
