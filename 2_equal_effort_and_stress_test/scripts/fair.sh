#!/bin/bash
# fair.sh design seed : frozen textbook pattern, same recipe and effort as full.sh
cd /home/user/w; k=$1; M=$2; N=fair/${k}_$M
for i in 1 2 3 4 5 6 7 8; do FZ=1 XB=1 XALL=1 ITERS=250000 ./opt/pfxz sa $k 3.45 1 $((M*100+i)) $N.p$i.v x 30 > $N.p$i.log & [ $((i%4)) = 0 ] && wait; done
for i in 1 2 3 4 5 6 7 8; do echo $(sed -E 's/.* cost ([0-9]+) .*/\1/' $N.p$i.log) $i; done | sort -n | head -4 | while read c i; do echo $i; done > $N.keep
for i in $(cat $N.keep); do ITERS=2000000 ./opt/gs4p $N.p$i.v 3.36 1 $((M*100+50+i)) $N.g$i.v x 4 std > $N.g$i.log & done; wait
echo done > $N.done
