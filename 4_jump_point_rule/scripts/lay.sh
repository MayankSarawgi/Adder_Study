#!/bin/bash
# after the searches: keep the smallest checked adder of each pattern, prove it, lay it out 8 times under the locked rules
cd /home/user/w
while pgrep -f '[a]rgs -a ql' >/dev/null; do sleep 2; done
: > qlay0; : > qlay1; : > /tmp/log/pick.txt; : > /tmp/log/proof.txt
while read p sp M; do t=jp_${p//-/_}; b=$(for g in f/${p}_$M.g*.log; do grep 'check OK' $g | sed -E "s|.* mos ([0-9]+) .*|\1 $g|"; done | sort -n | head -1); echo "$p $b" >> /tmp/log/pick.txt; set -- $b
 sed -E "0,/^module /s/^module \S+/module $t/" ${2%.log}.v > rtl/$t.v; ./proof.sh rtl/$t.v 2>&1 | tail -1 >> /tmp/log/proof.txt
 echo C_${t}_45 $t rtl/$t.v 45 full >> qlay0; for u in 41 42 43 44 46 47 48; do echo $u C_${t}_$u $t rtl/$t.v $u >> qlay1; done; done < ql
(cat qlay0; sort -s -n -k1,1 qlay1 | cut -d' ' -f2-) > qlay
xargs -a qlay -P4 -L1 ./one.sh
while read p sp M; do t=jp_${p//-/_}; ./post.sh C_${t}_45; done < ql > /tmp/log/post.txt 2>&1
echo LAYDONE >> /tmp/log/post.txt
