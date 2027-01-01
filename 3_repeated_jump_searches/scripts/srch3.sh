#!/bin/bash
# as srch.sh but with the block-shift move. args: name start spine seed iters1 iters2 shift
cd /home/user/w; n=$1
XB=1 XALL=1 SHIFT=$7 SPINE=$3 ITERS=$5 ./opt/pfx3 sa $2 3.45 1 $4 e/$n.start.v $n 12 > e/$n.log 2>&1
SPINE=$3,31 ITERS=$6 ./opt/gs4i e/$n.start.v 3.36 1 $(($4+100)) e/$n.v $n 4 std >> e/$n.log 2>&1
