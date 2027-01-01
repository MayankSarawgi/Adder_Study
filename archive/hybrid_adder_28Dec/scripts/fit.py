import re,glob,sys,numpy as np
sys.path.insert(0,'.')
P={}
for l in open('opt/lib.txt'):
    q=l.split()
    if q[0].isalpha() or q[0][0].isalpha(): P[q[0]+'_'+q[1]]=q
import adm
t=open('/home/user/pdk_dl/x/share/pdk/sky130A/libs.ref/sky130_fd_sc_hd/lib/sky130_fd_sc_hd__ss_100C_1v60.lib').read()
def cap(c,pin,memo={}):
    if (c,pin) not in memo:
        i=t.index(f'cell ("sky130_fd_sc_hd__{c}")'); j=t.index(f'pin ("{pin}")',i); memo[c,pin]=float(re.search(r'\n\s+capacitance : ([\d.]+)',t[j:])[1])*1000
    return memo[c,pin]
X=[];Y=[]
for k in 'bk hc sk ks'.split():
    col={}
    for m in re.finditer(r'hd__(\w+) (u\d+) \((.*)\);',open(f'rtl/addm_{k}.v').read()):
        p=dict(re.findall(r'\.(\w+)\(([^)]*)\)',m[3])); f=m[1]
        o=p.get('X',p.get('Y')); ins=[v for q,v in p.items() if q not in 'XY']
        br=[re.search(r'\[(\d+)\]',v) for v in ins]
        if f.startswith(('xor','xnor')) and 'sum' in o: c=int(re.search(r'\d+',o)[0])
        elif any(br): c=max(int(b[1]) for b in br if b)
        elif 'B1' in p: c=col[p['B1']]
        else: c=max(col.get(v,0) for v in ins)
        col[o]=c; col[m[2]]=c
    for tag in [f'b_{k}',f'b_{k}_40',f'b_{k}_50']:
        nl=open(adm.nl(tag)).read(); loads={}
        for m in re.finditer(r'sky130_fd_sc_hd__(\w+) (\S+)\s*\((.*?)\);',nl,re.S):
            for q,v in re.findall(r'\.(\w+)\s*\(\\?([^\s()]+)\s*\)',m[3]): loads.setdefault(v,[]).append((m[1],m[2].strip('\\'),q))
        sp=open(glob.glob(f'runs/{tag}/runs/*/*rcx/nom*/*.spef')[0]).read()
        nm={a:b for a,b in re.findall(r'^\*(\d+) (\S+)$',sp,re.M)}
        for i,c in re.findall(r'^\*D_NET \*(\d+) ([\d.e-]+)',sp,re.M):
            n=nm[i].replace('\\','')
            if not re.match(r'u\.n\d+$',n) or n not in loads: continue
            cc=[]; pc=0; ok=1
            for ce,ins,q in loads[n]:
                mm=re.match(r'u\.(u\d+)$',ins)
                if not mm: ok=0; break
                cc.append(col[mm[1]]); 
                if q not in 'XY': pc+=cap(ce,q)
            if ok and len(cc)>1: X.append([1,len(cc)-1,max(cc)-min(cc)]); Y.append(float(c)*1000 - 0)
print(len(Y)); X=np.array(X,float);Y=np.array(Y)
w,r,_,_=np.linalg.lstsq(X,Y,rcond=None); print('wire fF = const,perfan,perspan',w,'rms',np.sqrt(np.mean((X@w-Y)**2)),Y.mean())
