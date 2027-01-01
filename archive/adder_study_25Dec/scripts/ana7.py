import re,collections,statistics as S
d=collections.defaultdict(list); b=collections.defaultdict(list)
for l in open('re_t7.txt'):
    p=l.split()
    if 'RE_WS' not in p: continue
    n=p[0]; per=7-float(p[3])*1e9; g=n.split('_')[0]+' '+n.split('_')[1]; d[g].append(round(per,2))
    t=open(f're/{n}.nom_ss_100C_1v60/log').read(); t=t[t.find('(Setup)'):]; i=t.find('Startpoint'); q=t[i:t.find('Startpoint',i+30)]
    q=q.split('data arrival')[0]; st=None; buf=add=0; last=0
    for l2 in q.splitlines():
        m=re.match(r'\s*(\d+)?\s+(?:[\d.]+\s+){1,2}([\d.]+)\s+([\d.]+)\s+[\^v]\s+(\S+)/(X|Y|Q) \((\S+)\)',l2)
        if not m: continue
        dt,tm=float(m[2]),float(m[3])
        if m[5]=='Q': st=tm; continue
        if st is None: continue
        last=tm
        if re.match(r'(fanout|max_cap|wire|load_slew|max_slew|rebuffer|place|split|output)',m[4]): buf+=dt
        elif 'u_add' in m[4]: add+=dt
    b[g].append((round(last-st,2),round(buf,2),round(add,2)))
for g in sorted(d,key=lambda k:S.mean(d[k])): print(g,sorted(d[g]),'mean %.2f'%S.mean(d[g]),'logic/buffers/adder',b[g])
