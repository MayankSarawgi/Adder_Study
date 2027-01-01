set L /home/user/pdk_dl/x/share/pdk/sky130A/libs.ref/sky130_fd_sc_hd/lib
foreach c {ss_100C_1v60 ss_n40C_1v60 tt_025C_1v80 tt_100C_1v80 ff_100C_1v65 ff_n40C_1v95} { if {[file exists $L/sky130_fd_sc_hd__$c.lib]} { lappend C $c } }
eval define_corners $C
foreach c $C { read_liberty -corner $c $L/sky130_fd_sc_hd__$c.lib }
read_verilog $::env(W)/nl.v; link_design $::env(TOP)
create_clock -name clk -period 3.6 [get_ports clk]; set_propagated_clock clk
set_clock_uncertainty 0.25 clk; set_clock_transition 0.15 clk; set_timing_derate -early 0.95; set_timing_derate -late 1.05
set_input_transition 0.15 [all_inputs]; set_load 0.0334 [all_outputs]
foreach s {1 0 2 4} { read_spef $::env(W)/s$s.spef
 foreach c $C { set p [lindex [find_timing_paths -corner $c -path_delay max -from [all_registers -clock_pins] -to [all_registers -data_pins]] 0]; puts "RES $::env(TOP) $::env(U) $s $c [expr 3.6-[get_property $p slack]]" } }
exit
