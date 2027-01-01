#!/bin/bash
# simv.sh <name_vK>: checks one core against the RISC-V reference model
n=$1; b=${n%_v?}; lat=2; f=; [[ $b = *p1 ]] && lat=1; [[ $b = *p4 ]] && { lat=3; f=-DSTALL; }
iverilog -g2012 $f -s tb -DDUT=core_$b -Ptb.LAT=$lat -Ptb.N=${2:-20000} -o sim/$n.vvp sim/tb_stall.v cells.v sim/icg.v ${3:-rtl_v/$n.v} && echo "$n $(vvp sim/$n.vvp | grep -E 'RESULT|MISM|STALLS' | head -4 | tr '\n' ' ')"
