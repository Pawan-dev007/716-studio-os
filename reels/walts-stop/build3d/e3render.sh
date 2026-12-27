#!/bin/bash
# e3render.sh : renders every frame of episode 3 in two queues, starting after the frames that already exist
cd /tmp/claude-0/s/371896340450/scratchpad/tsg; B=$PWD/../bl/bin/python
go(){ d=ep3f/$1; mkdir -p $d; n=$(ls $d | grep -c png); [ $n -lt $2 ] && nice -n 2 $B e3.py $1 $PWD/$d/f 576 1024 8 $n $2 >> ep3f/$1.log 2>&1; }
mkdir -p ep3f; ( go s5 139; go s1a 62 ) & ( go s2 114; go s3 97; go s3m 50; go s1b 58; go s4 74 ) & wait; echo finished; for d in ep3f/*/; do echo $d $(ls $d | wc -l); done
