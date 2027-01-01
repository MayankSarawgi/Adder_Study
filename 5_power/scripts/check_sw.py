# separate check of the power tool: add up 1/2 x capacitance x V^2 x (wire changes) from the raw recording, for every wire the adder drives
import re,sys,collections; sys.path.insert(0,'/home/user/w/sim'); from meas import adder
W,N=sys.argv[1],int(sys.argv[2]); gates,g,ff,up,_=adder(W+'/nl.v'); infl={n for x in g for n in up(x) if n in set(ff)}
wire={}; nm=dict(re.findall(r'^(\*\d+) (\S+)$',open(W+'/spef').read(),re.M))
for a,c in re.findall(r'^\*D_NET (\*\d+) (\S+)',open(W+'/spef').read(),re.M): wire[nm[a].replace('\\','')]=float(c)
unit=re.search(r'\*C_UNIT (.*)',open(W+'/spef').read())[1]; lib=open(sys.argv[3]).read(); pin={}
for cell in re.split(r'\n\s*cell ?\(',lib)[1:]:
    cn=cell[:60].split(')')[0].strip('" ')
    for p in re.split(r'\n\s*pin ?\(',cell)[1:]:
        q=p.split(')')[0].strip('" ')
        r=[re.search(r'\n\s*'+k+r' : ([\d.]+);',p) for k in('rise_capacitance','fall_capacitance')]
        if all(r): pin[cn,q]=[float(x[1]) for x in r]
load=collections.defaultdict(float)
for n,(c,pins) in gates.items():
    for q,w in pins.items():
        if (c,q) in pin and q not in('X','Y','Q'): load[w]+=max(pin[c,q])
ids={};tot=collections.Counter();val={}
for l in open(W+'/x.vcd'):
    if l.startswith('$var'): t=l.split(); ids.setdefault(t[4].lstrip('\\'),t[3])
    elif l[0] in '01x':
        i=l[1:-1]
        if i in val and val[i]!=l[0]: tot[i]+=1
        val[i]=l[0]
E=0
for n in list(g)+list(infl):
    w=next(v for q,v in gates[n][1].items() if q in('X','Y','Q')); E+=.5*(wire[w]+load[w])*1.8**2*tot[ids[w]]
print(unit,'own calculation',round(E/N,4),'pJ per addition')
