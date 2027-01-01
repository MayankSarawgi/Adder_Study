import json,csv,statistics as S,sys
from compare import A,B,C,lock,verdict,N,M
v=lambda d,m:[z[m] for z in d]
old={}
for r in csv.DictReader(open('/mnt/project-files/alu_research/rerun_29Dec/rerun_every_layout.csv')):
    if r['design'].startswith('new_'): old.setdefault(r['design'],[]).append({m:float(r[m]) for m in M})
D={k:list(x.values()) for k,x in C.items()}
for k,x in sorted(D.items()): print(k,len(x),*['%s %.2f'%(m,S.mean(v(x,m))) for m in M],'range %.2f-%.2f'%(min(v(x,'delay_ns')),max(v(x,'delay_ns'))),'hold %.3f'%min(v(x,'hold')),{(z['route'],z['ant']) for z in x},[z['full'] for z in x if z['full']],*['| vs Sklansky %s %+.1f [%+.1f,%+.1f] %s'%(m[:5],*verdict(v(x,m),v(lock['sk_sized'],m))) for m in M])
for k,x in sorted(D.items()):
    p='jump_'+k[4:-2]
    for q in 'ab': print(k,'vs locked',p+'_'+q,*['%s %+.1f %s |'%(m[:5],*[verdict(v(x,m),v(lock[p+'_'+q],m))[i] for i in(0,3)]) for m in M])
for t in('14_8','10_12'):
    g={'locked':[lock[f'jump_{t}_{q}'] for q in'ab'],'old search':[old[f'new_{t}_{q}'] for q in'ab'],'repaired':[D[f'rep_{t}_{i}'] for i in(1,2,3) if f'rep_{t}_{i}' in D]}
    for k,x in g.items(): print(t,k,[round(S.mean(v(d,'mosfets'))) for d in x],'mean %.0f'%S.mean(S.mean(v(d,'mosfets')) for d in x),'delay',[round(S.mean(v(d,'delay_ns')),2) for d in x])
