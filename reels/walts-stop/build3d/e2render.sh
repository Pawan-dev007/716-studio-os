#!/bin/bash
# e2render.sh : renders every frame of episode 2 in two queues. frames that already exist are skipped by starting after them
cd /tmp/claude-0/s/371896340450/scratchpad/tsg; B=$PWD/../bl/bin/python
go(){ d=ep2f/$3; n=$(ls $d | grep -c png); [ $n -lt $4 ] && nice -n 2 $B $1 $2 $PWD/$d/f 576 1024 12 $n $4 >> ep2f/$3.log 2>&1; }
( go e2s4.py x s3b 176; go e2s3.py x s3a 76; go e2s5.py x s5 84 ) &
( go e2s1.py a s1a 96; go e2s1.py b s1b 100; go e2s2.py x s2 88 ) &
wait; echo finished
