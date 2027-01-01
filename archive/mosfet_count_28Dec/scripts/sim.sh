f=$1; n=$(basename $f .v); Z=$(ls -d zip/*/)
case $n in dse*) lat=2; [[ $n == *_s1_* ]] && lat=1; /nix/store/0w1x0a5dfmmx59yynfpcswpbl4ansvj7-iverilog-13.0/bin/iverilog -g2012 -s tb -DDUT=$n -Ptb.LAT=$lat -Ptb.NR=${n##*_r} -o out/$n.vvp g16/tb.v $Z/sim/icg_sim_model.v $f;;
*) /nix/store/0w1x0a5dfmmx59yynfpcswpbl4ansvj7-iverilog-13.0/bin/iverilog -g2012 -s tba -o out/$n.vvp g16/tba.v /mnt/project-files/alu_research/adder_study_25Dec/scripts/cells.v $f;; esac
echo "$n $(/nix/store/0w1x0a5dfmmx59yynfpcswpbl4ansvj7-iverilog-13.0/bin/vvp out/$n.vvp | grep -E 'RESULT|MISM|errors' | tail -2)"
