# Independent recount, written from scratch: trace wires in the final netlist from input registers to output registers.
# MOSFETs per cell come from the SPICE library, area from the LEF (the locked study used the .lib file).
import re,functools,glob
P='/home/user/pdk_dl/x/share/pdk/sky130A/libs.ref/sky130_fd_sc_hd/'
@functools.lru_cache(None)
def cells():
    mos={};cur=None
    for line in open(P+'spice/sky130_fd_sc_hd.spice').read().replace('\n+',' ').split('\n'):
        w=line.split()
        if not w: continue
        if w[0].upper()=='.SUBCKT': cur=w[1];mos[cur]=0
        elif w[0].upper()=='.ENDS': cur=None
        elif cur and w[0][0] in 'XxMm' and re.search(r'\bsky130_fd_pr__(special_)?[np]fet\w*',line): mos[cur]+=1
    area={}
    for f in glob.glob(P+'lef/sky130_fd_sc_hd.lef'):
        for m in re.finditer(r'MACRO (\S+)(.*?)END \1',open(f).read(),re.S):
            s=re.search(r'SIZE\s+([\d.]+)\s+BY\s+([\d.]+)',m[2]); area[m[1]]=float(s[1])*float(s[2])
    return mos,area
def adder(fn):
    mos,area=cells(); gates={};driver={};load={}
    for c,n,body in re.findall(r'(sky130_fd_sc_hd__\w+)\s+(\\?\S+)\s*\((.*?)\)\s*;',open(fn).read(),re.S):
        pins={p:w.replace(' ','').lstrip('\\') for p,w in re.findall(r'\.(\w+)\s*\(([^()]*)\)',body)}
        gates[n]=(c,pins)
        for p,w in pins.items():
            if p in('VPWR','VGND','VPB','VNB') or not w: continue
            if p in('X','Y','Q','Q_N','HI','LO'): driver[w]=n
            else: load.setdefault(w,[]).append((n,p))
    isff=lambda n:'__df' in gates[n][0]
    def walk(start,nxt):
        seen=set();todo=list(start)
        while todo:
            for m in nxt(todo.pop()):
                if m not in seen and not isff(m): seen.add(m);todo.append(m)
        return seen
    down=lambda n:[m for p,w in gates[n][1].items() if p in('X','Y','Q') for m,q in load.get(w,[]) if q!='CLK']
    up=lambda n:[driver[w] for p,w in gates[n][1].items() if p not in('X','Y','Q','CLK') and w in driver]
    ff=[n for n in gates if isff(n)]
    # clk->Q side and D side: a gate is in the adder if some register feeds it and it feeds some register
    g=walk(ff,down)&walk(ff,up)
    hold=[n for n in g if n.lstrip('\\').startswith('hold')]
    tot=lambda t,s:sum(t[gates[n][0]] for n in s)
    return gates,g,ff,up,dict(registers=len(ff),gates=len(g),mosfets=tot(mos,g),area=tot(area,g),hold_cells=len(hold),mosfets_nohold=tot(mos,g)-tot(mos,hold),area_nohold=tot(area,g)-tot(area,hold))
if __name__=='__main__':
    import csv,gzip,sys,tempfile
    F='/mnt/project-files/alu_research/FINAL_adder_numbers/'; bad=n=0
    K='jump_14_8_a jump_14_8_b jump_10_12_a jump_10_12_b hybrid_small hybrid_fast sk_sized'.split()
    for r in csv.DictReader(open(F+'every_layout.csv')):
        if r['design'] not in K: continue
        t=tempfile.NamedTemporaryFile('w',suffix='.v'); t.write(gzip.open(F+f"netlists/{r['design']}_{r['utilisation']}.nl.v.gz",'rt').read()); t.flush()
        m=adder(t.name); n+=1
        if (m['mosfets'],round(m['area'],1),m['hold_cells'],m['mosfets_nohold'])!=(int(r['mosfets']),float(r['area_um2']),int(r['hold_cells']),int(r['mosfets_without_hold'])): bad+=1; print('DIFF',r['design'],r['utilisation'],m,r['mosfets'],r['area_um2'],r['hold_cells'])
    print(n,'locked netlists recounted;',bad,'disagree')
