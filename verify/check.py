"""Exact check of the adders. Needs only Python 3, no chip tools.
  python3 check.py                 every adder design and every finished layout netlist in this repository
  python3 check.py file.v [...]    only these files (.v designs, .nl.v or .nl.v.gz netlists)
For each file it proves sum = a + b + carry-in for all possible inputs (binary decision diagrams) and counts
the MOSFETs between the input and output registers. Counts are compared with the published tables."""
import re,sys,gzip,csv,json,collections,os,glob,multiprocessing as mp
H=os.path.dirname(os.path.abspath(__file__));R0=os.path.dirname(H)
M={r[0]:int(r[1]) for r in list(csv.reader(open(H+'/mosfets_per_cell.csv')))[1:]}
sys.setrecursionlimit(100000)
class B:
    def __init__(s): s.u={};s.n=[(999,0,0),(999,1,1)];s.c={}
    def mk(s,v,l,h):
        if l==h: return l
        k=(v,l,h);r=s.u.get(k)
        if r is None: r=s.u[k]=len(s.n);s.n.append(k)
        return r
    def ite(s,f,g,h):
        if f==1:return g
        if f==0:return h
        if g==h:return g
        if g==1 and h==0:return f
        k=(f,g,h);r=s.c.get(k)
        if r is not None:return r
        n=s.n;v=min(n[f][0],n[g][0],n[h][0])
        a=lambda x,i:n[x][i] if n[x][0]==v else x
        r=s.c[k]=s.mk(v,s.ite(a(f,1),a(g,1),a(h,1)),s.ite(a(f,2),a(g,2),a(h,2)));return r
def cell(b,t,p):
    N=lambda x:b.ite(x,0,1);A=lambda *x:x[0] if len(x)==1 else b.ite(x[0],A(*x[1:]),0);O=lambda *x:x[0] if len(x)==1 else b.ite(x[0],1,O(*x[1:]));X=lambda x,y:b.ite(x,N(y),y)
    g=p.get
    if t in('buf','clkbuf') or t.startswith(('dlygate','clkdlybuf','dlymetal')):return g('A')
    if t=='inv':return N(g('A'))
    if t=='xor2':return X(g('A'),g('B'))
    if t=='xnor2':return N(X(g('A'),g('B')))
    if t=='maj3':return O(A(g('A'),g('B')),A(g('A'),g('C')),A(g('B'),g('C')))
    m=re.fullmatch(r'(nand|nor|and|or)\d(b?)',t)
    if m:
        v=[N(w) if k.endswith('_N') else w for k,w in p.items()]
        r=A(*v) if 'and' in m[1] else O(*v);return N(r) if m[1][0]=='n' else r
    m=re.fullmatch(r'([ao])([\db]+?)([ao])(i?)',t) # general and-or family
    G=collections.defaultdict(list)
    for k,w in p.items(): G[k[0]].append(N(w) if k.endswith('_N') else w)
    inner,outer=(A,O) if t[0]=='a' else (O,A)
    r=outer(*[inner(*v) for v in G.values()])
    return N(r) if t.endswith('i') else r
OUT=('X','Y','Q')
def ref(b):
    V=lambda i:b.mk(i,0,1);c=V(0);S={}
    for i in range(32):
        x,y=V(1+2*i),V(2+2*i);h=b.ite(x,b.ite(y,0,1),y)
        S[f'sum[{i}]']=b.ite(h,b.ite(c,0,1),c);c=b.ite(x,b.ite(y,1,c),b.ite(y,c,0))
    S['cout']=c;return S
