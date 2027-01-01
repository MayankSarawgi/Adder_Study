#!/bin/bash
cd /home/user/w; for s in 4 5 6; do ./fair.sh sk $s; ./addfair.sh sk $s sk_fair$s; done; until [ $(pgrep -xc xargs) = 0 ]; do sleep 3; done
for u in 41 42 43 44 45 46 47 48; do for s in 4 5 6; do echo "fair_sk_fair${s}_$u sk_fair$s rtl/sk_fair$s.v $u 3.6"; done; done > qF; xargs -a qF -P4 -L1 ./one.sh; echo STAGE4_DONE
