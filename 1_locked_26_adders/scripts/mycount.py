# own recount: walk the final netlist by connectivity, no name-based skipping. adder = every logic cell between Q of input flops and D of output flops
import re,sys,glob,collections
SP='/home/user/pdk_dl/x/share/pdk/sky130A/libs.ref/sky130_fd_sc_hd/spice/sky130_fd_sc_hd.spice'
M={};cur=None
for l in re.sub(r'\n\+',' ',open(SP).read()).splitlines():
    t=l.split()
    if not t: continue
    if t[0].lower()=='.subckt': cur=t[1][17:];M[cur]=0
    elif t[0].lower()=='.ends': cur=None
    elif cur and re.search(r'fet_01v8|special_[np]fet',l): M[cur]+=1
def nets(f):
    G=[]
    for c,n,b in re.findall(r'^\s*sky130_fd_sc_hd__(\w+)\s+(\\?\S+)\s*\((.*?)\);',open(f).read(),re.M|re.S):
        p={a:w.strip().replace('\\','').replace(' ','') for a,w in re.findall(r'\.(\w+)\s*\(([^()]*)\)',b)}
        G.append((c,n.replace('\\',''),p))
    return G
OUT={'X','Y','Q','Q_N','HI','LO','COUT','SUM'}
def split(f):
    G=[g for g in nets(f) if not re.match('fill|decap|tap|diode',g[0])]
    drv={g[2][o]:i for i,g in enumerate(G) for o in OUT if o in g[2]}
    ff=[i for i,g in enumerate(G) if g[0].startswith('df')]
    fan=collections.defaultdict(list)
    for i,g in enumerate(G):
        for k,w in g[2].items():
            if k not in OUT and k not in('VPWR','VGND','VPB','VNB'): fan[w].append((i,k))
    def reach(s,step):
        seen=set(); st=list(s)
        while st:
            i=st.pop()
            for j in step(i):
                if j not in seen and not G[j][0].startswith('df'): seen.add(j); st.append(j)
        return seen
    fwd=lambda i:[j for o in OUT if o in G[i][2] for j,k in fan[G[i][2][o]] if k!='CLK']
    bwd=lambda i:[drv[w] for k,w in G[i][2].items() if k not in OUT and k!='CLK' and w in drv]
    path=reach(ff,fwd)&reach(ff,bwd)
    return G,path,ff
if __name__=='__main__':
    sys.path.insert(0,'.'); import adm
    for tag in sys.argv[1:]:
        f=adm.nl(tag); G,path,ff=split(f); a=adm.count(f)
        mine=sum(M[G[i][0]] for i in path)
        sk=lambda n:bool(adm.SKIP.match(n))
        exc=[G[i][:2] for i in path if sk(G[i][1])]; extra=[g[:2] for i,g in enumerate(G) if i not in path and not sk(g[1]) and not g[0].startswith('df')]
        print(tag,'reported-method',a['mos'],'by connectivity',mine,'| skipped by name but between registers:',sum(M[c] for c,_ in exc),collections.Counter(re.sub(r'\d+','',n)+':'+c for c,n in exc).most_common(3),'| counted but not between registers',extra[:4],len(extra))
