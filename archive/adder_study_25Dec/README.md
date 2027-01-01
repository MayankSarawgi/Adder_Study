> SUPERSEDED (29 Dec 2026): adder-alone numbers here are replaced by ../FINAL_adder_numbers. Kept only as a record. Full-core results are not affected.

# ALU adder study, 25 Dec 2026

Final write-up of the adder work: ../final_adder_report_30Dec_long_version.pdf

- `rtl_adders/`, `rtl_cores/`: Verilog. `map*` are adders built directly from sky130 gates. `_v0`, `_v1`, `_v2` are equivalent rewrites, used to measure noise.
- `layouts_adders/`: finished adder layouts (GDS, PNG).
- `core_sk_recipe_AREA3_107MHz.gds/.png` and `core_sk_recipe_DELAY0.gds`: finished 2-stage Sklansky cores, 11 ns target.
- `core_r7_*`: finished Sklansky and Kogge-Stone cores, 7 ns target (118 and 111 MHz).
- `all.csv`: every run. Use the `post_` columns (after routing). The `pre_ns` column is a stale synthesis value: ignore it.
- `re_e.txt` (11 ns target) and `re_t7.txt` (7 ns target): slack in seconds at the slow corner, before final wiring. Period = target minus slack.
- Run prefixes: `a_`/`m_` adder alone (tool-built / hand-mapped); `n_` core, default settings; `e_` DELAY 0, `e3_` AREA 3 and `t7_` AREA 3 at 7 ns, stopped before final wiring; `f_`, `h_`, `r7_` the same three, fully routed.
- `scripts/one3.py` runs one design, `scripts/re.sh` re-times it at the slow corner, `scripts/ana7.py` prints the core table. Paths inside point at the machine they ran on.
