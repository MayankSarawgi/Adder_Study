import glob,re
R={}
for f in sorted(glob.glob('sp/*_carry.sp.dat')):
    k=f[3:-13]; last=[0]*8; prev=None
    for l in open(f):
        try: v=[float(x) for x in l.split()]
        except ValueError: continue
        t=v[0]*1e9
        if prev:
            for a,b in zip(prev,v[1:]):
                if (a-.8)*(b-.8)<0 : i=int(t//8); last[min(i,7)]=t-8*min(i,7)-.06
        prev=v[1:]
    R[k]=last
for k,v in R.items(): print(f'{k:14}',' '.join(f'{x:.2f}' for x in v[1:]),'max %.2f'%max(v[1:]))
