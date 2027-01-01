#!/bin/bash
# second round: take the 2 smallest adders of round 1, read off which groups they build, search patterns again near those, clean up again
cd /home/user/w; n=$1; export SP=$2; M=$3
j=0; for i in $(for g in f/${n}_$M.g*.log; do echo $(grep check $g | sed -E 's/.* mos ([0-9]+) .*/\1/') $g; done | sort -n | head -2 | sed -E 's/.*\.g([0-9])\.log/\1/'); do j=$((j+1)); python3 rows.py f/${n}_$M.g$i.v f/${n}_$M.r$j.rows; done
for i in 1 2 3 4 5 6 7 8; do echo f/${n}_$M.q$i.v $((M*100+20+i)) f/${n}_$M.r$((i%2+1)).rows; done | XB=1 XALL=1 SPINE=$SP ITERS=250000 xargs -P4 -L1 bash -c './opt/pfx4 sa $2 3.45 1 $1 $0 x 8 > ${0%.v}.log'
for i in 1 2 3 4 5 6 7 8; do echo $(sed -E 's/.* cost ([0-9]+) .*/\1/' f/${n}_$M.q$i.log) $i; done | sort -n | head -4 | while read c i; do echo $i $((M*100+70+i)); done > f/${n}_$M.keep2
SPINE=$SP,31 ITERS=2000000 N=f/${n}_$M xargs -a f/${n}_$M.keep2 -P4 -L1 bash -c './opt/gs4i $N.q$0.v 3.36 1 $1 $N.h$0.v x 4 std > $N.h$0.log'
grep -h check f/${n}_$M.h*.log > f/${n}_$M.done2
