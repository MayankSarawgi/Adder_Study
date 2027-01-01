import re,csv,glob,json,adm
R=[json.loads(l) for l in open('results.jsonl')]
for d in 'ser1 ser4 ser8 ser16 iter'.split():
    r=[x for x in R if x['tag']==f'r_{d}_45'][-1]; f=adm.nl(r['tag']); ff=lg=0
    for c,n in re.findall(r'^\s*sky130_fd_sc_hd__(\w+)\s+(\S+)',open(f).read(),re.M):
        if re.match('fill|decap|tap|diode',c) or adm.SKIP.match(n): continue
        if c.startswith('df'): ff+=adm.MOS[c]
        else: lg+=adm.MOS[c]
    print(d,'registers',ff,'logic',lg,'total',ff+lg,'clock ns',round(r['T']-r['r2r'],2),'area',r['area'])
