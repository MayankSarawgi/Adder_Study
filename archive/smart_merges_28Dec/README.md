> SUPERSEDED (29 Dec 2026): adder-alone numbers here are replaced by ../FINAL_adder_numbers. Kept only as a record. Full-core results are not affected.

# Simpler merges for the 32-bit adder, 28 Dec 2026
Results: `summary.csv` (mean of 8 layouts for hybrid_fast, hybrid_small, lean_fast, lean_c and step_2, mean of 3 for the rest; adder only, slowest corner; sky130, two-corner optimisation).
Page names: Lean fast = lean_fast, Lean A to E = lean_a to lean_e, Lean F = lean_mix, Lean small 1 to 4 = step_1 to step_4, Shared-bottom ripple = smallest, Sum-reuse ripple = tiny.
- `verilog/`: all new adders. The adder is module `add32`; the outer module adds test registers.
- `layouts/`: finished GDS and PNG of the six fully checked designs (DRC and LVS clean).
- `register_reuse/`: adders that reuse small hardware over several cycles, with testbench.
- `custom_cells/`: transistor-level merge cells and the ngspice scripts.
- `scripts/`: `pfx.cpp` (merge-pattern search, XB=1 allows the shared bottom row), `gs.cpp` (gate-level simplifier, needs lib2.py output), `gs3.cpp` (same with timing margin), `prove.sh` (exact equivalence proof), `lay2.sh` (layout). Paths point at the machine they ran on. j1 to j8 list the search runs; mode `std` = only the simple gates, `full` = all gates.
- `results.jsonl`: every layout run. e_ = comparison runs, g_ = full checks, r_ = register reuse. e_u*, e_w* are trial runs.
- `retest_8_layouts.txt`: evening retest, 5 more layouts of five designs (h_ runs), averages for first 3, new 5 and all 8.
- `jump_test.csv`: Mayank's jump sizes 2-6-10-12 against 2-6-14-8, same tuning effort, jumps locked with SPINE= in pfx2.cpp/gs4.cpp (s_ runs).
