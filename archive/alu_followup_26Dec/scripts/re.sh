#!/bin/bash
# re.sh <run> <corner>: re-time the placed and globally routed layout at another corner, with LibreLane's own report script
export PATH=$HOME/.nix-profile/bin:$PATH
D=$(ls -d /home/user/w/runs/$1/runs/*/43-openroad-stamidpnr-3 | tail -1); [ -d "$D" ] || exit
P=/home/user/ll314/lib/python3.14/site-packages/librelane/scripts; c=$2; L=/home/user/pdk_dl/x/share/pdk/sky130A/libs.ref/sky130_fd_sc_hd/lib/sky130_fd_sc_hd__${c#nom_}.lib
mkdir -p /home/user/w/re/$1.$c; cd /home/user/w/re/$1.$c
cat > t.tcl <<T
source $D/_env.tcl
set ::env(SCRIPTS_DIR) $P
set ::env(_TCL_ENV_IN) $D/_env.tcl
set ::env(_PNR_EXCLUDED_CELLS) ""
set ::env(_LIB_CORNER_0) "$c $L"
if {![info exists ::env(_SDC_IN)]} {set ::env(_SDC_IN) [expr {[info exists ::env(PNR_SDC_FILE)] && \$::env(PNR_SDC_FILE) ne "" ? \$::env(PNR_SDC_FILE) : \$::env(FALLBACK_SDC)}]}
source $P/openroad/sta/corner.tcl
puts "RE_WS [sta::worst_slack_cmd max]"
T
openroad -exit -no_splash t.tcl > log 2>&1; echo $1 $c $(grep RE_WS log || grep -iE "error" log | head -2)
