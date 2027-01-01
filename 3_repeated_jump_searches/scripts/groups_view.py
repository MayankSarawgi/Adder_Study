# per-net view of a jump adder: which bits a wire covers, where MOSFETs sit, carries reused
import re,sys,csv,collections
MOS={r[0]:int(r[1]) for r in list(csv.reader(open('/mnt/project-files/alu_research/mosfet_count_28Dec/mosfets_per_cell.csv')))[1:]}
def an(fn):
    t=open(fn).read(); t=t[t.index('module add32'):]
    sup={'cin':frozenset([-1])}
    for i in range(32):
        for x in 'ab': sup[f'{x}[{i}]']=frozenset([i])
    G=[];drv={};fan=collections.Counter()
    for c,n,b in re.findall(r'sky130_fd_sc_hd__(\w+) (\w+) \((.*?)\);',t):
        p=re.findall(r'\.(\w+)\(([^)]*)\)',b); G.append((c,p[-1][1],[w for _,w in p[:-1]]))
    for c,o,i in G:
        sup[o]=frozenset().union(*[sup[x] for x in i]); drv[o]=(c,i)
        for x in i: fan[x]+=1
    r=collections.Counter(); 
    for c,o,i in G:
        s=sup[o];m=MOS[c]; k=c.rsplit('_',1)
        r['total']+=m; r['gates']+=1; r['upsize']+=m-MOS[k[0]+'_1'] if k[0]+'_1' in MOS else 0
        if o.startswith('sum'): r['sum row']+=m
        elif len(s)==1: r['bottom row']+=m
        elif k[0] in('inv','buf'): r['inverters']+=m
        elif -1 in s: r['merges, true carries']+=m; r['n true-carry gates']+=1
        else: r['merges, groups']+=m; r['n group gates']+=1
        if len(s)>1 and not o.startswith('sum'): r['bits %02d-%02d'%(max(s)//8*8,max(s)//8*8+7)]+=m
    gr=sorted({(max(s),min(s)) for c,o,i in G for s in [sup[o]] if len(s)>1 and not o.startswith('sum')})
    r['distinct groups']=len(gr); r['true carries']=len([1 for a,b in gr if b==-1])
    car={}
    for i in range(32):
        # top bit(s) of carry wires used by sum i: 
        q=f'sum[{i}]'; 
        if q in drv: car[i]=sorted({max(sup[x]) for x in drv[q][1] if -1 in sup[x]})
    r['sum from late select']=sum(1 for i,v in car.items() if v and i-1 not in v)
    return r,gr,fan
if __name__=='__main__':
    R={f.split('/')[-1][:-2]:an(f) for f in sys.argv[1:]}
    ks=[];[ks.append(k) for r in R.values() for k in r[0] if k not in ks]
    print('%-22s'%'',*['%12s'%k[-12:] for k in R])
    for k in sorted(ks): print('%-22s'%k,*['%12d'%r[0][k] for r in R.values()])
    for k,r in R.items():
        d=collections.defaultdict(list); [d[a].append(b) for a,b in r[1]]
        print(k,' '.join(f'{a}:'+','.join(map(str,sorted(b,reverse=True))) for a,b in sorted(d.items())))
