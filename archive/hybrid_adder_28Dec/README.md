> SUPERSEDED (29 Dec 2026): adder-alone numbers here are replaced by ../FINAL_adder_numbers. Kept only as a record. Full-core results are not affected.

# Hybrid 32-bit adder, 28 Dec 2026
- `verilog/`: `hybrid_small.v` (main result), `hybrid_fast.v`, sized baselines (`*_sized.v`), one-idea-at-a-time versions (`sk_shared_xor`, `hc_shared_xor`, `sk_on_odd_bits`). Every file includes test registers; the adder is module `add32`.
- `layouts/`: finished GDS and PNG of both hybrids (DRC and LVS clean).
- `summary.csv`: averages over layouts, adder only (no test registers, clock tree, pin buffers). Names map as p350a = hybrid_small, p335a = hybrid_fast, z_* = *_sized, x_sk/x_hc/x_lf2 = one-idea versions, addm_* = original 25 Dec adders.
- `results.jsonl`: every run. Prefix d_ = main recipe (3.6 ns target, optimise at the slow corner, 3 utilisations), o_ = 25 Dec recipe, f_/g_ = full checks (g_ also optimises hold at the fast corner), b_/c_ = 3.2 ns target trials. `area` there is the whole test chip.
- `scripts/`: `pfx.cpp` search and gate sizing (needs `lib.txt` from `lib.py`), `tb.v`/`tb.sh` function test, `lay.sh` layout, `adm.py`/`sum.py` tables. Paths point at the machine they ran on.
