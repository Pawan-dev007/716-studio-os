#!/bin/bash
# e2s3b.sh : the wave shot again in full, in two halves, each starting when a queue of e2patch.sh is free
cd /tmp/claude-0/s/371896340450/scratchpad/tsg; B=$PWD/../bl/bin/python
( until [ -f ep2p/s1b/f0099.png ]; do sleep 5; done; nice -n 2 $B e2s4.py x $PWD/ep2f/s3b2/f 576 1024 12 0 88 > ep2f/s3b2_a.log 2>&1 ) &
( until [ -f ep2p/s1a/f0095.png ]; do sleep 5; done; nice -n 2 $B e2s4.py x $PWD/ep2f/s3b2/f 576 1024 12 88 176 > ep2f/s3b2_b.log 2>&1 ) &
wait; echo finished
