#!/bin/bash
# t.sh DIR "shot frame" ... : quick half size test frames, two at a time
S=/tmp/claude-0/s/371896340450/scratchpad; D=$S/sq/$1; shift; mkdir -p $D
printf '%s\n' "$@" | xargs -P2 -L1 bash -c 'timeout 300 '$S'/bl/bin/python render.py '$D' $0 $1 $(($1+${2:-1})) ${3:-1} ${4:-.5} ${5:-8} 2>&1 | grep -E "^BUILD|^FRAME|Error|line "'
