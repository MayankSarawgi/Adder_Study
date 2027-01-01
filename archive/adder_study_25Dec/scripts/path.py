# Slowest register path at the slow corner, gate by gate
import sys,glob,re
for r in sys.argv[1:]:
    f=(sorted(glob.glob(f'runs/{r}/runs/*/*stapostpnr/max_ss*/max.rpt')) or glob.glob(f'runs/{r}/runs/*/*stamidpnr-3/max.rpt'))[0]
    t=open(f).read(); k=re.search(r'=+ \w*ss_100C_1v60 Corner',t); t=t[k.start() if k else 0:]
    i=t.find('Startpoint'); p=t[i:t.find('Startpoint',i+30)]; print('==',r); o=[];fan=''
    for l in p.splitlines():
        m=re.match(r'\s*(\d+)?\s+(?:[\d.]+\s+){1,2}([\d.]+)\s+([\d.]+)\s+[\^v]\s+(\S+)/(X|Y|Q|COUT|GCLK) \((\S+)\)',l)
        if m: o.append(f"{m[3][:6]}(+{m[2][:4]} {m[6].replace('sky130_fd_sc_hd__','')} fo{m[1]} {m[4][:22]})")
        elif re.search('slack|setup time',l): o.append(' '.join(l.split()))
    print('\n'.join('  '+x for x in o))
