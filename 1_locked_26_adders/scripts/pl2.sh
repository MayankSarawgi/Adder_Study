V=/home/user/pdk_dl/x/share/pdk/sky130A/libs.ref/sky130_fd_sc_hd/verilog; t=$1; f=$(ls fin_full/$t/*.nl.v); top=$(basename $f .nl.v)
iverilog -g2012 -DFUNCTIONAL -DUNIT_DELAY='#0' -DDUT=$top -s tb -o /tmp/log/$t.vvp opt/tb_reg.v $V/primitives.v $V/sky130_fd_sc_hd.v $f && echo $t $(vvp /tmp/log/$t.vvp | grep POST)
