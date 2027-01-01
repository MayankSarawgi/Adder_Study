# Synthesis check, 25 Dec 2026
Question: does the synthesis recipe alone change which adder looks fastest?
- Designs: 2 stages, clock gating, 16 registers, five adders (rtl_2stage_5adders/, from the gen.py in the 13-design package).
- Tool: Yosys 0.72 (yowasp), sky130_fd_sc_hd slow corner (ss, 100 C, 1.60 V), open_pdks 1.0.471.
- Recipe 1 = full.abc (used in the 13-design rebuild). Recipe 2 = light.abc (same, without the restructuring steps).
- results.csv: worst logic delay reported by ABC (stime). No wires, no clock tree, no flip-flop delay. Not layout numbers.
- core_8_equivalent_versions.txt: design_version, recipe 1 ps, recipe 2 ps. Version 0 is the original; 1 to 7 have the same logic with terms written in a different order.
Changing the clock target given to ABC (6, 11.5, 12 ns) did not change any result.
