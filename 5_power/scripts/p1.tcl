read_liberty $::env(LIB); read_verilog $::env(K)/nl.v; link_design $::env(TOP)
read_spef $::env(K)/spef
create_clock -name clk -period $::env(P) [get_ports clk]; set_propagated_clock clk
set_clock_transition 0.15 clk
set_input_transition 0.15 [all_inputs]
set_load 0.0334 [all_outputs]
if {$::env(STEP)=="sdf"} { write_sdf -divider . -no_timestamp $::env(W)/raw.sdf } else {
read_vcd -scope tb/dut $::env(W)/x.vcd
report_activity_annotation
report_power -digits 6
puts "INSTANCES"
report_power -digits 6 -instances [get_cells *]
}
exit
