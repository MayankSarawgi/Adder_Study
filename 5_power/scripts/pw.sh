#!/bin/bash
# measure each layout as soon as it is rebuilt and confirmed identical
cd /home/user/w; mkdir -p out/main out/done
MAIN=" jump_14_8_b jump_14_8_a jump_10_12_a jump_10_12_b hybrid_small hybrid_fast sk_sized ks_sized hc_sized bk_sized "
while [ $(ls out/done | wc -l) -lt 208 ]; do n=0
 while read k u; do t=${k}_$u; [ -s keep/$t/ok ] && [ ! -e out/done/$t ] || continue; n=1; touch out/done/$t
  P=5; case $k in addm_ripple|smallest|tiny|step_4) P=25;; esac
  sim/power.sh $k $u random $P 5000 avg out/main; [[ "$MAIN" == *" $k "* ]] && sim/power.sh $k $u small $P 5000 avg out/main
 done < queue; [ $n = 0 ] && sleep 5; done
