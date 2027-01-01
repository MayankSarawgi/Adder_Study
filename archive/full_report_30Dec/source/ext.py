import re,json,csv,collections,statistics as S
import klayout.db as db
F='/mnt/project-files/alu_research/'
MOS={r[0]:int(r[1]) for r in list(csv.reader(open('mosfets_per_cell.csv')))[1:]}
out={'g':{},'l':{}}
for d in 'jump_14_8_b jump_14_8_a jump_10_12_a jump_10_12_b hybrid_small hybrid_fast sk_sized hc_sized ks_sized'.split():
    t=open(f'v/{d}.v').read();t=t[t.index('module add32'):]
    sup={'cin':{-1}};dep={'cin':0};by={};G=[]
    for i in range(32):
        for x in'ab': sup[f'{x}[{i}]']={i};dep[f'{x}[{i}]']=0
    for c,n,b in re.findall(r'hd__(\w+) (\w+) \((.*?)\);',t):
        p=re.findall(r'\.(\w+)\(([^)]*)\)',b);o=p[-1][1];ins=[w for _,w in p[:-1]];s=set().union(*[sup[w] for w in ins]);sup[o]=s;dep[o]=1+max(dep[w] for w in ins)
        k=re.sub(r'_\d+$','',c);r='s' if o.startswith('sum') else 'b' if len(s)==1 else 'i' if k in('inv','buf') else 'c' if -1 in s else 'g'
        by[o]=len(G);G.append([r,max(max(s),0),dep[o],[by[w] for w in ins if w in by],MOS[c]])
    w='sum[31]';path=[]
    while w in by:
        path.append(by[w]);q=[v for v in re.findall(r'\.\w+\(([^)]*)\)',re.search(r'\(([^;]*\.[XY]\('+re.escape(w)+r'\))\);',t)[1])[:-1] if -1 in sup[v]];w=max(q,key=lambda v:dep[v]) if q else None
    out['g'][d]=dict(n=G,p=path,cnt=collections.Counter(g[0] for g in G))
    ly=db.Layout();ly.read(f'g/{d}.gds');top=ly.top_cell();cells=[];L=ly.dbu
    for i in top.each_inst():
        n=i.cell.name
        m=re.search(r'sky130_fd_sc_hd__(\w+)',n)
        if not m: continue
        c=m[1]
        if re.match('fill|decap|tap|diode',c):continue
        k=0 if c.startswith('df') else 1 if c.startswith('dlygate') else 2 if re.match('clk|buf',c) else 3
        bl=ly.find_layer(236,0);bx=i.bbox(bl) if bl is not None and not i.bbox(bl).empty() else i.bbox()
        cells.append([k,round(bx.left*L,1),round(bx.bottom*L,1),round(bx.width()*L,1)])
    die=top.bbox(ly.find_layer(235,4)) if ly.find_layer(235,4) is not None else top.bbox()
    out['l'][d]=dict(die=[round(x*L,2) for x in(die.left,die.bottom,die.right,die.top)],cells=cells)
    print(d,len(G),sum(g[4] for g in G),out['g'][d]['cnt'],'steps',max(g[2] for g in G),[ (G[i][1],G[i][2]) for i in path][::-1],out['l'][d]['die'],collections.Counter(c[0] for c in cells),bx.height()*L)
json.dump(out,open('draw.json','w'),separators=(',',':'))