def go(f):
    t=(gzip.open(f,'rt') if f.endswith('.gz') else open(f)).read()
    design='.nl.v' not in f
    if design: t=t[t.index('module add32'):]
    drv={};al={}
    for c,n,body in re.findall(r'^\s*sky130_fd_sc_hd__(\w+)\s+(\\?\S+)\s*\((.*?)\);',t,re.M|re.S):
        if re.match('fill|decap|tap|diode',c):continue
        p={a:w.replace('\\','').replace(' ','').strip() for a,w in re.findall(r'\.(\w+)\s*\(([^()]*)\)',body)}
        o=[k for k in OUT if k in p]
        if not o: continue
        o=o[0];w=p.pop(o);drv[w]=(c,{k:v for k,v in p.items() if k not in('VPWR','VGND','VPB','VNB')})
    for a,x in re.findall(r'assign\s+(.*?)\s*=\s*(.*?);',t): al[a.replace('\\','').strip()]=x.replace('\\','').strip()
    b=B();val={'cin':(b.mk(0,0,1),0)}
    for i in range(32): val[f'a[{i}]']=(b.mk(1+2*i,0,1),0);val[f'b[{i}]']=(b.mk(2+2*i,0,1),0)
    F=re.compile(r'_\d+$|_1$')
    def ev(w):
        if w in val:return val[w]
        if w in al: r=ev(al[w])
        else:
            c,p=drv[w]
            if c.startswith('df'): q=ev(p['D']);r=(q[0],q[1]+1)
            else:
                v={k:ev(x) for k,x in p.items()};L={x[1] for x in v.values()};assert len(L)==1,(f,w,L)
                r=(cell(b,re.sub(r'_\d+$','',c),{k:x[0] for k,x in v.items()}),L.pop())
        val[w]=r;return r
    R=ref(b);bad=[k for k in R if ev(k)[0]!=R[k]];lat={ev(k)[1] for k in R}
    mos=hold=0
    for w,(c,p) in drv.items():
        if (design or w in val and val[w][1]==1) and not c.startswith('df'): mos+=M[c]   # designs: every gate in the file
    return f,bad,sorted(lat),mos

if __name__=='__main__':
    J=lambda *p:os.path.join(R0,*p); L='1_locked_26_adders'; E='2_equal_effort_and_stress_test'; S='3_repeated_jump_searches'
    # self-test: swap two inputs of one gate; the checker must notice
    t=open(J(L,'verilog','jump_14_8_b.v')).read(); m=re.sub(r'a21oi_1 u184 \(\.A1\((\w+)\), \.A2\((\w+)\), \.B1\((\w+)\)',r'a21oi_1 u184 (.A1(\3), .A2(\2), .B1(\1)',t); assert m!=t
    x=os.path.join(H,'broken_on_purpose.v'); open(x,'w').write(m); b=go(x)[1]; os.remove(x)
    print('self-test, adder broken on purpose:','caught' if b else 'NOT CAUGHT'); assert b
    want={}   # published MOSFET counts
    for r in csv.DictReader(open(J(L,'every_layout.csv'))): want[J(L,'netlists',f"{r['design']}_{r['utilisation']}.nl.v.gz")]=int(r['mosfets'])
    for r in csv.DictReader(open(J(L,'final_table.csv'))): want[J(L,'verilog',r['design']+'.v')]=int(r['mosfets_as_designed'])
    for k,v in json.load(open(J(E,'counts.json'))).items():
        if k.startswith('fair_'): want[J(E,'netlists',k+'.nl.v.gz')]=v[0]
    for r in csv.DictReader(open(J(S,'every_layout.csv'))): want[J(S,'netlists','C_%s_%s.nl.v.gz'%(r['design'],r['utilisation'].split('.')[0]))]=int(r['mosfets'])
    G=lambda *p:sorted(glob.glob(J(*p)))
    sets=[('given files',[os.path.abspath(f) for f in sys.argv[1:]])] if sys.argv[1:] else [
        ('locked adders, designs',G(L,'verilog','*.v')),('locked adders, finished layouts',G(L,'netlists','*.gz')),
        ('equal-effort textbook adders, designs',[f for f in G(E,'verilog','*_fair*.v') if 'alu_' not in f]),('equal-effort textbook adders, finished layouts',G(E,'netlists','fair_*.gz')),
        ('repeated jump searches, designs',G(S,'verilog','*.v')),('repeated jump searches, finished layouts',G(S,'netlists','*.gz'))]
    wrong=0
    with mp.Pool() as P:
        for name,fs in sets:
            R=P.map(go,fs,chunksize=1); ok=sum(not r[1] for r in R); c=[(r[3],want[r[0]]) for r in R if r[0] in want]; same=sum(a==b for a,b in c)
            print(f'{name}: {ok} of {len(R)} equal a + b + carry-in'+(f'; MOSFET counts match the tables in {same} of {len(c)}' if c else ''))
            if sys.argv[1:]: [print(' ',os.path.basename(r[0]),'MOSFETs',r[3]) for r in R]
            wrong+=len(R)-ok+len(c)-same
            for r in R:
                if r[1]: print('  WRONG',r[0],r[1][:4])
                if r[0] in want and want[r[0]]!=r[3]: print('  COUNT DIFFERS',r[0],r[3],want[r[0]])
    print('ALL GOOD' if not wrong else f'{wrong} PROBLEMS'); sys.exit(bool(wrong))
