import gzip,re,glob,csv,collections,statistics as S,tempfile,sys
sys.path.insert(0,'.')
from measure import adder,cells,P
F='/mnt/project-files/alu_research/FINAL_adder_numbers/'
W={};cur=None
for l in open(P+'spice/sky130_fd_sc_hd.spice').read().replace('\n+',' ').split('\n'):
    w=l.split()
    if not w: continue
    if w[0].upper()=='.SUBCKT': cur=w[1];W[cur]=0
    elif w[0].upper()=='.ENDS': cur=None
    elif cur and re.search(r'fd_pr__(special_)?[np]fet',l):
        m=re.search(r'\bw=([\d.e+]+)',l); W[cur]+=float(m[1])
sc=1e-6 if max(W.values())>1e3 else 1
mos,area=cells(); out=csv.writer(open('recount.csv','w')); out.writerow('design util mosfets area width_um total_cell_area reg_area clkarea'.split())
D=collections.defaultdict(list)
for f in sorted(glob.glob(F+'netlists/*.gz')):
    k,u=f.split('/')[-1][:-8].rsplit('_',1)
    if len(sys.argv)>1 and k not in sys.argv[1:]: continue
    t=tempfile.NamedTemporaryFile('w',suffix='.v'); s=gzip.open(f,'rt').read(); t.write(s); t.flush(); m=adder(t.name)
    c=re.findall(r'^\s*(sky130_fd_sc_hd__\w+)\s+(\S+)',s,re.M)
    reg=[x for x,n in c if '__df' in x]; allc=[x for x,n in c if not re.search('tap|fill|decap|diode',x)]
    wd=0
    # width of the same gate set: redo with width in place of mos
    import measure; keep=measure.cells; measure.cells=lambda:({q:W[q]*sc for q in W},area); wd=measure.adder(t.name)['mosfets']; measure.cells=keep
    r=[m['mosfets'],m['area'],wd,sum(area[x] for x in allc),sum(area[x] for x in reg)]
    D[k].append(r); out.writerow([k,u]+[round(x,1) for x in r])
b=[S.mean(x[i] for x in D['sk_sized']) for i in range(5)]
print('design       mosfets area width total_cells regs  (and % vs sk_sized)')
for k in D:
    a=[S.mean(x[i] for x in D[k]) for i in range(5)]; print(f'{k:16}',*[f'{x:8.0f} {100*(x/y-1):+6.1f}%' for x,y in zip(a,b)])
