#!/bin/bash
# addprof.sh <run>: arrival, slack and load at every edge pin of the hand-mapped adder inside a placed core (slow corner)
cd /home/user/w/re/$1.nom_ss_100C_1v60; cp t.tcl prof.tcl; cat >> prof.tcl <<'T'
foreach c [get_cells u_add.*] { set cn [get_full_name $c]
  foreach p [get_pins -of_objects $c] { set n [get_nets -quiet -of_objects $p]; if {$n eq ""} continue
    set nn [get_full_name $n]; if {[string match u_add.n* $nn]} continue
    puts "PIN $cn [get_full_name $p] [get_property $p direction] $nn"; report_arrival $p; report_slack $p; if {[get_property $p direction] eq "output"} {report_net $nn} } }
T
openroad -exit -no_splash prof.tcl > prof.log 2>&1; grep -c ^PIN prof.log; grep ERROR prof.log | head
