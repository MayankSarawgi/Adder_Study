#!/bin/bash
# repeat_search.sh with programs that give the same result on any machine. args: name jumps|none masterseed
cd /home/user/w; n=$1; M=$3; [ $2 != none ] && export SPINE=$2
for i in 1 2 3 4 5 6 7 8; do echo f/${n}_$M.p$i.v $((M*100+i)); done | XB=1 XALL=1 ITERS=250000 xargs -P4 -L1 bash -c './opt/pfx4p sa ev2 3.45 1 $1 $0 x 30 > ${0%.v}.log'
for i in 1 2 3 4 5 6 7 8; do echo $(sed -E 's/.* cost ([0-9]+) .*/\1/' f/${n}_$M.p$i.log) $i; done | sort -n | head -4 | while read c i; do echo $i $((M*100+50+i)); done > f/${n}_$M.keep
[ $2 != none ] && export SPINE=$2,31
ITERS=2000000 N=f/${n}_$M xargs -a f/${n}_$M.keep -P4 -L1 bash -c './opt/gs4p $N.p$0.v 3.36 1 $1 $N.g$0.v x 4 std > $N.g$0.log'
grep -h check f/${n}_$M.g*.log > f/${n}_$M.done
