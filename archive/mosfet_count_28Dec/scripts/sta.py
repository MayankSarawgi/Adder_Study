import re,json,bisect,sys,glob
import cnt
t=open('pdk/share/pdk/sky130A/libs.ref/sky130_fd_sc_hd/lib/sky130_fd_sc_hd__ss_100C_1v60.lib').read()
def block(s,i):
    d=0
    for j in range(s.index('{',i),len(s)):
        d+= (s[j]=='{')-(s[j]=='}')
        if d==0: return s[s.index('{',i)+1:j]
def sub(s,kw): return [(m[1].strip('" '),block(s,m.start())) for m in re.finditer(r'(?<![\w])'+kw+r'\s*\(([^)]*)\)\s*\{',s)]
def tab(b):
    f=lambda k:[float(x) for x in re.findall(r'[-\d.e]+',re.search(k+r'\s*\(([^;]*)\)\s*;',b,re.S)[1])]
    x,y,v=f('index_1'),f('index_2'),f('values'); return x,y,[v[i*len(y):(i+1)*len(y)] for i in range(len(x))]
def look(T,a,b):
    x,y,v=T
    def loc(q,p): i=min(max(bisect.bisect(q,p)-1,0),len(q)-2); return i,(p-q[i])/(q[i+1]-q[i])
    i,u=loc(x,a); j,w=loc(y,b)
    return (v[i][j]*(1-u)+v[i+1][j]*u)*(1-w)+(v[i][j+1]*(1-u)+v[i+1][j+1]*u)*w
CELL={}
def cell(n):
    if n in CELL: return CELL[n]
    b=block(t,re.search(r'cell\s*\(\s*"?sky130_fd_sc_hd__'+n+r'"?\s*\)',t).start())
    cap={};arcs=[];area=float(re.search(r'\barea\s*:\s*([\d.]+)',b)[1])
    for p,pb in sub(b,'pin'):
        c=re.search(r'(?<!_)\bcapacitance\s*:\s*([\d.]+)',pb)
        if 'direction : "input"' in pb: cap[p]=float(c[1])
        for _,tb in sub(pb,'timing'):
            rp=re.search(r'related_pin\s*:\s*"(\w+)"',tb)[1]; s=re.search(r'timing_sense\s*:\s*"(\w+)"',tb)[1]
            arcs.append((p,rp,s,{k:tab(sub(tb,k)[0][1]) for k in('cell_rise','cell_fall','rise_transition','fall_transition')}))
    CELL[n]=(area,cap,arcs); return CELL[n]
def sta(f,slew=0.1,load=0.002):
    s=open(f).read(); I=[(m[1],dict(re.findall(r'\.(\w+)\s*\(\s*(\\\S+|[^()\s]+)\s*\)',m[2]))) for m in re.finditer(r'sky130_fd_sc_hd__(\w+)\s+\S+\s*\((.*?)\);',s,re.S)]
    ld={};drv={}
    for c,p in I:
        a,cap,arcs=cell(c)
        for k,n in p.items():
            if k in cap: ld[n]=ld.get(n,0)+cap[k]
            else: drv[n]=(c,p,k)
    AT={}; lev={}
    def at(n):
        if n in AT: return AT[n]
        if n not in drv: lev[n]=0; AT[n]={'r':(0,slew),'f':(0,slew)}; return AT[n]
        c,p,k=drv[n]; o={}; L=ld.get(n,0)+(load if re.match(r'(sum|cout)',n) else 0)
        for out,rp,sn,T in cell(c)[2]:
            if out!=k or rp not in p: continue
            ia=at(p[rp])
            for e in 'rf':
                for ie in {'positive_unate':e,'negative_unate':'f' if e=='r' else 'r','non_unate':'rf'}[sn]:
                    w='rise' if e=='r' else 'fall'
                    d=ia[ie][0]+look(T['cell_'+w],ia[ie][1],L); tr=look(T[w+'_transition'],ia[ie][1],L)
                    if e not in o: o[e]=(d,tr)
                    else: o[e]=(max(o[e][0],d),max(o[e][1],tr))
        lev[n]=1+max(lev[x] for q,x in p.items() if q in cell(c)[1]); AT[n]=o; return o
    sys.setrecursionlimit(9999)
    ends=[n for n in drv if re.match(r'(sum|cout)',n)]
    w=max(ends,key=lambda n:max(v[0] for v in at(n).values()))
    return max(v[0] for v in AT[w].values()),lev[w],sum(cell(c)[0] for c,_ in I),max((sum(x==n for _,p in I for x in p.values())-1) for n in drv)
R={}
for k in('ripple','bk','hc','sk','ks'):
    for tag in('map16','add','map32','syn32'):
        f=f'g16/{tag}_{k}.v' if tag[:3]=='map' else f'out/{tag}_{k}.nl.v'
        C=cnt.ver(f); s=cnt.summ(C); d=sta(f); R[f'{tag}_{k}']=(s['cells'],s['mos'],s['logical'],*d); print(tag,k,s['cells'],s['mos'],s['logical'],'delay %.2f lev %d area %.0f maxfan %d'%d)
json.dump(R,open('adders.json','w'))
print()
for f in sorted(glob.glob('out/op*.nl.v'))+sorted(glob.glob('out/dse*.nl.v'))+sorted(glob.glob('out/full32*.nl.v')):
    s=cnt.summ(cnt.ver(f)); print(f[4:-5],s['cells'],s['mos'],s['logical'],{k:v for k,v in s.items() if k[:2]=='m_'})
