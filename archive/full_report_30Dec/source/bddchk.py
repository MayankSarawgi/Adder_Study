import re,sys,gzip,csv,json,collections,multiprocessing as mp
M={r[0]:int(r[1]) for r in list(csv.reader(open('/home/user/w/mosfets_per_cell.csv')))[1:]}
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
    if not f.endswith('.gz'): t=t[t.index('module add32'):]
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
        if w in val and val[w][1]==1 and not c.startswith('df'): mos+=M[c]
    return f.split('/')[-1].split('.')[0],bad,sorted(lat),mos
if __name__=='__main__':
    # self-test: a broken adder must be caught
    t=open('v/jump_14_8_b.v').read();m=re.sub(r'a21oi_1 u184 \(\.A1\((\w+)\), \.A2\((\w+)\), \.B1\((\w+)\)',r'a21oi_1 u184 (.A1(\3), .A2(\2), .B1(\1)',t);assert m!=t;open('mut.v','w').write(m);print('broken on purpose:',go('mut.v')[1][:4])
    fs=sys.argv[1:]
    with mp.Pool() as P: R=P.map(go,fs,chunksize=2)
    T={}
    for r in csv.DictReader(open('/mnt/project-files/alu_research/FINAL_adder_numbers/every_layout.csv')): T[r['design']+'_'+r['utilisation']]=int(r['mosfets'])
    ok=sum(not r[1] for r in R);print('equal to a+b+cin:',ok,'of',len(R),'register stages',{tuple(r[2]) for r in R})
    print([r[:2] for r in R if r[1]][:5]); d=[(r[0],r[3],T[r[0]]) for r in R if r[0] in T]
    print('counts match',sum(a==b for _,a,b in d),'of',len(d),[x for x in d if x[1]!=x[2]][:6])
