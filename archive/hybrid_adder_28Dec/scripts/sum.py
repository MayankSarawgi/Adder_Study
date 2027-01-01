import json,collections,statistics as S,adm,csv
d=collections.defaultdict(list)
for l in open('results.jsonl'):
    r=json.loads(l)
    if r['tag'][:2]!='d_' or r.get('err'): continue
    c=adm.count(adm.nl(r['tag'])); k=r['tag'][2:].rsplit('_',1)
    d[k[0]].append((int(k[1]),r['min_ns'],c['mos'],c['area'],r['wire'],r['hold'],c['cells']))
w=csv.writer(open('summary.csv','w')); w.writerow('design layouts mean_ns min_ns max_ns mean_mosfets mean_area_um2 cells wire_um worst_hold_ns'.split())
rows=[]
for k,v in d.items():
    v=list(dict(((x[0],x) for x in v)).values()); f=lambda i:[x[i] for x in v]
    rows.append((k,len(v),round(S.mean(f(1)),3),min(f(1)),max(f(1)),round(S.mean(f(2))),round(S.mean(f(3))),round(S.mean(f(6))),round(S.mean(f(4))),round(min(f(5)),3)))
for r in sorted(rows,key=lambda r:r[2]): print(*r); w.writerow(r)
