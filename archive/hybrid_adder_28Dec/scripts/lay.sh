#!/bin/bash
# lay.sh "<file:top ...>" "<utils>": slow-corner recipe, 3.6 ns target
export XTRA='{"PNR_CORNERS":["nom_ss_100C_1v60"],"RSZ_CORNERS":["nom_ss_100C_1v60"]}'
q=$(mktemp); for u in $2; do for x in $1; do echo d_${x##*:}_$u ${x##*:} ${x%%:*} 3.6 DELAY_0 $u OpenROAD.STAPostPNR; done; done > $q; ./q.sh $q
