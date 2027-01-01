#!/bin/bash
t=$1; k=${t%_*}; export TOP=$k U=${t##*_} W=$(mktemp -d /tmp/st.XXXX); A=/mnt/project-files/alu_research
zcat $A/FINAL_adder_numbers/netlists/$t.nl.v.gz > $W/nl.v; zcat $A/power_30Dec/wire_data/$t.spef.gz > $W/s1.spef
python3 -I - $W <<'P'
import sys,re
W=sys.argv[1]; L=open(W+'/s1.spef').read().split('\n')
for f in (0,2,4):
    o=[];m=0; g=f or 0.01
    for l in L:
        if l.startswith('*D_NET'): p=l.split(); p[2]='%.6g'%(float(p[2])*g); l=' '.join(p)
        elif l.startswith('*CAP') or l.startswith('*RES'): m=1
        elif l.startswith('*'): 
            if l.startswith('*END') or l.startswith('*CONN'): m=0
        elif m and re.match(r'\d+ ',l): p=l.split(); p[-1]='%.6g'%(float(p[-1])*g); l=' '.join(p)
        o.append(l)
    open(f'{W}/s{f}.spef','w').write('\n'.join(o))
P
~/.nix-profile/bin/sta -no_splash -exit sta.tcl > $W/log 2>&1; grep ^RES $W/log > sta/$t.txt || tail -5 $W/log; rm -rf $W
