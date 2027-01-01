# one result line: power of the adder gates (same set of gates as the locked area count), registers and clock kept apart
import sys,re,json,collections
sys.path.insert(0,'/home/user/w/sim'); from meas import adder
k,u,vec,P,N,mode,W=sys.argv[1:8]; P=float(P); N=int(N)
r=dict(design=k,util=int(u),vec=vec,period=P,adds=N,xor=mode)
m=re.search(r'ADDITIONS (\d+) WRONG (\d+)',open(W+'/v.log').read()); r['checked'],r['wrong']=int(m[1]),int(m[2])
p=open(W+'/p.log').read(); r['unannotated']=int(re.search(r'\nunannotated\s+(\d+)',p)[1])
gates,g,ff,up,cnt=adder(W+'/nl.v'); r['mosfets']=cnt['mosfets']; r['area']=round(cnt['area'],1)
pw={}
for l in p.split('INSTANCES')[1].splitlines():
    t=l.split()
    if len(t)==5 and re.match(r'[\d.]+e',t[0]): pw[t[4].replace('\\','')]=[float(x) for x in t[:4]]
q=[float(x) for x in re.search(r'\nTotal\s+(\S+)\s+(\S+)\s+(\S+)\s+(\S+)',p).groups()]
assert abs(sum(v[3] for v in pw.values())-q[3])<2e-3*q[3]
infl={n for x in g for n in up(x) if n in set(ff)}; r['input_regs']=len(infl)
S=lambda s,i:sum(pw[n.replace('\\','')][i] for n in s)
r['internal']=S(g,0); r['sw_gates']=S(g,1); r['sw_inputs']=S(infl,1); r['leak']=S(g,2)
r['dynamic']=r['internal']+r['sw_gates']+r['sw_inputs']; r['total']=r['dynamic']+r['leak']
r['energy_pJ']=r['total']*P*1e3
hold=[n for n in g if n.startswith('hold')]; r['hold_total']=S(hold,3)
r['regs_clock']=q[3]-r['total']; r['block']=q[3]
# glitches: wire changes that do not survive to the end of the clock cycle
ids={}; f=open(W+'/x.vcd')
for l in f:
    if l.startswith('$var'): t=l.split(); ids.setdefault(t[3],t[4].lstrip('\\'))
    if l.startswith('$enddefinitions'): break
rev={v:i for i,v in ids.items()}; clk=rev['clk']; val={}; start={}; tot=collections.Counter(); fun=collections.Counter()
for l in f:
    c=l[0]
    if c in '01x':
        i=l[1:-1]; o=val.get(i); val[i]=c
        if o is None or o==c: continue
        if i==clk:
            if c=='1':
                for j,s in start.items(): fun[j]+=val[j]!=s
                start={}
            continue
        tot[i]+=1; start.setdefault(i,o)
for j,s in start.items(): fun[j]+=val[j]!=s
gl=tt=0; T=F=0
for n in list(g)+list(infl):
    o=next((w for q,w in gates[n][1].items() if q in('X','Y','Q')),None); i=rev.get(o); e=pw[n][0]+pw[n][1] if n in g else pw[n][1]; tt+=e
    if i and tot[i]: gl+=e*(1-fun[i]/tot[i]); T+=tot[i]; F+=fun[i]
r['glitch_share']=gl/tt; r['toggles_per_add']=T/N; r['useful_toggles_per_add']=F/N
print(json.dumps(r))
