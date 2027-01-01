V=/home/user/pdk_dl/x/share/pdk/sky130A/libs.ref/sky130_fd_sc_hd/verilog
for f in "$@"; do o=/tmp/$(basename $f).vvp; sed -n '/^module add32/,$p' $f > $o.v; iverilog -g2012 -DFUNCTIONAL -DUNIT_DELAY='#0' -s tb -o $o /home/user/w/opt/tb.v $V/primitives.v $V/sky130_fd_sc_hd.v $o.v 2>&1 | head -3; echo "$f $(vvp $o | grep checks)"; done
