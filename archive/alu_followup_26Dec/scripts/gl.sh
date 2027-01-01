#!/bin/bash
# gl.sh <run>: re-test the finished layout's netlist
cd /home/user/w; r=$1; V=/home/user/pdk_dl/x/share/pdk/sky130A/libs.ref/sky130_fd_sc_hd/verilog; n=$(ls runs/$r/runs/*/final/nl/*.nl.v); top=$(basename $n .nl.v); L=2; f=; [ $top = core_mp4 ] && { L=3; f=-DSTALL; }
iverilog -g2012 $f -DFUNCTIONAL -DUNIT_DELAY='#0.01' -s tb -DDUT=$top -Ptb.LAT=$L -Ptb.N=5000 -o sim/gl_$r.vvp sim/tb_stall.v $V/primitives.v $V/sky130_fd_sc_hd.v $n && vvp sim/gl_$r.vvp | grep -E "RESULT|MISM" | head -3
