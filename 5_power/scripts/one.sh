#!/bin/bash
# rebuild, keep netlist + wire parasitics + delay file, check the netlist is byte-identical to the locked one
. /home/user/w/env.sh; cd /home/user/w; t=$1_$2; [ -s keep/$t/ok ] && exit
case $1 in lean_d|lean_mix|sk_on_odd_bits|lean_a|lean_b|step_*|smallest) exit;; esac
/home/user/ll314/bin/python run1.py $1 $2 > /tmp/log/$t.log 2>&1
K=keep/$t; mkdir -p $K; R=$(ls -d runs/$t/runs/* | tail -1)
f=$(ls $R/[0-9]*/*.nl.v | sort -t/ -k5 -V | tail -1); cp $f $K/nl.v
cp $(find $R -name '*.spef' | grep nom | tail -1) $K/spef; cp $(find $R -name '*.sdf' | grep nom_tt | tail -1) $K/sdf
if zcat /mnt/project-files/alu_research/FINAL_adder_numbers/netlists/$t.nl.v.gz | cmp -s - $K/nl.v; then echo same > $K/ok; else echo DIFFERENT > $K/ok; fi
[ "$3" = keep ] || rm -rf runs/$t
