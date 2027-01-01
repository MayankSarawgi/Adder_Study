# Stress test of the locked adders, 30 Dec 2026 (locked numbers NOT changed)
- ATTACKS.md: predictions and rules, written first (A1b added after the first three Sklansky searches). page/: source of the web page.
- six_vs_six.txt: 6 equal-effort Sklansky searches vs the 6 repeated jump searches. summ.txt: every layout test. pow.txt: energy. corners_and_wires.txt: STA per corner and wire weight (columns: design util wire_scale corner ns). spice_runs.txt: transistor-level charge.
- verilog/: *_fair = textbook adders with the same search and clean-up as the jump adders; *_16, *_64 = other widths. searches/: every start file, result and log. netlists/, wire_data/.
- all_runs.jsonl tags: fair_ (3.6 ns), c30_/c50_ (3.0/5.0 ns), lo_/hi_ (density), tt_ (typical-corner optimisation), nofix_ (no timing repair), alu_, w16_, full_ (DRC/LVS). NOT_FINISHED.txt lists runs that were stopped.
- scripts/fair.sh is the equal-effort search (FZ=1 in pfxz.cpp keeps the merge pattern fixed). pw.cpp/gw.cpp take -DBW=16/32/64.
