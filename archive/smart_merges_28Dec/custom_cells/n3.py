import sys; sys.argv=['x','std_hi']; src=open('run.py').read().split('# which design')[0]; exec(src)
import numpy as np,itertools
# carry arrives last; block inputs settled. Same driver (inv_1 + 2 fF wire) and 9 fF load on the final output
s=H+'Vin in 0 PWL(0 0 5n 0 5.08n 1.6 12n 1.6 12.08n 0 20n 0)\nVl L 0 0\nVh H 0 1.6\n'
def drv(n,inv): return (hd(f'i{n}a','inv_2','in',f'k{n}')+hd(f'i{n}b','inv_1',f'k{n}',f'c{n}') if not inv else hd(f'i{n}a','inv_2','in',f'k{n}')+hd(f'i{n}c','inv_2',f'k{n}',f'm{n}')+hd(f'i{n}b','inv_1',f'm{n}',f'c{n}'))+f'Cc{n} c{n} 0 2f\n'
s+=drv('A',0)+hd('A1','o21ai_1','cA L H','oA')          # block ready (full merge done earlier): one small gate
s+=drv('B',0)+hd('B1','a21oi_1','cB H L','wB')+'Cw wB 0 2f\n'+hd('B2','o21ai_1','wB L H','oB')  # two last merges in a row
s+=drv('D',0)+'XD1 L H L H cD 0 VPWR oD n3hi\n'            # nested cell
s+=''.join(f'Cl{x} o{x} 0 9f\n' for x in 'ABD')+'.tran 0.01n 20n\n.control\nrun\nset wr_singlescale\nset wr_vecnames\nwrdata n3.dat v(cA) v(oA) v(cB) v(oB) v(cD) v(oD)\n.endc\n.end\n'
run('n3',s); d=np.loadtxt('n3.dat',skiprows=1); t=d[:,0]*1e9
def cr(c,a,b):
    m=(t>a)&(t<b); y=d[m,c]-.8; z=np.where(np.sign(y[:-1])!=np.sign(y[1:]))[0][-1]; tt=t[m]; return tt[z]+(tt[z+1]-tt[z])*y[z]/(y[z]-y[z+1])
for i,n in enumerate(['full merge done early + small last merge (6+4+6=16T)','two last merges in a row (12T)','one nested merge (10T)']):
    print(n,['%.3f'%(cr(2+2*i,a,b)-cr(1+2*i,a,b)) for a,b in((5,11.9),(12,20))])
# truth table of the nested cell
v=[x for x in itertools.product((0,1),repeat=5)]
s=H; 
for i,p in enumerate('G2 P2 G1 P1 C'.split()): s+=f'V{p} {p} 0 PWL('+' '.join(f'{j*4}n {1.6*x[i]} {j*4+3.9}n {1.6*x[i]}' for j,x in enumerate(v))+')\n'
s+='X1 G2 P2 G1 P1 C 0 VPWR o n3hi\nC1 o 0 9f\n.tran 0.02n 128n\n.control\nrun\nset wr_singlescale\nset wr_vecnames\nwrdata n3t.dat v(o)\n.endc\n.end\n'
run('n3t',s); d=np.loadtxt('n3t.dat',skiprows=1); bad=0
for j,x in enumerate(v):
    if x[0]>x[1] or x[2]>x[3]: continue
    g2,p2,g1,p1,c=x; e=1-(g2|p2&(g1|p1&c)); bad+=abs(d[np.searchsorted(d[:,0],(j*4+3.7)*1e-9),1]-1.6*e)>.08
print('nested cell wrong states (inclusive inputs, 18 legal):',bad)
