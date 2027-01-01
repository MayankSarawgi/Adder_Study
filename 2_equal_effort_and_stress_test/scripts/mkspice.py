# whole adder at transistor level from the finished netlist + extracted wire capacitance (lumped per wire). args: tag nl spef corner temp vdd vecfile period out
import sys,re,random
sys.path.insert(0,'.'); from measure import cells,P
nl,spef,corner,temp,vdd,vecs,T,out=sys.argv[1:9]; vdd=float(vdd); T=float(T)
gates={};drv={};load={}
s=open(nl).read()
for c,n,b in re.findall(r'(sky130_fd_sc_hd__\w+)\s+(\\?\S+)\s*\((.*?)\)\s*;',s,re.S):
    p={q:w.replace(' ','').lstrip('\\') for q,w in re.findall(r'\.(\w+)\s*\(([^()]*)\)',b)}; gates[n]=(c,p)
    for q,w in p.items():
        if q in('VPWR','VGND','VPB','VNB') or not w: continue
        if q in('X','Y','Q','Q_N','HI','LO'): drv[w]=n
        else: load.setdefault(w,[]).append((n,q))
ff={n for n in gates if '__df' in gates[n][0]}
def walk(st,nx):
    seen=set();todo=list(st)
    while todo:
        for m in nx(todo.pop()):
            if m not in seen and m not in ff: seen.add(m);todo.append(m)
    return seen
dn=lambda n:[m for q,w in gates[n][1].items() if q in('X','Y','Q') for m,r in load.get(w,[]) if r!='CLK']
up=lambda n:[drv[w] for q,w in gates[n][1].items() if q not in('X','Y','Q','CLK') and w in drv]
g=walk(ff,dn)&walk(ff,up)
# input registers: which port feeds each (through input buffers)
def port(w):
    while w in drv: 
        n=drv[w]; w=next(v for q,v in gates[n][1].items() if q not in('X','Y','Q','CLK','VPWR','VGND','VPB','VNB'))
    return w
src={}
for n in g:
    for m in up(n):
        if m in ff: src[gates[m][1]['Q']]=port(gates[m][1]['D'])
# wire caps
nm={};cap={}
for l in open(spef):
    m=re.match(r'\*(\d+) (\S+)$',l)
    if m: nm['*'+m[1]]=m[2].replace('\\','')
    m=re.match(r'\*D_NET (\S+) (\S+)',l)
    if m: cap[nm.get(m[1],m[1]).replace('\\','')]=float(m[2])
ports={m[1]:m[2].split() for m in re.finditer(r'(?im)^\.subckt (\S+) (.*)$',open(P+'spice/sky130_fd_sc_hd.spice').read().replace('\n+',' '))}
ids={}; N=lambda w:ids.setdefault(w,'w%d'%len(ids))
o=open(out,'w'); L=P.split('libs.ref')[0]+'libs.tech/ngspice/sky130.lib.spice'
print(f'* {nl}\n.lib "{L}" {corner}\n.include "{P}spice/sky130_fd_sc_hd.spice"\n.temp {temp}\n.option method=gear reltol=5e-3 abstol=1e-9 chgtol=1e-14\nVdd vdd 0 {vdd}',file=o)
nets=set()
for i,n in enumerate(sorted(g)):
    c,p=gates[n]; con=[]
    for q in ports[c]:
        if q in('VPWR','VPB'): con.append('vdd')
        elif q in('VGND','VNB'): con.append('0')
        else: con.append(N(p[q])); nets.add(p[q])
    print(f'X{i}',*con,c,file=o)
miss=0
for w in sorted(nets):
    c=cap.get(w); miss+=c is None
    print(f'Cw{N(w)} {N(w)} 0 {(c or 0.003)*1000 if False else (c or 0.003):.6f}p',file=o)
V=[int(x,16) for x in open(vecs).read().split()]
bit=lambda v,pt:(v if pt=='cin' else v>>(33+int(re.search(r'\d+',pt)[0])) if pt[0]=='a' else v>>(1+int(re.search(r'\d+',pt)[0])))&1
icap=0
for w,pt in sorted(src.items()):
    lv=[bit(v,pt)*vdd for v in V]; pts=[f'0 {lv[0]}']
    for i in range(1,len(lv)):
        if lv[i]!=lv[i-1]: pts+= [f'{i*T:.3f}n {lv[i-1]}',f'{i*T+.12:.3f}n {lv[i]}']; icap+=cap.get(w,.003)*vdd*vdd/2
    print(f'V{N(w)} {N(w)} 0 PWL({" ".join(pts)})',file=o)
outs=[]
for n in ff:
    d=gates[n][1]['D']
    if d in drv and drv[d] in g: outs.append(d); print(f'Cd{N(d)} {N(d)} 0 1.8f',file=o)
E=len(V)*T
sv=' '.join(f'v({N(d)})' for d in outs)
print(f'.control\nset num_threads=1\nsave i(vdd) {sv}\ntran 10p {E}n\nmeas tran q integ i(vdd) from={T}n to={E}n\nset filetype=ascii\nset wr_singlescale\nwrdata {out}.dat {sv}\n.endc\n.end',file=o)
print(f'gates {len(g)} nets {len(nets)} nocap {miss} outs {len(outs)} inputs {len(src)} inputwire_pJ_total {icap:.4f} vecs {len(V)-1}')
