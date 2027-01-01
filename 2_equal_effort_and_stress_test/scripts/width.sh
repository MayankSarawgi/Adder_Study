#!/bin/bash
# width.sh bits name start spine|none frozen(0/1) T : same budget for every design: 4 starts, 2 clean-ups, keep smallest
cd /home/user/w; b=$1 n=$2 st=$3 sp=$4 fz=$5 T=$6; N=wd/${n}_$b; [ $sp != none ] && export SPINE=$sp; [ $fz = 1 ] && export FZ=1
T1=$(python3 -c "print(round($T+.09,3))"); I=250000 J=2000000; [ $b = 64 ] && I=120000 J=1200000
for i in 1 2 3 4; do XB=1 XALL=1 ITERS=$I ./opt/pw$b sa $st $T1 1 $((700+i)) $N.p$i.v x 30 > $N.p$i.log & done; wait
[ $sp != none ] && export SPINE=$sp,$((b-1))
for i in $(for i in 1 2 3 4; do echo $(sed -E 's/.* cost ([0-9]+) .*/\1/' $N.p$i.log) $i; done | sort -n | head -2 | cut -d' ' -f2); do ITERS=$J ./opt/gw$b $N.p$i.v $T 1 $((750+i)) $N.g$i.v x 4 std > $N.g$i.log & done; wait
g=$(grep -H "check OK" $N.g*.log | sed -E 's/:.* mos ([0-9]+) .*/ \1/' | sort -k2n | head -1 | cut -d' ' -f1)
sed "s/\bmodule x\b/module ${n}_$b/; s,^// x:,// ${n}_$b:," ${g%.log}.v > rtl/${n}_$b.v; head -1 rtl/${n}_$b.v
