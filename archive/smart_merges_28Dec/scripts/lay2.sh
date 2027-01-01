#!/bin/bash
# lay2.sh "<file:top ...>" "<utils>" [prefix] [target]: optimise at slow and fast corners
export XTRA='{"PNR_CORNERS":["nom_ss_100C_1v60","nom_ff_n40C_1v95"],"RSZ_CORNERS":["nom_ss_100C_1v60","nom_ff_n40C_1v95"]}'
q=$(mktemp); for u in $2; do for x in $1; do echo ${3:-e}_${x##*:}_$u ${x##*:} ${x%%:*} ${4:-3.6} DELAY_0 $u OpenROAD.STAPostPNR; done; done > $q; ./q.sh $q
