#!/bin/bash
# t.sh DIR "shot frame [count] [step] [scale] [samples]" ... : quick test frames, two at a time
S=/tmp/claude-0/s/371896340450/scratchpad; D=$S/fc/$1; shift; mkdir -p $D; cd $(dirname $0)
printf '%s\n' "$@" | xargs -P${J:-3} -L1 bash -c 'timeout 400 '$S'/bl/bin/python render_ad.py '$D' $0 $1 $(($1+${2:-1})) ${3:-1} ${4:-.35} ${5:-6} 2>&1 | grep -E "^BUILD|^FRAME|Error|, line "'
