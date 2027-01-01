import sys,re,csv,profsum
run=sys.argv[1]; A,B,S=profsum.go(run)
t=open(f're/{run}.nom_ss_100C_1v60/log').read(); t=t[t.find('(Setup)'):]
i=t.find('Startpoint'); q=t[i:t.find('Startpoint',i+30)]
clk=float(re.search(r'([\d.]+) \^ _\d+_/CLK',q)[1])     # when the clock reaches the operand registers
w=csv.writer(open(f'profile_{run}.csv','w')); w.writerow('bit,a_arrival_ns,b_arrival_ns,sum_arrival_ns,sum_needed_by_ns,sum_load_pF'.split(','))
r=lambda x:'' if x is None else round(x-clk,2)
for i in range(32):
    o=S['out'][f'add_out[{i}]']; w.writerow([i,r(A.get(i)),r(B.get(i)),r(o[0]),r(o[0]+o[1]),round(o[2],4)])
o=S['out'].get('add_cout') 
if o: w.writerow(['carry_out','','',r(o[0]),r(o[0]+o[1]),round(o[2],4)])
print(run,'clk',clk)
