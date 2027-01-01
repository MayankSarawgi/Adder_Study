#!/bin/bash
# args: design util vectors(random|small) period_ns additions xormode outdir
. /home/user/w/env.sh; cd /home/user/w; export TOP=$1 K=/home/user/w/keep/$1_$2 P=$4 W=$(mktemp -d /tmp/pw.XXXX)
export LIB=$PDK_ROOT/sky130A/libs.ref/sky130_fd_sc_hd/lib/sky130_fd_sc_hd__tt_025C_1v80.lib; O=$7; mkdir -p $O
sed -E 's/\\u\.([a-z_0-9]+) /u_\1 /g' $K/nl.v > $W/nl.v; sed 's/u\\\./u_/g' $K/spef > $W/spef; export K=$W   # plain names, so every wire's activity is matched
STEP=sdf sta -no_splash -exit sim/p1.tcl > $W/s.log 2>&1
python3 sim/fixsdf.py $W/raw.sdf $W/d.sdf $6
iverilog -g2012 -gspecify -ginterconnect -Ttyp -DDUT=$1 -DP=$4 -DN=$5 "-DSDF=\"$W/d.sdf\"" "-DVEC=\"sim/$3.hex\"" "-DVCD=\"$W/x.vcd\"" -s tb -o $W/v $PDK_ROOT/sky130A/libs.ref/sky130_fd_sc_hd/verilog/primitives.v sim/cells.v sim/tb.v $K/nl.v > $W/i.log 2>&1
vvp $W/v > $W/v.log 2>&1
STEP=power sta -no_splash -exit sim/p1.tcl 2>&1 | grep -v Warn > $W/p.log
python3 sim/collect.py $1 $2 $3 $4 $5 $6 $W >> $O/results.jsonl 2>$O/$1_$2_$3.err
[ -n "$KEEPW" ] && echo $W || rm -rf $W
