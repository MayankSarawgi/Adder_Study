import subprocess,re,itertools,sys
P='/home/user/pdk_dl/x/share/pdk/sky130A'
H=f'''* t
.lib {P}/libs.tech/ngspice/sky130.lib.spice ss
.include {P}/libs.ref/sky130_fd_sc_hd/spice/sky130_fd_sc_hd.spice
.include cells.sp
.temp 100
Vdd VPWR 0 1.6
'''
hd=lambda n,c,ins,out:f'X{n} {ins} 0 0 VPWR VPWR {out} sky130_fd_sc_hd__{c}\n'
def run(name,s):
    open(name+'.sp','w').write(s); return subprocess.run(['ngspice','-b',name+'.sp'],capture_output=True,text=True).stdout
# which design under test: maps (inputs) -> body
D={
 'std_hi':('G1 P1 G0 P0',lambda:hd('u1','a21oi_1','G0 P1 G1','O1')+hd('u2','nand2_1','P0 P1','O2')),
 'm9_hi':('G1 P1 G0 P0',lambda:'Xu G1 P1 G0 P0 0 VPWR O1 O2 m9hi\n'),
 'std_lo':('G1 P1 G0 P0',lambda:hd('u1','o21ai_1','G0 P1 G1','O1')+hd('u2','nor2_1','P0 P1','O2')),
 'm9_lo':('G1 P1 G0 P0',lambda:'Xu G1 P1 G0 P0 0 VPWR O1 O2 m9lo\n'),
}
k=sys.argv[1]; pins,body=D[k]; pins=pins.split(); lo=k.endswith('lo')
# legal block states: kill, propagate, generate; inclusive or exclusive propagate
def f(v):
    g1,p1,g0,p0=v; 
    if lo: g1,p1,g0,p0=[1-x for x in v]
    g=g1|p1&g0; p=p1&p0; return (g,p) if lo else (1-g,1-p)
out=[]
for kind,G in (('inclusive',(1,1)),('exclusive',(1,0))):
    st=[(0,0),(0,1),G]; vec=[a+b for a in st for b in st]
    if lo: vec=[tuple(1-x for x in v) for v in vec]
    # walk through every ordered pair of states: checks DC levels and transitions
    seq=[vec[0]]
    for a in vec:
        for b in vec: 
            if a!=b: seq+=[a,b]
    per=4; s=H
    for i,p in enumerate(pins):
        pts=[];last=None
        for j,v in enumerate(seq):
            if last is not None: pts+=[f'{j*per}n {1.6*last}']
            pts+=[f'{j*per+.08 if j else 0}n {1.6*v[i]}']; last=v[i]
        s+=f'V{p} in{p} 0 PWL({" ".join(pts)})\n'+hd(f'd{p}a','inv_2',f'in{p}',f'b{p}')+hd(f'd{p}b','inv_1',f'b{p}',p)+f'Cw{p} {p} 0 2f\n'
    s+=body()+'C1 O1 0 9f\nC2 O2 0 9f\n'
    s+=f'.tran 0.02n {len(seq)*per}n\n.control\nrun\nset wr_singlescale\nset wr_vecnames\noption numdgt=5\nwrdata {k}_{kind}.dat {" ".join("v("+p+")" for p in pins)} v(o1) v(o2) i(Vdd)\n.endc\n.end\n'
    run(f'{k}_{kind}',s)
    import numpy as np
    d=np.loadtxt(f'{k}_{kind}.dat',skiprows=1); t=d[:,0]*1e9; bad=0; worst=0; dl={}
    def cross(col,t0,t1):
        m=(t>=t0-.01)&(t<=t1); y=d[m,col]-.8; tt=t[m]; z=np.where(np.sign(y[:-1])!=np.sign(y[1:]))[0]
        return None if len(z)==0 else tt[z[-1]]+(tt[z[-1]+1]-tt[z[-1]])*y[z[-1]]/(y[z[-1]]-y[z[-1]+1])
    for j,v in enumerate(seq):
        e=f(v); r=np.searchsorted(t,j*per+per-.05)
        for c in(0,1):
            err=abs(d[r,5+c]-1.6*e[c]); worst=max(worst,err); bad+=err>.08
        if j:
            ti=[x for x in (cross(1+i,j*per,j*per+per) for i in range(4)) if x is not None]
            for c in(0,1):
                to=cross(5+c,j*per,j*per+per)
                if ti and to and f(seq[j-1])[c]!=e[c]:
                    nm=('G' if c==0 else 'P')+('rise' if e[c] else 'fall'); dl.setdefault(nm,[]).append(to-max(ti))
    q=-np.trapezoid(d[:,7],t)*1.6*1e3/len(seq)
    print(k,kind,'states+transitions',len(seq),'wrong levels',bad,'worst level error V %.3f'%worst,{a:'%.3f/%.3f'%(max(b),sum(b)/len(b)) for a,b in dl.items()},'fJ per step %.1f'%q)
