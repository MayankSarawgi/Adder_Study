# Compare re-run with the locked set. Own statistics (Welch 95% range written out by hand, t value from scipy).
import json,csv,math,statistics as S,os,sys
from scipy.stats import t as Tdist
from measure import adder
F='/mnt/project-files/alu_research/FINAL_adder_numbers/'
N=dict(jump_14_8_a='Jump 2-6-14-8, a',jump_14_8_b='Jump 2-6-14-8, b',jump_10_12_a='Jump 2-6-10-12, a',jump_10_12_b='Jump 2-6-10-12, b',hybrid_small='Small hybrid',hybrid_fast='Fast hybrid',sk_sized='Sklansky')
M=('delay_ns','mosfets','area_um2')
lock={k:[] for k in N}
for r in csv.DictReader(open(F+'every_layout.csv')):
    if r['design'] in N: lock[r['design']].append({**{m:float(r[m]) for m in M},'u':float(r['utilisation'])})
A={};B={};C={};rows=[]
for l in open('res.jsonl'):
    r=json.loads(l); t=r['tag']
    if r.get('err'): print('ERR',t,r['err'][:200]); continue
    x=r['metrics']; a=adder(f'nl/{t}.nl.v'); assert a['registers']==98,(t,a)
    z=dict(delay_ns=3.6-x['timing__setup__ws'],mosfets=a['mosfets'],area_um2=a['area'],u=r['util'],nohold=a['mosfets_nohold'],hold=x['timing__hold__ws'],route=x.get('route__drc_errors'),ant=x.get('route__antenna_violation__count'),full=[x.get(k) for k in('magic__drc_error__count','klayout__drc_error__count','design__lvs_error__count')] if r['full'] else None)
    dict(A=A,B=B,C=C)[t[0]].setdefault(r['top'],{})[r['util']]=z; rows.append(dict(set='ABC'['ABC'.index(t[0])],design=r['top'],**{k:v for k,v in z.items() if k!='full'}))
def ci(p,q):
    a,b=S.variance(p)/len(p),S.variance(q)/len(q); d=S.mean(p)-S.mean(q); s=math.sqrt(a+b)
    if s==0: return d,d,d
    df=s**4/(a*a/(len(p)-1)+b*b/(len(q)-1)); h=Tdist.ppf(.975,df)*s; return d,d-h,d+h
def verdict(p,q):
    d,lo,hi=ci(p,q); m=S.mean(q); return 100*d/m,100*lo/m,100*hi/m,('tie' if abs(100*d/m)<3 or lo<=0<=hi else 'lower' if d<0 else 'higher')
v=lambda D,k,m:[z[m] for z in (D[k].values() if isinstance(D[k],dict) else D[k])]
if __name__=='__main__':
    print('--- A: exact repeats (45%)')
    for k,d in A.items():
        for u,z in d.items():
            o=[y for y in lock[k] if y['u']==u][0]; print(k,u,'SAME' if all(abs(z[m]-o[m])<1e-3*(100 if m=='area_um2' else 1) for m in M) else 'DIFFERENT',{m:(round(z[m],3),o[m]) for m in M},'DRC/kDRC/LVS',z['full'])
    print('--- B: new layouts')
    for k in N:
        if k in B and len(B[k])>2: print(f"{N[k]:20} n={len(B[k])}",*[f"{m}: {S.mean(v(B,k,m)):.2f} (locked {S.mean(v(lock,k,m)):.2f}, {100*(S.mean(v(B,k,m))/S.mean(v(lock,k,m))-1):+.1f}%, {verdict(v(B,k,m),v(lock,k,m))[3]})" for m in M],'min/max %.2f %.2f'%(min(v(B,k,'delay_ns')),max(v(B,k,'delay_ns'))),'worst hold %.3f'%min(v(B,k,'hold')),'route/ant',{(z['route'],z['ant']) for z in B[k].values()})
    print('--- verdicts'); ks=[k for k in N if k in B and len(B[k])>2]; same=tot=0
    for i,a in enumerate(ks):
        for b in ks[i+1:]:
            for m in M:
                o,n=verdict(v(lock,a,m),v(lock,b,m)),verdict(v(B,a,m),v(B,b,m)); tot+=1; same+=o[3]==n[3]
                if o[3]!=n[3] or b=='sk_sized': print('  ' if o[3]==n[3] else '**',N[a],'vs',N[b],m,'locked %+.1f [%+.1f,%+.1f] %s'%o,'| new %+.1f [%+.1f,%+.1f] %s'%n)
    print(same,'of',tot,'verdicts the same')
    if C:
        print('--- C: redesigned')
        for k in C: print(k,len(C[k]),*[f"{m} {S.mean(v(C,k,m)):.2f}" for m in M],{(z['route'],z['ant']) for z in C[k].values()})
        if 'new_sk' in C and len(C['new_sk'])>2:
            for k in C:
                if k!='new_sk' and len(C[k])>2: print(k,'vs new_sk',*['%s %+.1f [%+.1f,%+.1f] %s'%(m,*verdict(v(C,k,m),v(C,'new_sk',m))) for m in M])
    w=csv.DictWriter(open('rerun_every_layout.csv','w'),rows[0].keys()); w.writeheader(); w.writerows(rows)
