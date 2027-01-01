#!/bin/bash
# fresh jump-adder search: name jumps(pfx2 rows) seed ; same targets/temps/seconds as the original j9/j10 lines, new seeds
n=$1; sp=$2; seed=$3
XB=1 XALL=1 SPINE=$sp ./opt/pfx2 sa lf2 3.45 100 $seed new/$n.start.v $n > /tmp/log/$n.s1 2>&1
SPINE=$sp,31 ./opt/gs4 new/$n.start.v 3.36 420 $((seed+100)) new/$n.v $n 4 std > /tmp/log/$n.s2 2>&1
