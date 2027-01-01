import re,sys,glob
r=sys.argv[1]
n=open(glob.glob(f'runs/{r}/runs/*/final/nl/*.nl.v')[0]).read()
f=glob.glob(f'runs/{r}/runs/*/*stapostpnr/max_ss*/max.rpt')[0]
t=open(f).read()
inst={}
for m in re.finditer(r'sky130_fd_sc_hd__(\w+) (\S+) \((.*?)\);',n,re.S):
    inst[m[2].strip('\\')]=(m[1],dict(re.findall(r'\.(\w+)\s*\(\s*(.*?)\s*\)',m[3])))
ps=t.split('Startpoint:')[1:]
seen={}
for i,p in enumerate(ps):
    s,e=re.match(r'\s*(\S+)',p)[1],re.search(r'Endpoint: (\S+)',p)[1]
    sl=re.search(r'([-\d.]+)\s+slack',p)[1]
    q=inst.get(s,('?',{}))[1].get('Q'); d=inst.get(e,('?',{}))[1].get('Q')
    cells=re.findall(r'[\^v] (\S+)/\w+ \(sky130_fd_sc_hd__(\w+?)_\d+\)',p)
    from collections import Counter
    if i in(0,): 
        for c,k in dict(cells).items(): print('  ',c,k,inst.get(c,('',{}))[1])
    if i<400: seen.setdefault((q,),[]).append((sl,d,Counter(k for _,k in cells).most_common(4)))
for k,v in list(seen.items())[:12]: print(k,len(v),v[0])
