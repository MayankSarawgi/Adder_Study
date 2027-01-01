# summary of stress layouts: python3 summ.py [baseline]
import json,re,collections,statistics as S,os,sys
from measure import adder
from scipy import stats
B=sys.argv[1] if len(sys.argv)>1 else 'sk_sized'
C=json.load(open('cnt.json')) if os.path.exists('cnt.json') else {}
D=collections.defaultdict(lambda:collections.defaultdict(list))
for l in open('res.jsonl'):
    r=json.loads(l); f=f"keep/{r['tag']}.nl.v"
    if r.get('err') or not os.path.exists(f): print('ERR',r['tag'],r.get('err','')[:100]); continue
    if r['tag'] not in C: m=adder(f); C[r['tag']]=[m['mosfets'],m['area'],m['mosfets_nohold'],m['hold_cells']]
    p,k,u=re.match(r'([^_]+)_(.*)_(\d+)$',r['tag']).groups(); D[p][k].append((r['min_ns'],*C[r['tag']]))
json.dump(C,open('cnt.json','w'))
def cmp(p,q):
    d=100*(S.mean(p)/S.mean(q)-1)
    if min(len(p),len(q))<2: return f'{d:+.1f}?'
    c=stats.ttest_ind(p,q,equal_var=False).confidence_interval(); return f"{d:+.1f}{'~' if abs(d)<3 or c.low<=0<=c.high else '*'}"
if __name__=='__main__':
    for p in D:
        print('==',p,'(ns, mosfets, um2, mosfets without hold; % vs',B,'; ~ tie * real)')
        for k,v in sorted(D[p].items(),key=lambda z:S.mean(x[1] for x in z[1])):
            b=D[p].get(B) or D[p].get('alu_'+B) or next((D[p][x] for x in D[p] if x.startswith(B)),None); c=list(zip(*v))
            print(f'  {k:16} n={len(v)}',*[f'{S.mean(c[i]):8.2f} {cmp(c[i],list(zip(*b))[i]) if b else "":>7}' for i in range(4)],'hold %.0f'%S.mean(c[4]))
