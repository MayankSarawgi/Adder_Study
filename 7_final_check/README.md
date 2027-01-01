# Final check before upload, 1 Jan 2027 (locked numbers NOT changed)
- second_proof_328_layouts.txt / cec.py: every locked, equal-effort and repeated-jump layout proven equal to a+b+carry-in with Yosys+ABC and the SKY130 library's own Verilog gate models. A broken adder was caught.
- before_after_result.txt, before_after_cleanup.csv: three adders laid out as they were BEFORE the gate clean-up (24 new layouts, util 41-48, locked recipe), against the finished versions. All 24 proven correct (verify/check.py), no routing, slew, capacitance or hold errors; DRC and LVS clean on the 9 at 42, 45 and 47.
  pre_r14 = start of rep_14_8_1, pre_r10 = start of rep_10_12_1, pre_sk6 = start of sk_fair6 (the best of six Sklansky searches, so its gain is a picked winner).
- before_after.py: MOSFETs before and after clean-up, before layout, for all 15 searches; every start and every cleaned version proven.
- groups.py: how many textbook carry groups remain in the cleaned textbook adders.
- Rebuilt exactly: jump_14_8_b, hybrid_small, sk_sized at 45%.
Scripts carry the paths of the machine they ran on.
