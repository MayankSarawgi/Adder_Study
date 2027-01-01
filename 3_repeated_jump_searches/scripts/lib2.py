# Liberty tables (slow corner) + truth tables for a wide gate set -> opt/lib2.txt
import re,sys,itertools; sys.path.insert(0,'/home/user/w')
from adm import MOS,areas
A=areas()
t=open('/home/user/pdk_dl/x/share/pdk/sky130A/libs.ref/sky130_fd_sc_hd/lib/sky130_fd_sc_hd__ss_100C_1v60.lib').read()
def block(s,i):
    a=s.index('{',i); d=0
    for m in re.finditer(r'[{}]',s[a:]):
        d+=1 if m[0]=='{' else -1
        if d==0: return s[a+1:a+m.start()]
def sub(s,kw): return [(m[1].strip('" '),block(s,m.start())) for m in re.finditer(r'(?<!\w)'+kw+r' ?\(([^)]*)\) ?\{',s)]
nums=lambda s:[float(x) for x in re.findall(r'-?\d[\d.e-]*',s)]
def tab(b): return [nums(re.search(k+r' ?\(([^;]*)\);',b,re.S)[1]) for k in('index_1','index_2','values')]
F='''inv buf nand2 nor2 nand3 nor3 nand4 nor4 nand2b nor2b nand3b nor3b and2 or2 and2b or2b and3 or3 a21oi o21ai a21o o21a a21boi o21bai a21bo o21ba a22oi o22ai a22o o22a
a31oi o31ai a31o o31a a211oi o211ai a211o o211a a221oi o221ai a311oi o311ai a32oi o32ai a2111oi o2111ai a2bb2oi o2bb2ai xor2 xnor2 mux2 mux2i maj3 a41oi o41ai'''.split()
out=open('opt/lib2.txt','w'); n=0
dff=['dfxtp']
for f in F+dff:
    for s in ((2,) if f=='dfxtp' else (1,2,4,8) if f in('inv','buf') else (1,2,4)):
        c=f'{f}_{s}'; i=t.find(f'cell ("sky130_fd_sc_hd__{c}")')
        if i<0: continue
        b=block(t,i); pins=dict(sub(b,'pin')); o=[k for k in pins if k in('X','Y','Q')][0]
        ins=['CLK'] if f=='dfxtp' else [k for k in pins if k!=o]
        tt=0
        if f!='dfxtp':
            e=re.search(r'\n\s+function : "([^"]*)"',pins[o])[1].replace('!',' not ').replace('&',' and ').replace('|',' or ')
            for v in range(1<<len(ins)): tt|=bool(eval(e,{},{p:v>>k&1 for k,p in enumerate(ins)}))<<v
        arcs=[]
        for _,tb in sub(pins[o],'timing'):
            g=lambda k:(re.search(k+r' : "?([\w]+)"?;',tb) or [0,''])[1]
            if g('related_pin') not in ins or not sub(tb,'cell_rise'): continue
            arcs.append((ins.index(g('related_pin')),{'positive_unate':1,'negative_unate':-1,'non_unate':0}[g('timing_sense')],[tab(sub(tb,k)[0][1]) for k in('cell_rise','cell_fall','rise_transition','fall_transition')]))
        caps=[float(re.search(r'\n\s+capacitance : ([\d.]+)',pins[q])[1])*1000 for q in ins]
        print(f,s,MOS[c],A[c],o,len(ins),*ins,*caps,tt,len(arcs),file=out); n+=1
        for q,sn,T in arcs:
            print(q,sn,file=out)
            for x,y,v in T: print(*x,*[a*1000 for a in y],*v,file=out); assert len(v)==49
        if s==1: print(f,MOS[c],A[c],ins,bin(tt),len(arcs))
print(n)
