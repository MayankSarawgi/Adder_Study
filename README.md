# How small can a fast 32-bit adder get? An open study (sky130)

Designs, chip layouts, netlists, scripts and results of a study of 32-bit adders, December 2026.
Every adder here was taken from Verilog to a finished layout in the open SKY130 process and proven to add correctly.
These are simulated layouts. No chip was made.

**Read first:** [`report/adder_open_study.pdf`](report/adder_open_study.pdf) (6 pages). Where an older note in this repository disagrees with it, use the report. These are observations from one setup, shared with the questions they leave open. Corrections and new tests are welcome as issues.

## What we saw, in this setup

There are two separate observations.

**1. The method: an automatic gate search plus a clean-up of gates that are not needed.**
It made four textbook adders 11 to 22% smaller in MOSFETs at about the same speed, with the carry pattern mostly kept. Three of the four had only one search.

| Textbook adder | Searches | MOSFETs before | MOSFETs after | Change | Delay before, ns | Delay after, ns |
|---|---|---|---|---|---|---|
| Sklansky | 6 | 2,294 | 1,894 | -17% | 3.99 | 4.04 |
| Kogge-Stone | 1 | 2,609 | 2,081 | -20% | 4.08 | 4.02 |
| Han-Carlson | 1 | 2,456 | 1,919 | -22% | 4.05 | 4.00 |
| Brent-Kung | 1 | 2,122 | 1,890 | -11% | 4.26 | 4.10 |

**2. The jumps: letting the carry skip fixed groups of bits, for example 2, 6, 10, 12.**
With the same search effort on both sides (6 jump searches against 6 Sklansky searches), the extra gain is small.

| Measure | Sklansky | Jumps | Difference | 95% range | Verdict |
|---|---|---|---|---|---|
| Delay, ns | 4.04 | 3.89 | -3.7% | -8.7 to +1.2 | Possible, not settled |
| MOSFETs | 1,894 | 1,811 | -4.4% | -10.7 to +1.9 | Not settled |
| Area, µm² | 1,723 | 1,707 | -0.9% | -6.2 to +4.4 | Tie |
| MOSFETs without hold cells | 1,629 | 1,501 | -7.9% | -14.0 to -1.7 | Suggests a gain |

> **The jumps alone do not save 18 to 23%.** The locked table shows the jump adders that far below Sklansky, but there the jump adders got the full search and Sklansky's gates were sized only once. Most of that gap comes from the method.

**Main limits:** one chip library, 32 bits, one clock target (3.6 ns), open-source tools only, and few searches. At a relaxed 5 ns clock the jump adders are 5 to 6% *larger*. Inside a small ALU the gain is only 1 to 2% of the MOSFETs.

## Open questions

- Do the jumps help at all at equal effort? About 20 searches per side might tell, by a rough estimate.
- Does the method work on other adders, chip libraries and 64 bits?
- Would a commercial tool close the gap by itself?
- Does a smaller adder matter inside a full ALU?
- Why does the clean-up help some adders more than others?
- Would a manufactured chip agree?

## Reproducing the results

### Level 1: correctness and MOSFET counts (under a minute, needs only Python 3)

```
git clone https://github.com/MayankSarawgi/Adder_Study.git
cd Adder_Study
python3 verify/check.py
```

This proves that every locked, equal-effort and repeated-jump adder equals a + b + carry-in for **all** inputs, before and after layout, and recounts the MOSFETs against the published tables. It first breaks one adder on purpose to show that it would notice. The output should be:

```
self-test, adder broken on purpose: caught
locked adders, designs: 26 of 26 equal a + b + carry-in; MOSFET counts match the tables in 26 of 26
locked adders, finished layouts: 208 of 208 equal a + b + carry-in; MOSFET counts match the tables in 208 of 208
equal-effort textbook adders, designs: 9 of 9 equal a + b + carry-in
equal-effort textbook adders, finished layouts: 72 of 72 equal a + b + carry-in; MOSFET counts match the tables in 72 of 72
repeated jump searches, designs: 6 of 6 equal a + b + carry-in
repeated jump searches, finished layouts: 48 of 48 equal a + b + carry-in; MOSFET counts match the tables in 48 of 48
ALL GOOD
```

### Level 2: look at a layout

