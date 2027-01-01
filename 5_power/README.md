# Power of the locked adders, 30 Dec 2026
Speed, MOSFETs and area are unchanged (../FINAL_adder_numbers). Rules written first: RULES_POWER.md.
- power_table.csv: 16 adders, mean of 8 layouts. power_every_layout.csv: every run (vec = random or small). power_every_pair.csv: comparisons (e = energy, ed = energy x delay, eda = energy x delay x area) with 95% range and tie verdict.
- raw_results.jsonl, wire_data/ (SPEF of all 128 layouts, so nothing needs rebuilding next time), scripts/, page/.
- Change from the rules: rule 1 says all 26 adders; 16 were measured (all textbook adders, the ten fastest designs, sum-reuse ripple). Not measured: Lean A, B, D, F, Sklansky odd bits, Lean small 1-4, shared-bottom ripple.
- The PDF of the full report (../full_report_30Dec) predates the power section; page/ here has it.
