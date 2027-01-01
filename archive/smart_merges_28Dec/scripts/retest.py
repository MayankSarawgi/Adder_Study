import json,adm,statistics as S,collections
d=collections.defaultdict(dict)
for l in open('results.jsonl'):
    r=json.loads(l); t=r['tag']
    if t[:2] not in('e_','h_') : continue
    k,u=t[2:].rsplit('_',1)
    if k not in('hybrid_fast','lean_fast','hybrid_small','lean_c','step_2'): continue
    if r.get('err'): print(t,r['err'][:100]); continue
    c=adm.count(adm.nl(t)); d[k][(t[0],int(u))]=(r['min_ns'],c['mos'],c['area'],r['hold'],r['rdrc'],r['ant'])
for k,v in d.items():
    for nm,pick in(('first','e'),('retest','h'),('all','eh')):
        x=[a for (p,u),a in sorted(v.items(),key=lambda z:z[0][1]) if p in pick]
        n=[a[0] for a in x]; print(k,nm,len(x),'ns %.3f sd %.3f se %.3f [%.2f-%.2f]'%(S.mean(n),S.stdev(n),S.stdev(n)/len(n)**.5,min(n),max(n)),*['%.0f sd %.0f'%(S.mean([a[i] for a in x]),S.stdev([a[i] for a in x])) for i in(1,2)],'hold',round(min(a[3] for a in x),3),{a[4:] for a in x})
