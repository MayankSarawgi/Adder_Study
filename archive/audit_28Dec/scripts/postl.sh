V=/home/user/pdk_dl/x/share/pdk/sky130A/libs.ref/sky130_fd_sc_hd/verilog
for t in "$@"; do f=$(ls runs/$t/runs/*/final/nl/*.v); top=$(basename $f .nl.v); echo $t $(iverilog -g2012 -DFUNCTIONAL -DUNIT_DELAY='#0' -DDUT=$top -s tb -o /tmp/log/$t.vvp opt/tb_reg.v $V/primitives.v $V/sky130_fd_sc_hd.v $f 2>&1 | head -2; vvp /tmp/log/$t.vvp | grep POST); done
