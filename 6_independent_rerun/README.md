# Independent re-run of the top adders, 29 Dec 2026
Checks the locked set in ../FINAL_adder_numbers, which was not changed.
- comparison.txt: every check in one place. rerun_every_layout.csv: all 103 layouts. all_runs.jsonl: raw results.
- Set A: the locked 45% layout of 7 adders repeated, with DRC, LVS and 40,000 additions. Set B: 8 new layouts each at 40.5 to 47.5% (locked: 41 to 48%). Set C: regenerated Sklansky and 4 newly searched jump adders, 8 layouts each at 41 to 48%.
- verilog_regenerated/: new_* went to layout. try2_* (second search recipe) and p2_14_8_a (extra pass) came out no smaller than the locked designs and were not laid out.
- hybrid_small.v and hybrid_fast.v there are byte-identical to the locked files. They were rebuilt from the merge pattern stored in the locked file, so the pattern search itself was not repeated.
- scripts/: written new for this check, except the search programs (smart_merges_28Dec/scripts pfx2.cpp, gs4.cpp and hybrid_adder_28Dec/scripts pfx.cpp). The first launch of the queue failed before any layout because the chip library was still unpacking; it is not in the results.
Result: comparison.txt, summarised in ../archive/final_adder_report_30Dec_long_version.pdf.
