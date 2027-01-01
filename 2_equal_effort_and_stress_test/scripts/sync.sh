#!/bin/bash
O=/mnt/project-files/alu_research/stress_test_30Dec; cd /home/user/w
cp ATTACKS.md $O/; cp *.py *.sh *.cpp *.tcl corner.v env.sh $O/scripts/; cp rtl/*_fair*.v rtl/*_16.v rtl/*_64.v $O/verilog/ 2>/dev/null; cp fair/*.log wd/*.log $O/searches/ 2>/dev/null
cp res.jsonl $O/all_runs.jsonl; cp cnt.json $O/counts.json; cat sta/*.txt > $O/corners_and_wires.txt; cat out/main/results.jsonl out/real/results.jsonl > $O/power_runs.jsonl; cp sp/res.txt $O/spice_runs.txt; cp recount.csv $O/
mkdir -p $O/netlists; for f in keep/*.nl.v; do t=$(basename $f); [ -s $O/netlists/$t.gz ] || gzip -c $f > $O/netlists/$t.gz; done
