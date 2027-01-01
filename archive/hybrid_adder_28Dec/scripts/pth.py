import sys,glob,re
for tag in sys.argv[1:]:
    fs=glob.glob(f'runs/{tag}/runs/*/*stapostpnr/*/max.rpt'); 
    def ws(f):
        m=re.search(r'(-?[\d.]+)\s+slack',open(f).read()); return float(m[1])
    f=min(fs,key=ws); t=open(f).read(); q=t[t.find('Startpoint'):]; q=q[:q.find('slack')]
    print('##',tag,f.split('/')[-2],ws(f))
    for l in q.splitlines():
        m=re.match(r'\s*(\d+)\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)\s+([\^v])\s+(\S+) \(sky130_fd_sc_hd__(\w+)\)',l)
        if m: print(f'  fo{m[1]:>2} c{float(m[2])*1000:5.1f}fF slew{float(m[3]):.2f} d{float(m[4]):.3f} t{float(m[5]):.3f} {m[7]} {m[8]}')
        elif re.search('setup time|reconv|uncert',l): print('  ',l.strip())
