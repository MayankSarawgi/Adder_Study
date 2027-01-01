import json,collections,statistics as S,csv
from scipy import stats
D={}
for f in ('/mnt/project-files/alu_research/power_30Dec/raw_results.jsonl','out/main/results.jsonl','out/real/results.jsonl'):
    for l in open(f):
        r=json.loads(l)
        if r.get('xor')!='avg' or r['wrong'] or r['unannotated']: 
            if r['wrong'] or r['unannotated']: print('SKIP',r['design'],r['util'],r['vec'],r['wrong'],r['unannotated'])
            continue
        D.setdefault((r['vec'],r['design']),{})[r['util']]=(r['energy_pJ'],r['energy_pJ']-r['hold_total']*r['period']*1e3)
def cmp(p,q):
    d=100*(S.mean(p)/S.mean(q)-1)
    if len(p)<3: return f'{d:+.1f}'
    c=stats.ttest_ind(p,q,equal_var=False).confidence_interval(); n=S.mean(q)/100; return f"{d:+.1f} [{c.low/n:+.1f},{c.high/n:+.1f}] {'tie' if abs(d)<3 or c.low<=0<=c.high else 'REAL'}"
for v in ('random','small','sub','addr','pc'):
    print('==',v)
    for (q,k),x in sorted(D.items(),key=lambda z:S.mean(a[0] for a in z[1].values())):
        if q!=v or k in('tiny','addm_ripple'): continue
        e=[a[0] for a in x.values()]; h=[a[1] for a in x.values()]
        out=[cmp(e,[a[0] for a in D[v,b].values()]) if (v,b) in D else '' for b in('sk_sized','sk_fair')]
        print(f'{k:14} n={len(e)} {S.mean(e):.3f} pJ | vs locked SK {out[0]} | vs fair SK {out[1]} | no-hold {S.mean(h):.2f}')
