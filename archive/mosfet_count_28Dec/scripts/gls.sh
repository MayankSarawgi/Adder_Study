n=$1; lat=2; [[ $n == *_s1_* ]] && lat=1; Z=$(ls -d zip/*/)
srcs=$(for c in $(grep -ohE 'sky130_fd_sc_hd__\w+' out/$n.nl.v | sort -u); do b=${c#sky130_fd_sc_hd__}; echo lib/cells/${b%_*}/$c.v; done)
/nix/store/0w1x0a5dfmmx59yynfpcswpbl4ansvj7-iverilog-13.0/bin/iverilog -g2012 -DFUNCTIONAL -DUNIT_DELAY='#0.1' -s tb -DDUT=$n -Ptb.LAT=$lat -Ptb.NR=${n##*_r} -o gl/$n.vvp -I lib/cells $(for c in $(grep -ohE 'sky130_fd_sc_hd__\w+' out/$n.nl.v | sort -u); do b=${c#sky130_fd_sc_hd__}; echo -I lib/cells/${b%_*}; done | sort -u) g16/tb.v $srcs out/$n.nl.v 2>gl/$n.err
echo "$n $(timeout 100 /nix/store/0w1x0a5dfmmx59yynfpcswpbl4ansvj7-iverilog-13.0/bin/vvp gl/$n.vvp | grep -E 'RESULT' )" ; grep -m2 error gl/$n.err
