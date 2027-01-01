#!/bin/bash
# step.sh <tag> <top> <file> <T> <strategy_with_underscore> <util>: place, clock tree, global route, then re-time at the slow corner; drops early databases to save disk
cd /home/user/w; ./go2.sh $1 $2 $3 $4 "${5/_/ }" $6 OpenROAD.STAMidPNR-3
./re.sh $1 nom_ss_100C_1v60 | sed "s/\$/ T $4/" >> re_v.txt
R=$(ls -d runs/$1/runs/* | tail -1); for d in $R/[0-9]*; do n=$(basename $d); [ ${n%%-*} -lt 40 ] && find $d \( -name '*.odb' -o -name '*.def' -o -name '*.nl.v' -o -name '*.pnl.v' -o -name '*.json' -size +2M \) -delete; done
echo done $1 >> q.done
