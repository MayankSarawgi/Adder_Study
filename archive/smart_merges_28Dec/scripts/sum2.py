import json,collections,statistics as S,adm,csv,cnt
d=collections.defaultdict(dict)
for l in open('results.jsonl'):
    r=json.loads(l)
    if r['tag'][:2] not in('e_','h_') or r.get('err'): continue
    k,u=r['tag'][2:].rsplit('_',1)
    if k in('u1','u3','u4','w400'): continue
    c=adm.count(adm.nl(r['tag'])); d[k][int(u)]=(r['min_ns'],c['mos'],c['area'],r['wire'],r['hold'],r['T'])
w=csv.writer(open('summary.csv','w')); w.writerow('design layouts clock_target_ns mean_ns min_ns max_ns mean_mosfets mean_area_um2 wire_um worst_hold_ns mosfets_before_layout merge_gates steps'.split())
out={}
import re
for k,v in d.items():
    x=list(v.values()); f=lambda i:[a[i] for a in x]; I=cnt.info(f'final/{k}.v'); t=open(f'final/{k}.v').read(); t=t[t.index('module add32'):]
    pre=sum(adm.MOS[c] for c in re.findall(r'hd__(\w+) u',t))
    out[k]=(k,len(x),x[0][5],round(S.mean(f(0)),2),round(min(f(0)),2),round(max(f(0)),2),round(S.mean(f(1))),round(S.mean(f(2))),round(S.mean(f(3))),round(min(f(4)),3),pre,I['merge_gates'],I['steps'])
for r in sorted(out.values(),key=lambda r:r[3]): print(*r); w.writerow(r)
print('dfxtp_2',adm.MOS['dfxtp_2'])
