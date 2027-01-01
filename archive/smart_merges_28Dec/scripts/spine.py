import re,sys
for fn in sys.argv[1:]:
    t=open(fn).read(); t=t[t.index('module add32'):]; sup={'cin':{-1}};dep={'cin':0};by={}
    for i in range(32):
        for x in'ab': sup[f'{x}[{i}]']={i};dep[f'{x}[{i}]']=0
    for m in re.finditer(r'hd__(\w+)_(\d+) (\w+) \((.*)\);',t):
        p=re.findall(r'\.(\w+)\(([^)]*)\)',m[4]);o=p[-1][1];ins=[w for _,w in p[:-1]];sup[o]=set().union(*[sup[w] for w in ins]);dep[o]=1+max(dep[w] for w in ins);by[o]=(m[1],ins)
    w='sum[31]';path=[]
    while w in by:
        path.append((max(sup[w]),dep[w])); n=[x for x in by[w][1] if -1 in sup[x]]; w=max(n,key=lambda x:dep[x]) if n else None
    # when is each group ready
    print(fn,'carry (bit,step):',path[::-1])
