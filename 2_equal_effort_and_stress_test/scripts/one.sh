#!/bin/bash
# one.sh tag top file util T [json] ; keeps netlist + wire data, removes the bulky run folder
export PATH=/home/user/ll314/bin:$HOME/.nix-profile/bin:$PATH LD_LIBRARY_PATH=$(cat /home/user/.ll_ldpath2) PDK_ROOT=/home/user/pdk_dl/x/share/pdk PYTHONPATH=/home/user/ll314/lib/python3.14/site-packages
cd /home/user/w; t=$1; [ -s keep/$t.nl.v ] && exit
/home/user/ll314/bin/python run1.py "$@" > /tmp/log/$t.log 2>&1
R=$(ls -d runs/$t/runs/* 2>/dev/null | tail -1); f=$(ls $R/[0-9]*/*.nl.v 2>/dev/null | sort -t/ -k5 -V | tail -1)
[ -n "$f" ] && cp $f keep/$t.nl.v && cp $(find $R -name '*.spef' | grep nom | tail -1) keep/$t.spef
[ -s keep/$t.nl.v ] && rm -rf runs/$t
