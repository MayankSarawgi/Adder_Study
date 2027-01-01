#!/bin/bash
cd /home/user/w; while pgrep -f '[x]args -a ql -P1' >/dev/null; do sleep 1; done
grep -q "^$1 " ql || echo "$@" >> ql
./full.sh "$@"
