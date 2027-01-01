import cnt,json,csv,glob,statistics as st
fam={}
for c,(a,b) in cnt.T.items():
    k=c.rsplit('_',1)[0]; fam[k]=min(fam.get(k,10**9),b)
lg=lambda C:sum(v*fam[c.rsplit('_',1)[0]] for c,v in C.items() if not cnt.PHYS.search(c))
R=json.load(open('counts.json'))
rows=[]
def add(group,name,width,stage,C,area,speed,basis,power,pb):
    s=cnt.summ(C); reg=s['m_flipflop']+s['m_latch']+s['m_clockgate']
    rows.append(dict(group=group,design=name,data_width=width,count_taken_from=stage,cells=s['cells'],mosfets_drawn=s['mos'],mosfets_schematic=lg(C),mosfets_storage=reg,mosfets_buffers=s['m_buf_inv'],mosfets_logic=s['m_logic'],cell_area_um2=area,speed_MHz=speed,speed_basis=basis,power_mW=power,power_basis=pb))
P=[('A single cycle','rv_alu_core',45857.7,31.2,3.54),('B 2-stage','rv_alu_core_p2',49271,50,3.99),('C latch registers','rv_alu_core_lrf',31771.7,33.3,1.97),('D 2-stage + clock gating','rv_alu_core_p2cg',37455.9,50,2.30),('E 3-stage','rv_alu_core_p3',50592.3,50,4.01),('F latch + 2-stage + gating','rv_alu_core_p2lcg',34130.2,52.6,2.27),('G = D with Kogge-Stone','rv_alu_core_p2ks',37393.4,50,2.24)]
for n,f,a,s,p in P: add('Project 2',n,32,'finished layout',R[f+'.gds'][0],a,s,'fastest clock that passed, worst corner',p,'test program, 50 MHz')
A=[('2-stage Sklansky, DELAY 0','core_sk_recipe_DELAY0',39141,13.287),('2-stage Sklansky, AREA 3','core_sk_recipe_AREA3_107MHz',39498,9.362),('2-stage Sklansky, 7 ns target','core_r7_sk_s2_v0',39768,8.471),('2-stage Kogge-Stone, 7 ns target','core_r7_ks_s2_v0',39299,8.98),('2-stage unchanged, 5 ns target','2stage_unchanged_130MHz',41358,7.669),('2-stage improved Kogge-Stone','2stage_koggestone_157MHz',48736,6.351),('3-stage improved Kogge-Stone','3stage_koggestone_161MHz',47890,6.196),('4-stage','4stage_163MHz',53544,6.148)]
for n,f,a,ns in A: add('ALU study cores',n,32,'finished layout',R[f+'.gds'][0],a,round(1000/ns,1),'1/(target - slack), worst corner','','')
B=[('Adder Kogge-Stone, tool-built','a_ks_AREA_3',6295,5.678),('Adder Sklansky, tool-built','a_sk_AREA_3',5849,6.479),('Adder Han-Carlson, hand-mapped','m_hc_u45',5742,4.315),('Adder Kogge-Stone, hand-mapped','m_ks_u45',5822,4.379),('Adder Sklansky, hand-mapped','m_sk_u45',5897,4.237)]
for n,f,a,ns in B: add('Adder test chips',n+' (with 98 test flip-flops)',32,'finished layout',R[f+'.gds'][0],a,round(1000/ns,1),'1/(target - slack), worst corner','','')
Z=glob.glob('zip/*/results.csv')[0]
for r in csv.DictReader(open(Z)):
    d=r['design']; add('13-design rebuild',d,32,'placed netlist, not fully routed',R[d+':placed'][0],float(r['placed_area_um2']),float(r['est_mhz_slow']),'estimate after placement, slow corner',float(r['power_mW_50MHz']),'test program, 50 MHz, estimate')
import re
def area(n): return round(float(re.search(r'Chip area.*?([\d.]+)\s*$',open(f'out/{n}.stat').read(),re.M)[1]))
for f in sorted(glob.glob('out/dse*.nl.v')):
    n=f[4:-5]; add('16-bit cores (new)',n,16,'synthesis only',cnt.ver(f),area(n),'','','','')
    k=n+':synth'
    if k in R: rows[-1]['same_core_32bit_synthesis_mosfets']=R[k][1]['mos']
for a in('ripple','bk','hc','ks','sk'):
    f=f'out/full32_{a}_s2.nl.v'; add('32-bit cores, same recipe',f'{a}_s2',32,'synthesis only',cnt.ver(f),area(f'full32_{a}_s2'),'','','','')
for f in sorted(glob.glob('out/op*.nl.v')):
    n=f[4:-5]; w=int(n[2:4]); add('Single operations',n[5:],w,'synthesis only, small-area recipe',cnt.ver(f),area(n),'','','','')
ad=json.load(open('adders.json'))
tb={'ripple':(448,960-64),'bk':(698,0),'hc':(782,0),'sk':(782,0),'ks':(1020,0)}
for k,v in ad.items():
    t,a=k.split('_'); w=16 if t in('map16','add') else 32
    C=cnt.ver(f'g16/{k}.v' if t[:3]=='map' else f'out/{k}.nl.v')
    add('Adder alone',a+(' hand-mapped' if t[:3]=='map' else ' tool-built'),w,'netlist, no wires',C,round(v[5]),'','','',''); rows[-1]['adder_delay_ns_no_wires']=round(v[3],2); rows[-1]['gates_in_a_row']=v[4]
    if w==16: rows[-1]['textbook_mosfets_16bit']=tb[a][0]
D='/mnt/project-files/alu_research/mosfet_count_28Dec/'
keys=[]; [keys.append(k) for r in rows for k in r if k not in keys]
w=csv.DictWriter(open(D+'mosfet_counts.csv','w'),keys); w.writeheader(); w.writerows(rows)
c=csv.writer(open(D+'mosfets_per_cell.csv','w')); c.writerow(['sky130_fd_sc_hd cell','mosfets_drawn','mosfets_schematic'])
for k in sorted(cnt.T): c.writerow([k,cnt.T[k][0],fam[k.rsplit('_',1)[0]]])
for r in rows: print(r['group'],'|',r['design'],r['data_width'],r['cells'],r['mosfets_drawn'],r['mosfets_schematic'],r['mosfets_storage'],r['mosfets_buffers'],r['mosfets_logic'],r['cell_area_um2'],r['speed_MHz'],r['power_mW'],r.get('adder_delay_ns_no_wires',''))
F=[r for r in rows if r['group'] in('Project 2','ALU study cores')]
cc=lambda x,y:st.correlation([float(r[x]) for r in F],[float(r[y]) for r in F])
print('corr area',cc('mosfets_drawn','cell_area_um2'),'speed',cc('mosfets_drawn','speed_MHz'),'um2/mos',[round(r['cell_area_um2']/r['mosfets_drawn'],2) for r in F])
