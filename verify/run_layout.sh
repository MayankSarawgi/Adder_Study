#!/bin/bash
# Builds one adder from Verilog to finished layout with the locked rules, checks it, and prints the numbers.
#   ./run_layout.sh <adder.v> <utilisation> [clock ns]      example: ./run_layout.sh ../1_locked_26_adders/verilog/jump_14_8_b.v 45
set -e
V=$(realpath "$1"); U=$2; C=${3:-3.6}; H=$(cd "$(dirname "$0")"; pwd)
T=${ADDER_TOOLS:-$HOME/adder_tools}; O=${OUT:-$H/out}/$(basename "$V" .v)_$U; mkdir -p "$O"
export PATH="$T/venv/bin:$T/profile/bin:$PATH" LD_LIBRARY_PATH="$(cat "$T/ldpath")" PDK_ROOT="$T/pdk/share/pdk" PYTHONPATH="$T/venv/lib/python3.14/site-packages"
echo "Building $(basename "$V" .v) at $U% (a few minutes; log: $O/log.txt)"
python "$H/run_layout.py" "$V" "$U" "$C" "$O" > "$O/log.txt" 2>&1 || { tail -20 "$O/log.txt"; exit 1; }
unset LD_LIBRARY_PATH PYTHONPATH
S=$PDK_ROOT/sky130A/libs.ref/sky130_fd_sc_hd/verilog; TOP=$(basename "$V" .v)
iverilog -g2012 -DFUNCTIONAL -DUNIT_DELAY='#0' -DDUT=$TOP -s tb -o "$O/sim" "$H/tb.v" $S/primitives.v $S/sky130_fd_sc_hd.v "$O/$TOP.nl.v"
cat "$O/result.txt"; echo "simulation of the finished netlist: $(vvp "$O/sim" | grep wrong)"
python3 "$H/check.py" "$O/$TOP.nl.v"
echo "layout: $O/$TOP.gds"
