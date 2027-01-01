#!/bin/bash
# addfair.sh k M name : pick smallest of the four clean-ups, rename top
cd /home/user/w; b=$(grep -H check fair/$1_$2.g*.log | grep "check OK" | sed -E 's/:.* mos ([0-9]+) .*/ \1/' | sort -k2n | head -1 | cut -d' ' -f1); sed "s/\bmodule x\b/module $3/; s,^// x:,// $3:," ${b%.log}.v > rtl/$3.v; head -1 rtl/$3.v
