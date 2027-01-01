#!/bin/bash
export PATH=$HOME/.nix-profile/bin:$PATH
L=/home/user/pdk_dl/x/share/pdk/sky130A/libs.ref/sky130_fd_sc_hd/lib/sky130_fd_sc_hd__tt_025C_1v80.lib
f=$1; n=$(basename $f .v); D=$(mktemp -d); sed -n '/^module add32/,$p' $f > $D/p.v
[ "$2" = mut ] && sed -i '0,/a21oi_\([0-9]\) \(u[0-9]*\) (.A1(\([^)]*\)), .A2(\([^)]*\)), .B1(\([^)]*\))/s//a21oi_\1 \2 (.A1(\5), .A2(\4), .B1(\3)/' $D/p.v
echo 'module add32(input [31:0] a,b, input cin, output [31:0] sum, output cout); assign {cout,sum}=a+b+cin; endmodule' > $D/g.v
yosys -qp "read_verilog $D/g.v; synth -flatten -top add32; aigmap; write_aiger $D/g.aig"
yosys -qp "read_liberty -ignore_miss_func -ignore_miss_data_latch $L; read_verilog $D/p.v; hierarchy -top add32; proc; flatten; opt_clean; aigmap; write_aiger $D/p.aig" 2>&1 | grep -i error
echo "$n $2 $(yosys-abc -c "&r $D/p.aig; &cec -T 60 $D/g.aig" 2>&1 | grep -iE 'equivalent|undecided|differ|error')"
