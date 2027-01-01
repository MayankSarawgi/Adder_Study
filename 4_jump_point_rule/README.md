# Jump-point test, 29 Dec 2026
The locked set in ../FINAL_adder_numbers was not changed. These adders are reported separately.
- PREDICTIONS.md: rule and predictions, written before the searches. screen_summary.txt: 36 patterns + no fixed jumps, 4 quick searches each.
- summary.csv / every_layout.csv: 12 adders x 8 layouts, locked rules. full_searches.tgz: all search files. verilog/, netlists/, layouts/.
- proof.txt: equivalence proofs. post.txt: 40,000 additions on the finished netlist. DRC and LVS clean on the 45% layout of each.
- 10-2-12-6 and 2-4-4-4-4-4-4-4 were added after the first full searches, so the slow side did not rest on one adder.
- pfx4.cpp and gs4i.cpp here are built with -march=x86-64-v3 -ffp-contract=off. The earlier -march=native build gave a different adder for the same seed on another machine.
- The search starts from a Sklansky-like pattern, so the route it picks with no fixed jumps is not independent evidence.
