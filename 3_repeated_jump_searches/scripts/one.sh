#!/bin/bash
export PATH=/home/user/ll314/bin:$HOME/.nix-profile/bin:$PATH LD_LIBRARY_PATH=$(cat /home/user/.ll_ldpath2) PDK_ROOT=/home/user/pdk_dl/x/share/pdk PYTHONPATH=/home/user/ll314/lib/python3.14/site-packages
cd /home/user/w; t=$1
/home/user/ll314/bin/python run1.py "$@" > /tmp/log/$t.log 2>&1
f=$(ls -d runs/$t/runs/*/[0-9]*/*.nl.v 2>/dev/null | sort -t/ -k5 -V | tail -1); [ -n "$f" ] && cp $f nl/$t.nl.v
[ "$5" = full ] && mkdir -p full/$t && cp runs/$t/runs/*/final/nl/*.nl.v runs/$t/runs/*/final/gds/*.gds full/$t/
[ -s nl/$t.nl.v ] && rm -rf runs/$t/runs
