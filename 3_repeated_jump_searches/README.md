# Why the jump adder search varies, 29 Dec 2026
The locked set in ../FINAL_adder_numbers was not changed. These adders are reported separately.
- results.txt: 6 new adders x 8 layouts, locked rules (3.6 ns, utilisation 41 to 48%), compared with the locked jump adders and Sklansky. every_layout.csv: all 48.
- search_repeats.txt: 42 finished repeats of the old two-step search. e14/e10 = jumps 2-6-14-8 / 2-6-10-12; o14 = control with jumps landing on odd bits (1,7,21,30). lf2 = old start, pairs end on odd bits; ev2 = pairs end on even bits; sk = start from the pattern of locked jump_14_8_b; she = unfinished trial of a block-shift move, ignore.
- scripts/repeat_search.sh: the repaired search. `./repeat_search.sh r14 0,2,8,22,30 1`. Uses iteration counts, so the same seed gives the same adder. Needs setup.sh, lib.py and lib2.py first, and paths point at /home/user/w. Compile pfx4.cpp and gs4i.cpp with g++ -O3 -march=native.
- searches/: every start file, log and result. verilog/: the 6 adders. layouts/ and netlists/: finished layouts.
- round2.sh: a second round, tried once on r14_1, no gain (1,404 against 1,390).
