#!/bin/bash
# exact proof (all 2^65 inputs) that a netlist equals a+b+cin
L=/home/user/pdk_dl/x/share/pdk/sky130A/libs.ref/sky130_fd_sc_hd/lib/sky130_fd_sc_hd__tt_025C_1v80.lib
[ -f /tmp/gold.aig ] || { echo 'module add32(input [31:0] a,b, input cin, output [31:0] sum, output cout); assign {cout,sum}=a+b+cin; endmodule' > /tmp/gold.v; yosys -qp "read_verilog /tmp/gold.v; synth -flatten -top add32; aigmap; write_aiger /tmp/gold.aig"; }
for f in "$@"; do n=$(basename $f .v); sed -n '/^module add32/,$p' $f > /tmp/pv_$n.v
yosys -qp "read_liberty -ignore_miss_func -ignore_miss_data_latch $L; read_verilog /tmp/pv_$n.v; hierarchy -top add32; proc; flatten; opt_clean; aigmap; write_aiger /tmp/pv_$n.aig" 2>&1 | grep -i error
echo $f $(yosys-abc -c "&r /tmp/pv_$n.aig; &cec -T 60 /tmp/gold.aig" 2>&1 | grep -iE "equivalent|undecided|differ|error"); done
