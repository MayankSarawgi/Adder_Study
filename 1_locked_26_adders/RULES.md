# Rules for the final adder numbers (written 29 Dec 2026, before the new layouts were run)
1. Every design: 32-bit, clock target 3.6 ns, same recipe (LibreLane 3.0.17, DELAY 0, optimised at the slow and fast corners), 8 layouts at utilisation 41 to 48%. No layout is dropped.
2. Delay = slowest corner (ss, 100 C, 1.60 V), after routing, average of the 8 layouts.
3. MOSFETs and area = everything between the input registers and the output registers. This includes hold (delay) cells and is the main count. The count without hold cells is shown beside it.
4. MOSFETs as designed = the gates in the Verilog file, before the layout tool changes anything.
5. Tie rule: two adders tie on a measure unless the averages differ by at least 3% AND the 95% range of the difference (Welch) excludes zero. Percentages are relative to the adder named second.
6. Textbook adders use the version whose gates were sized by the same program as the hybrids. Ripple has no sized version, so the original is used.
7. One layout of every design (45%) goes through DRC, LVS and 20,000 post-layout additions. Every design has an exact proof of correctness.
8. These numbers replace all earlier adder-alone numbers. They change only if an error is found, and any change is logged here.
