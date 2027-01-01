# Adder-only MOSFETs and cell area of each run's last netlist (test registers, clock tree, pin buffers and filler left out)
import re,csv,glob,json,sys,collections,functools
MOS={r[0]:int(r[1]) for r in list(csv.reader(open('/mnt/project-files/alu_research/mosfet_count_28Dec/mosfets_per_cell.csv')))[1:]}
@functools.lru_cache(None)
def areas():
    t=open('/home/user/pdk_dl/x/share/pdk/sky130A/libs.ref/sky130_fd_sc_hd/lib/sky130_fd_sc_hd__ss_100C_1v60.lib').read()
    A={}
    for m in re.finditer(r'cell ?\("?sky130_fd_sc_hd__(\w+)"?\)',t): A[m[1]]=float(re.search(r'\n\s+area : *([\d.]+)',t[m.end():])[1])
    return A
SKIP=re.compile(r'^\\?(clkbuf|clkload|input|output|hold|delaybuf|TAP|FILL|PHY|ANTENNA|tap)')
def count(f):
    C=collections.Counter();other=collections.Counter()
    for c,n in re.findall(r'^\s*sky130_fd_sc_hd__(\w+)\s+(\S+)',open(f).read(),re.M):
        if re.match('df|fill|decap|tap|diode',c) or SKIP.match(n): other[c]+=1; continue
        C[c]+=1
    A=areas()
    b=lambda c:re.match('buf|clkbuf|inv|clkinv|dly|clkdly',c)
    return dict(cells=sum(C.values()),mos=sum(MOS[c]*n for c,n in C.items()),area=round(sum(A[c]*n for c,n in C.items())),bufmos=sum(MOS[c]*n for c,n in C.items() if b(c)))
def nl(tag):
    fs=[f for f in glob.glob(f'runs/{tag}/runs/*/*/*.nl.v') if '/final/' not in f]
    return max(fs,key=lambda f:int(f.split('/')[-2].split('-')[0]))
if __name__=='__main__':
    seen=set(); rows=[]
    for l in open('results.jsonl'):
        r=json.loads(l)
        if len(sys.argv)>1 and not re.match(sys.argv[1],r['tag']): continue
        if r.get('err'): print(r['tag'],'ERR',r['err'][:150]); continue
        c=count(nl(r['tag'])); rows.append((r['tag'],r['min_ns'],c['mos'],c['area'],c['cells'],c['bufmos'],r['drc'],r['lvs'],r['hold'],r['T'],r['wire']))
    print('tag ns mos area cells bufmos drc lvs hold T wire')
    for r in rows: print(*r)
