#!/bin/bash
# recipe tag top file T util stop
C='["nom_ss_100C_1v60","nom_ff_n40C_1v95"]'; [ $1 = ss ] && C='["nom_ss_100C_1v60"]'
export XTRA="{\"PNR_CORNERS\":$C,\"RSZ_CORNERS\":$C}"
./go2.sh $2 $3 $4 $5 "DELAY 0" $6 ${7/full/}
