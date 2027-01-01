#!/bin/bash
[ $2 != none ] && export SPINE=$2
XB=1 XALL=1 ITERS=60000 ./opt/pfx4p sa ev2 3.45 1 $3 scr/$1_$3.v x 30 > scr/$1_$3.log 2>&1
