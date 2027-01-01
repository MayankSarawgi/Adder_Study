# per-bit summary of prof.log: worst arrival of a and b at the adder, sum arrival, time still needed after the adder, load
import re,sys,json
def go(run):
    t=open(f'/home/user/w/re/{run}.nom_ss_100C_1v60/prof.log').read().split('\nPIN ')[1:]
    A={};B={};S={};inst=None
    for b in t:
        l=b.splitlines(); c,p,d,n=l[0].split()[:4]
        num=lambda s:[float(x) for x in re.findall(r'[-\d.]+',' '.join(re.sub(r'\(clk \^\)','',s).split()))] if s else []
        # "r min:max f min:max"
        mx=lambda s:[float(x) for x in re.findall(r':([-\d.]+)',s)]
        ar=mx(l[1]); sl=mx(l[2]) if len(l)>2 else []
        cap=re.search(r'Total capacitance: ([\d.]+)(?:-([\d.]+))?',b); 
        m=re.search(r'\[(\d+)\]$',n); 
        if d=='input':
            k='a' if 'ex_a' in n else 'b' if n.startswith('u_add.b') or 'ex_b' in n else n
            i=int(m[1]) if m else -1
            D=A if k=='a' else B if k=='b' else None
            if D is None: S.setdefault('other',[]).append((p,n,max(ar or [0]))); continue
            D[i]=max(D.get(i,0),max(ar or [0]))
        else:
            S.setdefault('out',{})[n]=(max(ar or [0]),min(sl or [0]),cap and float(cap[2] or cap[1]))
    return A,B,S
if __name__=='__main__':
    A,B,S=go(sys.argv[1]); print(len(A),len(B),len(S['out'])); print('other',S.get('other',[])[:12])
    for i in range(32):
        o=S['out'].get(f'add_out[{i}]'); print(i,A.get(i),B.get(i),o)
    print({k:v for k,v in S['out'].items() if 'add_out' not in k})
