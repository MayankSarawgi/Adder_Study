# tables from the raw power results; speed, MOSFETs and area are read from the locked files, never recomputed
import json,csv,collections,statistics as S,sys
from scipy import stats
F='/mnt/project-files/alu_research/FINAL_adder_numbers/'; O='/mnt/project-files/alu_research/power_30Dec/'
L=collections.defaultdict(dict); NM={}
for r in csv.DictReader(open(F+'every_layout.csv')): L[r['design']][int(r['utilisation'])]=r; NM[r['design']]=r['name']
R=collections.defaultdict(dict)
for l in open(sys.argv[1]):
    r=json.loads(l); k,u=r['design'],r['util']; z=L[k][u]
    assert r['wrong']==0 and r['checked']==5000 and r['unannotated']==0 and r['input_regs']==65,(k,u)
    assert r['mosfets']==int(z['mosfets']) and abs(r['area']-float(z['area_um2']))<.11,(k,u,r['mosfets'],z['mosfets'])
    r['e']=r['energy_pJ']; r['hold_e']=r['hold_total']*r['period']*1e3; r['in_e']=r['sw_inputs']*r['period']*1e3; r['gate_e']=r['e']-r['hold_e']-r['in_e']
    r['int_e']=r['internal']*r['period']*1e3; r['delay']=float(z['delay_ns']); r['ar']=float(z['area_um2']); r['mos']=int(z['mosfets'])
    r['ed']=r['e']*r['delay']; r['eda']=r['ed']*r['ar']; R[k,r['vec']][u]=r
full=[k for k in L if len(R.get((k,'random'),{}))==8]
v=lambda k,x,w='random':[r[x] for r in R[k,w].values()]; m=lambda k,x,w='random':S.mean(v(k,x,w))
def cmp(a,b,x,w='random'):
    p,q=v(a,x,w),v(b,x,w); r=stats.ttest_ind(p,q,equal_var=False); c=r.confidence_interval(); n=S.mean(q); d=100*(S.mean(p)/n-1)
    return [round(d,2),round(100*c.low/n,2),round(100*c.high/n,2),'tie' if abs(d)<3 or c.low<=0<=c.high else 'lower' if d<0 else 'higher']
T=[]
for k in sorted(full,key=lambda k:m(k,'e')):
    P=R[k,'random'][41]['period']
    t=dict(design=k,name=NM[k],energy_pJ=round(m(k,'e'),3),energy_min=round(min(v(k,'e')),2),energy_max=round(max(v(k,'e')),2),
      dynamic_mW_200MHz=round(m(k,'dynamic')*P/5*1e3,4) if P==5 else '',leakage_nW=round(m(k,'leak')*1e9,2),total_mW_200MHz=round(m(k,'total')*1e3,4) if P==5 else '',
      gates_pJ=round(m(k,'gate_e'),3),hold_cells_pJ=round(m(k,'hold_e'),3),input_wires_pJ=round(m(k,'in_e'),3),glitch_pct=round(100*m(k,'glitch_share'),1),
      inside_gates_pJ=round(m(k,'int_e'),3),energy_small_numbers_pJ=round(m(k,'e','small'),3) if len(R.get((k,'small'),{}))==8 else '',
      registers_clock_pJ=round(m(k,'regs_clock')*P*1e3,2) if P==5 else '',sim_period_ns=P,
      delay_ns=round(m(k,'delay'),2),mosfets=round(m(k,'mos')),area_um2=round(m(k,'ar')),energy_x_delay=round(m(k,'ed'),2),energy_x_delay_x_area=round(m(k,'eda')))
    T.append(t)
for t in T: print(*t.values())
PR=[[NM[a],NM[b],x,*cmp(a,b,x)] for a in full for b in full if a!=b for x in('e','ed','eda')]
if len(sys.argv)>2:
    w=csv.writer(open(O+'power_table.csv','w')); w.writerow(T[0]); w.writerows(t.values() for t in T)
    w=csv.writer(open(O+'power_every_pair.csv','w')); w.writerow('design against measure change_pct low95 high95 verdict'.split()); w.writerows(PR)
    w=csv.writer(open(O+'power_every_layout.csv','w')); c='design util vec energy_pJ dynamic leak total internal sw_gates sw_inputs hold_total glitch_share toggles_per_add useful_toggles_per_add regs_clock period checked wrong mosfets area'.split(); w.writerow(c)
    for d in R.values(): w.writerows([r[x] for x in c] for _,r in sorted(d.items()))
S1=[k for k in full if k in('sk_sized',)]
if S1:
    for a in full:
        print(NM[a],'| vs SK',*[f"{x} {cmp(a,'sk_sized',x)}" for x in('e','ed','eda')],'small',cmp(a,'sk_sized','e','small') if len(R.get((a,'small'),{}))==8 else '')
    J=[k for k in full if k[:4] in('jump','hybr')]
    for i,a in enumerate(J):
        for b in J[i+1:]: print(NM[a],'vs',NM[b],cmp(a,b,'e'),'ed',cmp(a,b,'ed'),'eda',cmp(a,b,'eda'))
json.dump(dict(T=T,V={NM[a]:{x:cmp(a,'sk_sized',x) for x in('e','ed','eda','delay','ar','mos')} for a in full if S1 and a!='sk_sized'},pts={k:v(k,'e') for k in full}),open('page_data.json','w'))
