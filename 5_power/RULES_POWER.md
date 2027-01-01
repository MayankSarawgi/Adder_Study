# Power rules (written 30 Dec 2026, before the adders were compared)
1. Same 26 adders, same 8 layouts each (41 to 48%), same 3.6 ns recipe as the locked set. Each layout is rebuilt to recover its wire data and used only if its netlist is byte-identical to the locked one.
2. Activity comes from simulation, never the tool default: 5,000 random additions (a, b, carry-in uniform random, same list for every adder), one new addition per clock, with the real gate and wire delays of that layout, so glitches are included. Every sum is checked.
3. Main number = energy per addition in pJ, typical chip (tt, 25 C, 1.80 V). Power in mW is quoted at 200 MHz (5 ns). The two or more very slow adders that cannot run at 5 ns are simulated at 25 ns and get energy only.
4. What counts as the adder: the same gates as the locked area count (everything between the input and output registers, including hold cells), plus the energy to drive the adder's input wires. Registers and clock tree are shown apart.
5. Same tie rule: a tie unless the averages differ by at least 3% AND the 95% range of the difference excludes zero.
6. Second, separate test with small signed numbers. It does not change the main ranking; it only shows whether the ranking depends on random inputs.
7. Locked speed, MOSFET and area numbers are not changed.
