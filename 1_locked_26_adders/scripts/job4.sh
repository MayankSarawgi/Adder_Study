#!/bin/bash
# same recipe; the end-of-flow setup check only reports instead of stopping, so the metrics of the slow adders are saved
C='["nom_ss_100C_1v60","nom_ff_n40C_1v95"]'
export XTRA="{\"PNR_CORNERS\":$C,\"RSZ_CORNERS\":$C,\"SETUP_VIOLATION_CORNERS\":[\"none\"]}"
./go2.sh $2 $3 $4 $5 "DELAY 0" $6
t=$2; mkdir -p fin_full/$t; python3 -c "import adm,shutil;shutil.copy(adm.nl('$t'),'fin_nl/$t.nl.v')"; cp runs/$t/runs/*/final/nl/*.nl.v runs/$t/runs/*/final/gds/*.gds fin_full/$t/
