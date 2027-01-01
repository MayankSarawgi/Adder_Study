import re,glob,collections,statistics as S,sys
R=collections.defaultdict(list)
for f in glob.glob('e/*.log'):
    t=open(f).read(); m=re.search(r'est ([\d.]+) gates (\d+) mos (\d+) area (\d+)',t); a=re.search(r'depth (\d+) est ([\d.]+) mos (\d+)',t); n=f[2:-4]
    if m and a: R[n.rsplit('_',1)[0]].append((int(n.rsplit('_',1)[1]),int(m[3]),int(m[2]),float(m[1]),int(a[3]),float(a[2])))
for k,v in sorted(R.items()):
    v.sort(); x=[q[1] for q in v]; print(k,'n',len(v),'mean %.0f'%S.mean(x),'min',min(x),'max',max(x),'| final',x,'| step1',[q[4] for q in v],'late',[q[3] for q in v if q[3]>3.361])
p=[(q[4],q[1]) for v in R.values() for q in v]; print('step1 vs final corr %.2f'%S.correlation(*zip(*p)))
