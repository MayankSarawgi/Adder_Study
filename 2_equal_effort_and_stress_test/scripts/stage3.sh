#!/bin/bash
cd /home/user/w; while pgrep -x gw64 >/dev/null; do sleep 3; done
N=wd/sk_64; g=$(grep -H "check OK" $N.g*.log | sed -E 's/:.* mos ([0-9]+) .*/ \1/' | sort -k2n | head -1 | cut -d' ' -f1); sed "s/\bmodule x\b/module sk_64/; s,^// x:,// sk_64:," ${g%.log}.v > rtl/sk_64.v; head -1 rtl/sk_64.v
./fair.sh sk 2; ./addfair.sh sk 2 sk_fair2; ./fair.sh sk 3; ./addfair.sh sk 3 sk_fair3
./width.sh 64 jump ev2 0,2,8,22,44,62 0 4.0; ./width.sh 64 hc hc none 1 4.0; ./width.sh 64 free ev2 none 0 4.0
echo STAGE3_DONE
