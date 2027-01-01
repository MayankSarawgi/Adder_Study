#!/bin/bash
f=$(ls full/$1/*.nl.v); iverilog -g2012 -DFUNCTIONAL -DUNIT_DELAY='#0' -DDUT=$(basename $f .nl.v) -s tb -o /tmp/log/$1.vvp tb.v /home/user/pdk_dl/x/share/pdk/sky130A/libs.ref/sky130_fd_sc_hd/verilog/primitives.v /home/user/pdk_dl/x/share/pdk/sky130A/libs.ref/sky130_fd_sc_hd/verilog/sky130_fd_sc_hd.v $f 2>&1 | head -3; echo "$1 $(vvp /tmp/log/$1.vvp | grep wrong)"
