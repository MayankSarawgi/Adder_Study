> SUPERSEDED (29 Dec 2026): adder-alone numbers here are replaced by ../FINAL_adder_numbers. Kept only as a record. Full-core results are not affected.

# Audit of the adder results, 28 Dec 2026
Results: `recount.csv`, described below. The final numbers are in ../final_adder_report_30Dec_long_version.pdf.
- `recount.csv`: every rebuilt layout, with MOSFETs and area as reported before and with hold cells included.
- `results.jsonl`: raw results of the 141 rebuilt runs. d_ = slow-corner recipe, e_ and s_ = two-corner recipe, n42_ = small hybrid at a 4.2 ns target (new), r_ = register reuse.
- `netlists/`: final netlist of every rebuilt layout, so counts can be checked again.
- `scripts/`: mycount.py (count by following wires), cmpr.py (old against new), fin.py (statistics), prove.sh (exact proof), a4.py (25 Dec tables). Paths point at the machine they ran on. a2.py reads two web pages that are no longer in this repository.
