#!/bin/bash
./job.sh "$@"; t=$2; N=/home/user/w/fin_nl; mkdir -p $N
python3 -c "import sys;sys.path.insert(0,'.');import adm,shutil;shutil.copy(adm.nl('$t'),'$N/$t.nl.v')"
if [ $7 = full ]; then mkdir -p fin_full/$t; cp runs/$t/runs/*/final/nl/*.nl.v fin_full/$t/ ; cp runs/$t/runs/*/final/gds/*.gds fin_full/$t/; fi
# keep disk free: only this script's own run folder, and only after the netlist is safely copied
[ -s $N/$t.nl.v ] && rm -rf runs/$t/runs
