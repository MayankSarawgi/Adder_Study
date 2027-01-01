printf '%s\n' "new_14_8_a 0,2,8,22,30 501" "new_14_8_b 0,2,8,22,30 502" "new_10_12_a 0,2,8,18,30 503" "new_10_12_b 0,2,8,18,30 504" | xargs -P4 -L1 ./search.sh
until grep -q ALL_OK /tmp/log/setup.out; do sleep 2; done
exec xargs -a q1 -P4 -L1 ./one.sh
xargs -a q2 -P4 -L1 ./one.sh
