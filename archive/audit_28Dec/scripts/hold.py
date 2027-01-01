import sys,re,collections; from mycount import *; sys.path.insert(0,'.'); import adm
for tag in sys.argv[1:]:
    G,path,ff=split(adm.nl(tag)); drv={g[2][o]:g for g in G for o in OUT if o in g[2]}; fan=collections.defaultdict(list)
    for g in G:
        for k,w in g[2].items():
            if k not in OUT: fan[w].append(g)
    C=collections.Counter(); ex=[]
    for i in path:
        c,n,p=G[i]
        if n.startswith('hold'):
            a=drv.get(p['A']); s=fan[p['X']]
            q=lambda g:'FLOP' if g and g[0].startswith('df') else 'hold' if g and g[1].startswith('hold') else 'adder gate' if g else 'pin'
            C[(q(a),'->',tuple(sorted({q(x) for x in s})))]+=1
            if len(ex)<4: ex.append((n,p['A'],a[1],a[0],'->',p['X'],[(x[1],x[0]) for x in s][:3]))
    print(tag,dict(C)); print('   ',ex)
