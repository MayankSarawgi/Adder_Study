cd ~/w; f=$1; n=$(basename $f .v); top=$n; T=11500; rec=speed
LIB=$PWD/pdk/share/pdk/sky130A/libs.ref/sky130_fd_sc_hd/lib/sky130_fd_sc_hd__ss_100C_1v60.lib
case $n in add_*|syn32_*) top=add32; T=1000;; op*) rec=area;; dse*) t=$(awk -v d=$n '$1==d{print $2}' zip/*/flow/clocks.txt); [ -n "$t" ] && T=$(awk "BEGIN{print int($t*1000)}");; esac
cat > out/$n.abc <<A
strash; balance; rewrite -l; refactor -l; balance; rewrite -l -z; balance;
dch -f; map -B 0.9; buffer -c; topo; upsize -c; dnsize -c; stime -p
A
printf 'set_driving_cell sky130_fd_sc_hd__inv_2\nset_load 0.0334\n' > out/$n.constr
if [ $rec = area ]; then ABC="abc -liberty $LIB"; else ABC="abc -liberty $LIB -constr out/$n.constr -D $T -script out/$n.abc"; fi
cat > out/$n.ys <<Y
read_liberty -lib $LIB
read_verilog $f
hierarchy -check -top $top
synth -top $top -flatten
dfflibmap -liberty $LIB
$ABC
setundef -zero
splitnets
hilomap -singleton -hicell sky130_fd_sc_hd__conb_1 HI -locell sky130_fd_sc_hd__conb_1 LO
opt_clean -purge
tee -o out/$n.stat stat -liberty $LIB
write_verilog -noattr -noexpr -nohex -nodec out/$n.nl.v
Y
yowasp-yosys -q -l out/$n.log out/$n.ys >/dev/null 2>out/$n.err; echo $n $? $(grep 'Chip area' out/$n.stat | awk '{print $NF}') $(grep -oE 'Delay = *[0-9.]+ ps' out/$n.log | tail -1)
