#!/bin/bash
cd /home/user/w; until [ -e fair/bk_1.done ]; do sleep 5; done
for a in "16 sk sk none 1 2.95" "16 free ev2 none 0 2.95" "16 jump ev2 0,2,8,14 0 2.95" "64 sk sk none 1 4.0" "64 hc hc none 1 4.0" "64 ks ks none 1 4.0" "64 free ev2 none 0 4.0" "64 jump ev2 0,2,8,22,44,62 0 4.0"; do ./width.sh $a; done
./fair.sh sk 2; ./fair.sh sk 3
echo STAGE2_DONE
