#!/bin/bash
# spq.sh design vecfile corner temp vdd period : transistor-level run of the 45% layout
cd /home/user/w; k=$1 v=$2; t=${k}_45; o=sp/${k}_$v; 
if [ -d keep/$t ]; then nl=keep/$t/nl.v sf=keep/$t/spef; else nl=keep/fair_$t.nl.v sf=keep/fair_$t.spef; fi
python3 mkspice.py $nl $sf $3 $4 $5 sp/$v.hex $6 $o.sp > $o.info; ~/.nix-profile/bin/ngspice -b $o.sp > $o.log 2>&1; echo "$k $v $(cat $o.info) $(grep -E '^q ' $o.log)" >> sp/res.txt
