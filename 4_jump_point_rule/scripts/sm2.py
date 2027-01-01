import re,glob,collections,statistics as S
from pats import steps
R=collections.defaultdict(list)
for f in glob.glob('scr/*.log'):
    m=re.search(r'est ([\d.]+) mos (\d+) area (\d+) cost (\d+)',open(f).read()); n=f[4:-4].rsplit('_',1)[0]
    if m: R[n].append((int(m[2]),float(m[1])))
    elif open(f).read(): print(n,open(f).read()[:80])
for n,v in sorted(R.items(),key=lambda x:S.mean(q[0] for q in x[1])):
    x=[q[0] for q in v]; print(f"{n:18} steps {steps([int(a) for a in n.split('-')]) if n!='free' else '-'} jumps {n.count('-')+1} mean {S.mean(x):.0f} min {min(x)}",sorted(x),'LATE' if max(q[1] for q in v)>3.455 else '')
