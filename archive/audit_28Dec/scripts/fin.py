import json,statistics as S
from scipy import stats
R=json.load(open('/home/user/w/audit.json'))
R['J14']=R['s:jump_14_8_a']+R['s:jump_14_8_b'];R['J10']=R['s:jump_10_12_a']+R['s:jump_10_12_b']
for a,b in(('e:lean_fast','e:hybrid_fast'),('e:lean_c','e:hybrid_small'),('e:lean_c','e:hybrid_fast'),('e:step_2','e:hybrid_small'),('e:step_2','n42:hybrid_small'),('n42:hybrid_small','e:hybrid_small'),('e:hybrid_small','e:sk_sized'),('e:hybrid_fast','e:sk_sized'),('d:hybrid_small','d:sk_sized'),('J14','J10'),('J14','e:lean_fast'),('J14','e:hybrid_fast')):
    o=[]
    for k in('ns','mos','area','full','farea'):
        x=[z[k] for z in R[a]];y=[z[k] for z in R[b]];t=stats.ttest_ind(x,y,equal_var=False);c=t.confidence_interval();m=S.mean(y)
        o.append(f"{k} {100*(S.mean(x)/m-1):+.1f}% [{100*c.low/m:+.1f},{100*c.high/m:+.1f}] p={t.pvalue:.2g}")
    print(a,'vs',b,len(x),len(y),'|',' | '.join(o))
sk=[z['ns'] for z in R['e:sk_sized']];print('sk',sorted(sk))
hf=[(z['u'],z['hold']) for z in R['d:hybrid_fast']];print('hold d hybrid_fast',hf)
print('hold share % of all adder MOS',{k:round(100*(1-S.mean(z['mos'] for z in v)/S.mean(z['full'] for z in v))) for k,v in R.items() if k[0]=='e'})
