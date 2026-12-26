#!/bin/bash
# full.sh OUT : draws all 720 frames in two queues. Safe to stop and start again.
# The three calm shots at 1120x630, the three fast blurred ones at 960x540, enlarged to 1280x720 in finish.py.
P=/tmp/claude-0/s/371896340450/scratchpad/bl/bin/python; O=$1; mkdir -p $O
( $P render.py $O 3 0 108 1 .875 8; $P render.py $O 2 0 96 1 .875 8; $P render.py $O 6 0 168 1 .875 8 ) > $O/a.log 2>&1 &
( $P render.py $O 4 0 132 1 .75 10; $P render.py $O 1 0 120 1 .75 10; $P render.py $O 5 0 96 1 .75 10 ) > $O/b.log 2>&1 &
wait; echo done > $O/done
