# final table from the 26 x 8 layouts; rules in RULES.md
import json,re,glob,collections,statistics as S,csv,shutil,gzip,os
from scipy import stats
from mycount import split,M; import adm,cnt
A=adm.areas(); F='/mnt/project-files/alu_research/FINAL_adder_numbers/'
NAMES=dict(hybrid_small='Small hybrid',hybrid_fast='Fast hybrid',sk_sized='Sklansky',hc_sized='Han-Carlson',ks_sized='Kogge-Stone',bk_sized='Brent-Kung',addm_ripple='Ripple',sk_shared_xor='Sklansky, shared XOR',sk_on_odd_bits='Sklansky, odd bits only',lean_fast='Lean fast',lean_a='Lean A',lean_b='Lean B',lean_c='Lean C',lean_d='Lean D',lean_e='Lean E',lean_mix='Lean F',jump_14_8_a='Jump 2-6-14-8, a',jump_14_8_b='Jump 2-6-14-8, b',jump_10_12_a='Jump 2-6-10-12, a',jump_10_12_b='Jump 2-6-10-12, b',step_1='Lean small 1',step_2='Lean small 2',step_3='Lean small 3',step_4='Lean small 4',smallest='Shared-bottom ripple',tiny='Sum-reuse ripple')
R={}
for l in open('results.jsonl'):
    r=json.loads(l); p,x=r['tag'].split('_',1); k,u=x.rsplit('_',1)
    if r.get('err') or r['T']!=3.6 or p not in('e','s','F','G','h') or k not in NAMES: continue
    o=R.setdefault(k,{}).get(int(u))
    if o and (o['min_ns'],o['area'],o['wire'])!=(r['min_ns'],r['area'],r['wire']): print('REPEAT DIFFERS',r['tag'],o['tag'],o['min_ns'],r['min_ns'])
    if not o or r['stop'] is None: R[k][int(u)]=r
def nl(t): 
    f=f'fin_nl/{t}.nl.v'; return f if os.path.exists(f) else adm.nl(t)
D={};rows=[]
for k in NAMES:
    assert sorted(R[k])==list(range(41,49)),(k,sorted(R[k]))
    src=('sv/' if os.path.exists(f'sv/{k}.v') else 'hv/')+k+'.v'; t=open(src).read(); t=t[t.index('module add32'):]
    pre=sum(M[c] for c in re.findall(r'hd__(\w+) u',t)); D[k]=[]
    for u,r in sorted(R[k].items()):
        f=nl(r['tag']); G,path,ff=split(f); h=[i for i in path if G[i][1].startswith('hold')]; a=adm.count(f)
        full=sum(M[G[i][0]] for i in path); fa=sum(A[G[i][0]] for i in path); hm=sum(M[G[i][0]] for i in h); ha=sum(A[G[i][0]] for i in h)
        if full-hm!=a['mos']: print('COUNT METHODS DIFFER',k,u,full-hm,a['mos'])
        D[k].append(dict(design=k,name=NAMES[k],utilisation=u,delay_ns=r['min_ns'],mosfets=full,area_um2=round(fa,1),hold_cells=len(h),mosfets_without_hold=full-hm,area_without_hold=round(fa-ha,1),worst_hold_slack_ns=round(r['hold'],3),route_drc=r['rdrc'],antenna=r['ant'],setup_fails=r['ws']<0,tag=r['tag'],drc=r['drc'],kdrc=r['kdrc'],lvs=r['lvs'],pre=pre))
        with open(f,'rb') as i,gzip.open(f"{F}netlists/{k}_{u}.nl.v.gz",'wb') as o: shutil.copyfileobj(i,o)
m=lambda k,x:S.mean(z[x] for z in D[k])
w=csv.writer(open(F+'every_layout.csv','w')); K=[x for x in D['tiny'][0] if x not in('drc','kdrc','lvs','pre')]; w.writerow(K); [w.writerow([z[x] for x in K]) for v in D.values() for z in v]
w=csv.writer(open(F+'final_table.csv','w')); w.writerow('design name layouts clock_target_ns delay_ns delay_min delay_max mosfets area_um2 mosfets_without_hold area_without_hold hold_cells mosfets_as_designed drc_lvs_errors worst_hold_slack_ns'.split())
T=[]
for k,v in sorted(D.items(),key=lambda q:m(q[0],'delay_ns')):
    full=[z for z in v if z['lvs'] not in(None,'None')]; e=[int(z[x]) for z in full for x in('drc','kdrc','lvs')]
    row=[k,NAMES[k],8,3.6,round(m(k,'delay_ns'),2),round(min(z['delay_ns'] for z in v),2),round(max(z['delay_ns'] for z in v),2),round(m(k,'mosfets')),round(m(k,'area_um2')),round(m(k,'mosfets_without_hold')),round(m(k,'area_without_hold')),round(m(k,'hold_cells')),v[0]['pre'],sum(e) if e else 'none',min(z['worst_hold_slack_ns'] for z in v)]
    T.append(row); w.writerow(row); print(*row,'| setup all fail',all(z['setup_fails'] for z in v),'route/ant',{(z['route_drc'],z['antenna']) for z in v})
def cmp(a,b,x):
    p,q=[[z[x] for z in D[k]] for k in(a,b)]; r=stats.ttest_ind(p,q,equal_var=False); c=r.confidence_interval(); n=S.mean(q); d=100*(S.mean(p)/n-1)
    return d,100*c.low/n,100*c.high/n,('tie' if abs(d)<3 or c.low<=0<=c.high else 'lower' if d<0 else 'higher')
w=csv.writer(open(F+'every_pair.csv','w')); w.writerow('design against measure change_pct low95 high95 verdict'.split())
for a in D:
    for b in D:
        if a!=b:
            for x in('delay_ns','mosfets','area_um2','mosfets_without_hold','area_without_hold'):
                c=cmp(a,b,x); w.writerow([NAMES[a],NAMES[b],x,*[round(y,1) for y in c[:3]],c[3]])
json.dump(D,open(F+'data.json','w'))
if __name__=='__main__':
    P=[('hybrid_small','sk_sized'),('hybrid_fast','sk_sized'),('hybrid_fast','hybrid_small'),('hybrid_small','hc_sized'),('hybrid_small','ks_sized'),('hybrid_small','bk_sized'),('sk_shared_xor','sk_sized'),('sk_on_odd_bits','sk_shared_xor'),('hybrid_small','sk_on_odd_bits'),('lean_fast','hybrid_fast'),('lean_fast','hybrid_small'),('lean_c','hybrid_small'),('lean_c','hybrid_fast'),('step_2','hybrid_small'),('step_1','hybrid_small'),('step_3','hybrid_small'),('step_4','hybrid_small'),('jump_14_8_a','jump_10_12_a'),('jump_14_8_a','jump_10_12_b'),('jump_14_8_b','jump_10_12_a'),('jump_14_8_b','jump_10_12_b'),('jump_14_8_a','lean_fast'),('jump_14_8_b','lean_fast'),('jump_14_8_a','hybrid_small'),('jump_14_8_b','hybrid_small'),('jump_14_8_b','hybrid_fast'),('jump_14_8_b','sk_sized'),('jump_14_8_a','sk_sized'),('jump_14_8_a','jump_14_8_b'),('tiny','addm_ripple'),('smallest','addm_ripple'),('tiny','smallest')]
    for a,b in P: print(NAMES[a],'vs',NAMES[b],' | '.join('%s %+.1f [%+.1f,%+.1f] %s'%(x[:14],*cmp(a,b,x)) for x in('delay_ns','mosfets','area_um2','mosfets_without_hold','area_without_hold')))
