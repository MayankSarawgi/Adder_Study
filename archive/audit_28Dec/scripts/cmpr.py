# rebuilt vs recorded, plus both MOSFET/area counts
import json,re,collections,statistics as S,sys,csv
from mycount import split,M; sys.path.insert(0,'.'); import adm
A=adm.areas(); old={}
for f in('hybrid_adder_28Dec','smart_merges_28Dec'):
    for l in open(f'/tmp/w/{f}/results.jsonl'):
        r=json.loads(l)
        if not r.get('err'): old[r['tag']]=r
nm={'hybrid_small':'p350a','hybrid_fast':'p335a','sk_sized':'z_sk','hc_sized':'z_hc','ks_sized':'z_ks','bk_sized':'z_bk','sk_shared_xor':'x_sk','sk_on_odd_bits':'x_lf2'}
d=collections.defaultdict(list); same=0;diff=[];new=[]
for l in open('results.jsonl'):
    r=json.loads(l); t=r['tag']
    if r.get('err'): print('ERR',t,r['err'][:200]); continue
    q,k=t.split('_',1); k,u=k.rsplit('_',1); k2='old_ripple' if k=='addm_ripple' and q=='e' else k
    c=[p+'_'+(nm.get(k,k) if q=='d' else k2)+'_'+u for p in(q,'h','g')]; o=next((old[x] for x in c if x in old),None)
    if not o: new.append(t)
    elif (o['min_ns'],o['area'],o['wire'])==(r['min_ns'],r['area'],r['wire']): same+=1
    else: diff.append((t,o['min_ns'],r['min_ns'],o['area'],r['area']))
    G,path,ff=split(adm.nl(t)); a=adm.count(adm.nl(t)); h=[G[i][0] for i in path if G[i][1].startswith('hold')]
    d[q+':'+k].append(dict(u=int(u),ns=r['min_ns'],mos=a['mos'],area=a['area'],full=sum(M[G[i][0]] for i in path),farea=sum(A[G[i][0]] for i in path),nh=len(h),fail=r['ws']<0,hold=r['hold']))
print('reproduced exactly',same,'different',diff,'no old record',new)
R={}
for k,v in d.items():
    f=lambda x:S.mean(z[x] for z in v); R[k]=v
    print(f"{k:20} n={len(v)} ns {f('ns'):.3f} mos {f('mos'):.0f} area {f('area'):.0f} | with hold cells mos {f('full'):.0f} area {f('farea'):.0f} hold cells {f('nh'):.1f} | mos-other {f('full')-f('mos')-8*f('nh'):.1f}")
json.dump(R,open('audit.json','w'))
