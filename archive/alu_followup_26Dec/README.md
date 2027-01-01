# ALU follow-up, 26 Dec 2026

Results: `all.csv`, `re_v.txt` and the `profile_*.csv` files described below.

- `layouts/`: finished layouts (GDS, PNG) of the improved 2, 3 and 4-stage cores.
- `rtl/`: every core version. `mkz4` = improved 2-stage, `mkz3` = improved 3-stage, `mp4` = 4-stage, `base` = unchanged, `p1` = 1-stage, `p3` = unchanged 3-stage. Names starting with `m` use hand-mapped adders (`mk` = Kogge-Stone, otherwise Sklansky). `_v1`, `_v2` are equivalent rewrites used as repeats.
- `re_v.txt`: slow-corner slack in seconds before final wiring. Period = T minus slack. Prefix `v_` first pass, `w_` harder target.
- `profile_*.csv`: arrival, deadline and load for each adder bit, in ns after the operand registers are clocked. `w_mkz4_v0` is the improved 2-stage core.
- `scripts/mkvar2.py` makes the cores, `simv.sh` tests them, `step.sh` lays one out, `addprof.sh` and `pcsv.py` make the adder profiles, `gl.sh` re-tests a finished layout. Paths point at the machine they ran on.
