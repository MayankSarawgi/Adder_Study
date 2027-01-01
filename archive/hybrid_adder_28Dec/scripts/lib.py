# Dump NLDM tables at the slow corner for the small cell set the designer uses
import re
t=open('/home/user/pdk_dl/x/share/pdk/sky130A/libs.ref/sky130_fd_sc_hd/lib/sky130_fd_sc_hd__ss_100C_1v60.lib').read()
import sys; sys.path.insert(0,'.'); from adm import MOS,areas
A=areas()
def block(s,i):
    d=0; a=s.index('{',i)
    for m in re.finditer(r'[{}]',s[a:]):
        d+=1 if m[0]=='{' else -1
        if d==0: return s[a+1:a+m.start()]
def sub(s,kw): return [(m[1].strip('" '),block(s,m.start())) for m in re.finditer(r'(?<!\w)'+kw+r' ?\(([^)]*)\) ?\{',s)]
nums=lambda s:[float(x) for x in re.findall(r'-?\d[\d.e-]*',s)]
def tab(b): return [nums(re.search(k+r' ?\(([^;]*)\);',b,re.S)[1]) for k in('index_1','index_2','values')]
PINS=dict(inv='A',buf='A',nand2='A B',nor2='A B',a21oi='A1 A2 B1',o21ai='A1 A2 B1',nor2b='A B_N',nand2b='A_N B',xor2='A B',xnor2='A B',maj3='A B C',a21o='A1 A2 B1',o21a='A1 A2 B1',
  a21boi='A1 A2 B1_N',o21bai='A1 A2 B1_N',and2='A B',or2='A B',a22oi='A1 A2 B1 B2',a211oi='A1 A2 B1 C1',o211ai='A1 A2 B1 C1',a31oi='A1 A2 A3 B1',o31ai='A1 A2 A3 B1',nand3='A B C',nor3='A B C',dfxtp='CLK')
SZ=dict(inv=(1,2,4,8),buf=(1,2,4,6,8),nand2=(1,2,4),nor2=(1,2,4),nor2b=(1,2),nand2b=(1,2),maj3=(1,2),dfxtp=(2,),and2=(2,),or2=(1,2),xor2=(1,2),xnor2=(1,2))
out=open('opt/lib.txt','w')
for f,p in PINS.items():
    for s in SZ.get(f,(1,2,4)):
        n=f'{f}_{s}'; b=block(t,t.index(f'cell ("sky130_fd_sc_hd__{n}")')); pins=dict(sub(b,'pin'))
        o=[k for k in pins if k in('X','Y','Q')][0]
        arcs=[]
        for _,tb in sub(pins[o],'timing'):
            g=lambda k:(re.search(k+r' : "?([\w]+)"?;',tb) or [0,''])[1]
            if g('related_pin') not in p.split(): continue
            arcs.append((p.split().index(g('related_pin')),{'positive_unate':1,'negative_unate':-1,'non_unate':0}[g('timing_sense')],[tab(sub(tb,k)[0][1]) for k in('cell_rise','cell_fall','rise_transition','fall_transition')]))
        caps=[float(re.search(r'\n\s+capacitance : ([\d.]+)',pins[q])[1])*1000 for q in p.split()]
        print(f,s,MOS[n],A[n],len(caps),*caps,len(arcs),file=out)
        for q,sn,T in arcs:
            print(q,sn,file=out)
            for x,y,v in T: print(*x,*[a*1000 for a in y],*v,file=out); assert len(v)==49
print(open('opt/lib.txt').read().count('\n'))
