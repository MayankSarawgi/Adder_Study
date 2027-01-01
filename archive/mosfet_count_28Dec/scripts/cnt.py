import re,glob,json,collections,gdstk,os
def cells():
    T={}
    for f in glob.glob('lib/cells/*/*.spice'):
        name=os.path.basename(f)[:-6].replace('sky130_fd_sc_hd__','')
        dev=[]
        for l in open(f):
            m=re.match(r'[XM]\d+ (\S+) (\S+) (\S+) (\S+) (\S+)\s*(.*)',l)
            if m and ('fet' in m[5]):
                mm=re.search(r'\bm=(\d+)',m[6]); assert not mm or mm[1]=='1',f
                dev.append((m[5],m[2],tuple(sorted((m[1],m[3])))))
        T[name]=(len(dev),len(set(dev)))
    return T
T=cells()
PHYS=re.compile('fill|tap|decap|diode')
def cls(c):
    if re.match('df|edf|sdf',c): return 'flipflop'
    if re.match('dlclk|sdlclk',c): return 'clockgate'
    if re.match('dl[xr]',c): return 'latch'
    if re.search(r'^(buf|clkbuf|inv|clkinv|dlygate|dlymetal|clkdly|bufinv|bufbuf|probe|lpflow_clk)',c): return 'buf_inv'
    if c.startswith('conb'): return 'tie'
    return 'logic'
def summ(C):
    out=collections.Counter()
    for c,n in C.items():
        if PHYS.search(c):
            out['phys_cells']+=n; out['phys_mos']+=n*T.get(c,(0,0))[0]; continue
        out['cells']+=n; out['mos']+=n*T[c][0]; out['logical']+=n*T[c][1]
        out['n_'+cls(c)]+=n; out['m_'+cls(c)]+=n*T[c][0]
    return out
def gds(f):
    L=gdstk.read_gds(f); top=[c for c in L.top_level() if c.name.count('sky130')==0]
    top=max(top or L.top_level(),key=lambda c:len(c.references)); C=collections.Counter()
    for r in top.references:
        nm=r.cell.name if not isinstance(r.cell,str) else r.cell
        m=re.search(r'sky130_fd_sc_hd__(\w+)',nm)
        if m: C[m[1]]+=max(1,(r.repetition.size or 1) if r.repetition else 1)
    return C
def ver(f):
    return collections.Counter(re.findall(r'^\s*sky130_fd_sc_hd__(\w+)\s+\S',open(f).read(),re.M))
if __name__=='__main__':
    P='/mnt/project-files/'; R={}
    fs=[('gds',f) for d in ('project2_local_run/','alu_research/adder_study_25Dec/','alu_research/adder_study_25Dec/layouts_adders/','alu_research/alu_followup_26Dec/layouts/') for f in sorted(glob.glob(P+d+'*.gds'))]
    for k in sorted(glob.glob('zip/*/designs/*')):
        fs+=[('synth',k+'/synth.v'),('placed',glob.glob(k+'/*.placed.nl.v')[0])]
    fs+=[('rtl',f) for f in sorted(glob.glob(P+'alu_research/adder_study_25Dec/rtl_adders/addm*.v'))]
    U=collections.Counter()
    for t,f in fs:
        C=gds(f) if t=='gds' else ver(f); U.update(C)
        n=os.path.basename(f) if t in('gds','rtl') else f.split('/')[-2]+':'+t
        R[n]=(dict(C),dict(summ(C)))
        s=summ(C); print(n,s['cells'],s['mos'],s['logical'],{k:v for k,v in s.items() if k[:2] in('n_','m_')},'phys',s['phys_cells'],s['phys_mos'])
    json.dump(R,open('counts.json','w')); print({c:T[c] for c in U})
