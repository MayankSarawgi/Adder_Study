while pgrep -f "[x]args -a q1" >/dev/null || pgrep -f "bash [l]aunch.sh" >/dev/null; do sleep 3; done
for f in new/new_*[abk].v; do ./proof.sh $f 2>&1 | tail -1; done > /tmp/log/new_proofs.txt
exec xargs -a q2 -P4 -L1 ./one.sh
