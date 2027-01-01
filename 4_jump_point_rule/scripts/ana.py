import json,statistics as S
from compare import C,lock,verdict
from pats import steps
import csv
O='/mnt/project-files/alu_research/jump_points_29Dec/'
v=lambda d,m:[z[m] for z in d]
old={}
for r in csv.DictReader(open('/mnt/project-files/alu_research/search_variation_29Dec/every_layout.csv')): old.setdefault(r['design'],[]).append(dict(delay_ns=float(r['delay_ns']),mosfets=float(r['mosfets']),area_um2=float(r['area_um2'])))
pre=dict(l.split()[:2] for l in open('/tmp/log/pick.txt')); rows=[]
for k,x in C.items():
    p='free' if k=='jp_free' else k[3:].replace('_','-'); d=list(x.values())
    rows.append((p,0 if p=='free' else steps([int(a) for a in p.split('-')]),int(pre[p]),d))
rows.sort(key=lambda r:(r[1],r[2])); w=csv.writer(open(O+'summary.csv','w')); w.writerow('pattern steps mosfets_before_layout layouts delay_ns mosfets area_um2 mosfets_vs_sklansky_pct'.split())
sk=lock['sk_sized']; w2=csv.writer(open(O+'every_layout.csv','w')); w2.writerow('pattern utilisation delay_ns mosfets area_um2 worst_hold_ns route_errors antenna_errors'.split())
for p,s,m,d in rows:
    print(p,s,m,len(d),*['%.2f'%S.mean(v(d,q)) for q in('delay_ns','mosfets','area_um2')],'rng %.2f-%.2f'%(min(v(d,'delay_ns')),max(v(d,'delay_ns'))),'|Sk',*['%+.1f %s'%(verdict(v(d,q),v(sk,q))[0],verdict(v(d,q),v(sk,q))[3]) for q in('delay_ns','mosfets','area_um2')],'full',[z['full'] for z in d if z['full']],'hold %.3f'%min(v(d,'hold')),{(z['route'],z['ant']) for z in d})
    w.writerow([p,s or '',m,len(d),*[round(S.mean(v(d,q)),2) for q in('delay_ns','mosfets','area_um2')],round(verdict(v(d,'mosfets'),v(sk,'mosfets'))[0],1)])
    for z in sorted(d,key=lambda z:z['u']): w2.writerow([p,z['u'],round(z['delay_ns'],3),z['mosfets'],round(z['area_um2'],1),round(z['hold'],3),z['route'],z['ant']])
g={'5-7':[d for p,s,m,d in rows if 5<=s<=7],'8-9':[d for p,s,m,d in rows if s>=8],'none':[d for p,s,m,d in rows if s==0],'old6':list(old.values())}
for k,x in g.items():
    if x: print(k,len(x),*['%s mean of means %.2f [%.2f-%.2f]'%(q,S.mean(S.mean(v(d,q)) for d in x),min(S.mean(v(d,q)) for d in x),max(S.mean(v(d,q)) for d in x)) for q in('delay_ns','mosfets','area_um2')])
D={p:d for p,s,m,d in rows}; D['2-6-10-12']=sum([old[f'rep_10_12_{i}'] for i in(1,2,3)],[])
for a,b in(('12-10-6-2','2-6-10-12'),('10-2-12-6','2-6-10-12')):
    if a in D: print(a,'vs',b,*['%s %+.1f [%+.1f,%+.1f] %s'%(q,*verdict(v(D[a],q),v(D[b],q))) for q in('delay_ns','mosfets','area_um2')])
