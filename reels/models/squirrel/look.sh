#!/bin/bash
# look.sh IN OUT : two clay strips, body and close-ups, at the same time
S=/tmp/claude-0/s/371896340450/scratchpad; export PYTHONPATH=$S/sq/lib; cd $(dirname $0)
$S/bl/bin/python clay.py $1 $2_1.png side front q3 back >/dev/null 2>&1 & $S/bl/bin/python clay.py $1 $2_2.png face faceside facefront hand >/dev/null 2>&1; wait
