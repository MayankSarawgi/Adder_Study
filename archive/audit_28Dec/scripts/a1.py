import json,statistics as S,collections,csv
def load(f): return [json.loads(l) for l in open(f)]
for name,pre in(('hybrid_adder_28Dec',('d_',)),('smart_merges_28Dec',('e_','h_','s_'))):
    R=load(name+'/results.jsonl'); print('#####',name,len(R),'runs; prefixes',collections.Counter(r['tag'].split('_')[0] for r in R)); print('errors',[ (r['tag'],r['err'][:120]) for r in R if r.get('err')])
    dup=[t for t,c in collections.Counter(r['tag'] for r in R).items() if c>1]; print('duplicate tags',dup)
    d=collections.defaultdict(dict)
    for r in R:
        if r.get('err') or r['tag'].split('_')[0]+'_' not in pre: continue
        k,u=r['tag'].split('_',1)[1].rsplit('_',1); d[k].setdefault(u+r['tag'][0],[]).append(r)
    for k,v in d.items():
        x=[z[-1] for z in v.values()]; n=[a['min_ns'] for a in x]
        print(k,len(x),'mean %.3f min %.3f max %.3f sd %.3f'%(S.mean(n),min(n),max(n),S.stdev(n) if len(n)>1 else 0),'T',{a['T'] for a in x},'strat',{a['strat'] for a in x},'utils',sorted(v),'hold %.3f'%min(a['hold'] for a in x),'wire %.0f'%S.mean(a['wire'] for a in x),'rdrc/ant',{(a['rdrc'],a['ant']) for a in x},'allfail',all(a['ws']<0 for a in x))
    print('FULL CHECK runs:')
    for r in R:
        if r.get('drc') not in(None,'None'): print(r['tag'],r['top'],r['T'],r['util'],r['min_ns'],'hold',round(r['hold'],3),'drc',r['drc'],r['kdrc'],'lvs',r['lvs'],'ant',r['ant'])
