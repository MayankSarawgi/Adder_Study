#!/bin/bash
# after a fair_ layout is finished: give it a keep/ folder for power.sh
cd /home/user/w; for f in keep/fair_*.nl.v; do t=$(basename $f .nl.v); t=${t#fair_}; [ -d keep/$t ] || { mkdir -p keep/$t; cp $f keep/$t/nl.v; cp keep/fair_$t.spef keep/$t/spef; }; done