Open any `.gds` file in [KLayout](https://www.klayout.de/build.html), for example `1_locked_26_adders/layouts/jump_14_8_b.gds`.

### Level 3: rebuild one layout from the Verilog

Needs a Linux machine (x86-64) with [Nix](https://nixos.org/download) and about 15 GB of free disk. Setup downloads the chip tools and takes roughly 10 minutes. One layout takes 2 to 5 minutes.

```
bash verify/setup_tools.sh
bash verify/run_layout.sh 1_locked_26_adders/verilog/jump_14_8_b.v 45
```

Expected result:

```
delay 3.872 ns (slowest corner, after routing) | worst hold slack 0.116 ns
DRC errors: magic 0, klayout 0, routing 0 | LVS errors: 0
simulation of the finished netlist: 0 wrong of 40000
...
  jump_14_8_b.nl.v MOSFETs 1806
```

Compare it with the row `jump_14_8_b, 45` in `1_locked_26_adders/every_layout.csv`: 3.872 ns, 1,806 MOSFETs, hold slack 0.116 ns. The table in the report shows 3.87 ns and 1,764 MOSFETs because it averages 8 layouts (45 is one of them). To repeat the average, run 41 to 48.

Any adder works the same way. For the best cleaned-up Sklansky, `2_equal_effort_and_stress_test/verilog/sk_fair6.v` at 45, the expected result is 3.970 ns and 1,812 MOSFETs.

This was tested on 30 December 2026 with a fresh install of the tools: this adder and all nine equal-effort textbook adders gave exactly the same netlist and delay as the original runs, with no DRC or LVS errors.

## Folder map

| Folder | What is inside |
|---|---|
| `report/` | The open study report (PDF) and the proof log of the 120 equal-effort layouts |
| `verify/` | Scripts for checking the work, written to run on any machine |
| `1_locked_26_adders/` | The final locked set: `verilog/` (26), `layouts/` (GDS at 45%, one per adder), `netlists/` (all 208), `final_table.csv`, `every_layout.csv`, `every_pair.csv`, `RULES.md` (written before the runs), `scripts/` (`lock.py` makes the tables) |
| `2_equal_effort_and_stress_test/` | Textbook adders given the full method (`sk_fair` to `sk_fair6`, `ks_fair`, `hc_fair`, `bk_fair`), the search programs and logs, and every attempt to break the results (`ATTACKS.md`, `six_vs_six.txt`) |
| `3_repeated_jump_searches/` | Six jump adders from fresh, repeatable searches: Verilog, GDS, 48 netlists, search logs |
| `4_jump_point_rule/` | Which jump patterns work: predictions, 12 adders, GDS, netlists |
| `5_power/` | Energy results, wire data of 128 layouts, power scripts |
| `6_independent_rerun/` | Fresh rebuild of the top 7 adders: 103 layouts, comparison |
| `7_final_check/` | Second exact proof of 328 layouts with other tools, and three adders laid out before and after the clean-up |
| `archive/` | Earlier work. Some of its adder numbers are **out of date** and marked so. |

Names: `jump_14_8` means carry jumps of 2, 6, 14, 8 bits and `jump_10_12` means 2, 6, 10, 12. `sk`, `ks`, `hc`, `bk` are Sklansky, Kogge-Stone, Han-Carlson and Brent-Kung. `_sized` = gates sized once, `_fair` = full search and clean-up. The ending `_41` to `_48` is how tightly the layout is packed, in percent.

Older notes use the original folder names:
`FINAL_adder_numbers` = `1_locked_26_adders`, `stress_test_30Dec` = `2_...`, `search_variation_29Dec` = `3_...`, `jump_points_29Dec` = `4_...`, `power_30Dec` = `5_...`, `rerun_29Dec` = `6_...`, `final_report_30Dec` = `report`.

The scripts outside `verify/` are kept exactly as they ran, as a record. Their paths point at the machine they ran on (`/home/user/w`, `/mnt/project-files`), so they need editing before they run elsewhere.

## Tools used

| Tool | Version |
|---|---|
| LibreLane (runs the whole flow) | 3.0.17 |
| OpenROAD (placement, routing, timing) | 26Q3 |
| Yosys (reads the Verilog) | 0.71 |
| Magic | 8.3.703 |
| KLayout | 0.30.14 |
| Netgen (LVS) | 1.5.331 |
| Icarus Verilog (simulation) | 13.0 in `verify/` |
| SKY130 chip library (sky130A, `sky130_fd_sc_hd`) | open_pdks 1.0.471, build 97d0844 |

`verify/setup_tools.sh` installs exactly these. The chip tools come from one pinned Nix package set, 26.11.3765.6aa7b2cef3e5.

Locked rules: clock target 3.6 ns, synthesis setting DELAY 0, optimised at the slow (100 °C, 1.60 V) and fast (-40 °C, 1.95 V) corners, 8 layouts packed to 41 to 48%. Delay is read at the slow corner after routing. MOSFETs and area include hold cells.

## Known gaps

- GDS files are kept for one layout per adder (packed to 45%). The other 7 were not saved, but their final netlists are here and `verify/run_layout.sh` can rebuild them.
- The nine GDS files in `2_equal_effort_and_stress_test/layouts/` were built on 30 December, when this repository was made, because the original runs did not save any.
- The log of the 20,000 test additions mentioned in `RULES.md` was not found. The exact proof (level 1) covers the same question more strongly.
- `addm_ripple.v` contains two gates (8 MOSFETs) whose outputs are not used. They are counted in "MOSFETs as designed".
- Energy was measured for 16 of the 26 locked adders.
