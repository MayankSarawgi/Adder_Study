# MOSFET counts, 28 Dec 2026
- `mosfet_counts_32bit.csv`: 32-bit designs only, the file behind the write-up. `mosfet_counts.csv` also holds the 16-bit versions.
- `mosfet_counts.csv`: every design counted. `mosfets_drawn` = each transistor finger on the chip (used in the write-up). `mosfets_schematic` = parallel fingers counted once.
- `mosfets_per_cell.csv`: MOSFETs in every sky130_fd_sc_hd cell, from the published SPICE netlists.
- `rtl_16bit/`: 16-bit versions of the 13 rebuilt cores, the other three 2-stage adders, adders (`add_` normal Verilog, `map16_` gate by gate) and single operations. The adder module is still called add32 but is 16 bits wide.
- `netlists_16bit/`: gates after synthesis (Yosys 0.72, slow corner). No layout was made.
- `scripts/`: cnt.py counts, mk16.py makes the 16-bit Verilog, syn.sh synthesises, sim.sh and gls.sh test, sta.py times the adders without wires, table.py writes the CSV.
