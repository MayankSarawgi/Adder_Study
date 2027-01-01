#!/bin/bash
# own proof: cell behaviour from the PDK's Verilog models (the locked study used the .lib), SAT proof against a+b+cin
export PATH=$HOME/.nix-profile/bin:$PATH
V=/home/user/pdk_dl/x/share/pdk/sky130A/libs.ref/sky130_fd_sc_hd/verilog
f=$1; D=$(mktemp -d); sed -n '/^module add32/,$p' $f > $D/p.v
[ "$2" = break ] && sed -i -E '0,/(o21ai_[0-9] u[0-9]+ \(\.A1\()([^)]*)(\).*B1\()([^)]*)/s//\1\4\3\2/' $D/p.v && sed '/^module add32/,$!d' $f | diff - $D/p.v | grep -c '^>'
python3 - $D/p.v $V/sky130_fd_sc_hd.v > $D/cells.v <<'P'
import re,sys
use=set(re.findall(r'sky130_fd_sc_hd__\w+',open(sys.argv[1]).read())); t=open(sys.argv[2]).read()
L=open('/home/user/pdk_dl/x/share/pdk/sky130A/libs.ref/sky130_fd_sc_hd/lib/sky130_fd_sc_hd__tt_025C_1v80.lib').read()
# functional gate primitives of each used cell, from its FUNCTIONAL non-power model
for c in sorted(use):
    ms=[m[0] for m in re.finditer(r'\nmodule +'+c+r' *\(.*?\nendmodule',t,re.S)]
    print([x for x in ms if 'specify' not in x and not re.search(r'udp_|\binput +VPWR',x)][0])
P
echo 'module gold(input [63:0] a,b, input cin, output [63:0] sum, output cout); assign {cout,sum}=a+b+cin; endmodule' > $D/g.v
yosys -qqp "read_verilog $D/g.v; synth -flatten -top gold; aigmap; write_aiger $D/g.aig"
yosys -qqp "read_verilog $D/cells.v $D/p.v; hierarchy -check -top add32; proc; flatten; opt_clean; aigmap; write_aiger $D/p.aig" 2>&1 | grep -i error
echo "$(basename $f .v) $2: $(yosys-abc -c "&r $D/p.aig; &cec -T 60 $D/g.aig" 2>&1 | grep -iE 'equivalent|undecided|differ|error' | head -1)"
