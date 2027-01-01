#!/bin/bash
cd /home/user/w; J=2000000
for n in sk free jump; do N=wd/${n}_16; unset SPINE; [ $n = jump ] && export SPINE=0,2,8,14,15
for i in $(for i in 1 2 3 4; do echo $(sed -E 's/.* cost ([0-9]+) .*/\1/' $N.p$i.log) $i; done | sort -n | head -2 | cut -d' ' -f2); do ITERS=$J ./opt/gw16 $N.p$i.v 2.95 1 $((750+i)) $N.g$i.v x 4 std > $N.g$i.log & done; wait
g=$(grep -H "check OK" $N.g*.log | sed -E 's/:.* mos ([0-9]+) .*/ \1/' | sort -k2n | head -1 | cut -d' ' -f1)
sed "s/\bmodule x\b/module ${n}_16/; s,^// x:,// ${n}_16:," ${g%.log}.v > rtl/${n}_16.v; head -1 rtl/${n}_16.v; done
