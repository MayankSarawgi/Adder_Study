# noise statistics from raw per-layout delays
import json,statistics as S,collections,math,itertools,random
from scipy import stats
import numpy as np
W='/tmp/w/'; d=collections.defaultdict(dict)
for f,p in(('hybrid_adder_28Dec',('d',)),('smart_merges_28Dec',('e','h','s'))):
    for l in open(W+f+'/results.jsonl'):
        r=json.loads(l); q=r['tag'].split('_')[0]
        if r.get('err') or q not in p: continue
        k,u=r['tag'].split('_',1)[1].rsplit('_',1); d[(q if q=='d' else 'n')+':'+k][int(u)]=r['min_ns']
def cmp(a,b):
    x,y=[list(d[k].values()) for k in(a,b)]; r=stats.ttest_ind(x,y,equal_var=False); ci=r.confidence_interval(.95)
    c=sorted(set(d[a])&set(d[b])); 
    print(f'{a:18} vs {b:18} n={len(x)},{len(y)} diff {S.mean(x)-S.mean(y):+.3f} ns ({100*(S.mean(x)/S.mean(y)-1):+.1f}%) 95%CI [{ci.low:+.3f},{ci.high:+.3f}] = [{100*ci.low/S.mean(y):+.1f}%,{100*ci.high/S.mean(y):+.1f}%] p={r.pvalue:.3f} MWU p={stats.mannwhitneyu(x,y).pvalue:.3f}; a slower in {sum(d[a][u]>d[b][u] for u in c)}/{len(c)} same-util pairs')
for a,b in [('d:p350a','d:z_sk'),('d:p335a','d:z_sk'),('d:p335a','d:p350a'),('d:p350a','d:z_hc'),('d:p350a','d:addm_ks'),('d:p350a','d:x_sk'),('d:z_bk','d:z_sk'),
 ('n:lean_fast','n:hybrid_fast'),('n:lean_c','n:hybrid_small'),('n:lean_c','n:hybrid_fast'),('n:hybrid_small','n:hybrid_fast'),('n:step_2','n:hybrid_small'),('n:lean_fast','n:lean_c'),('n:lean_e','n:hybrid_fast'),('n:hybrid_fast','n:sk_sized'),('n:hybrid_small','n:sk_sized'),
 ('n:jump_14_8_a','n:jump_14_8_b'),('n:jump_10_12_a','n:jump_10_12_b'),('n:jump_14_8_b','n:lean_fast'),('n:jump_14_8_b','n:hybrid_fast')]: cmp(a,b)
J14=[*d['n:jump_14_8_a'].values(),*d['n:jump_14_8_b'].values()]; J10=[*d['n:jump_10_12_a'].values(),*d['n:jump_10_12_b'].values()]
r=stats.ttest_ind(J14,J10,equal_var=False);c=r.confidence_interval();print('jump14 vs jump10',S.mean(J14)-S.mean(J10),c.low,c.high,r.pvalue)
print('spread (max-min)/mean per design with >=3:',{k:round(100*(max(v.values())-min(v.values()))/S.mean(v.values()),1) for k,v in d.items() if len(v)>=3})
print('CV pooled 3.6ns designs %.2f%%'%(100*math.sqrt(S.mean([(S.stdev(v.values())/S.mean(v.values()))**2 for k,v in d.items() if len(v)>=3 and S.mean(v.values())<5]))))
for k in ('n:lean_fast','n:hybrid_fast','n:sk_sized','n:step_2','n:lean_b'): print(k,sorted(d[k].items()))
# summary stats t for mos/area from retest file
import re
R={}
for l in open(W+'smart_merges_28Dec/retest_8_layouts.txt'):
    if ' all 8' in l:
        m=re.search(r'^(\S+) all 8 .*\] (\d+) sd (\d+) (\d+) sd (\d+)',l); R[m[1]]=list(map(int,m.groups()[1:]))
for a,b in(('lean_fast','hybrid_fast'),('lean_c','hybrid_small'),('lean_c','hybrid_fast'),('lean_fast','hybrid_small'),('step_2','hybrid_small')):
    for n,i in(('MOSFETs',0),('area',2)):
        r=stats.ttest_ind_from_stats(R[a][i],R[a][i+1],8,R[b][i],R[b][i+1],8,equal_var=False); se=math.hypot(R[a][i+1],R[b][i+1])/8**.5
        print(a,b,n,'%.1f%%'%(100*(R[a][i]/R[b][i]-1)),'approx 95%% +-%.1f%%'%(100*2.2*se/R[b][i]),'p=%.2g'%r.pvalue)
