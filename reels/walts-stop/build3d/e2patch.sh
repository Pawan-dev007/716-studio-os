#!/bin/bash
# e2patch.sh : renders only the area around Walt again, with the snow pinned to his clothes, in two queues. resumes where it stopped
cd /tmp/claude-0/s/371896340450/scratchpad/tsg; B=$PWD/../bl/bin/python; export PATCH=1
go(){ d=ep2p/$3; n=$(ls $d | grep -c png); [ $n -lt $4 ] && nice -n 2 $B $1 $2 $PWD/$d/f 576 1024 12 $n $4 >> ep2p/$3.log 2>&1; }
( go e2s2.py x s2 88; go e2s1.py a s1a 96 ) &
( go e2s1.py b s1b 100 ) &
wait; echo finished
