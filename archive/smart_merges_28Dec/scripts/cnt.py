# merges and steps of a structural netlist. bottom row = gates that see one bit only; last row = gates that make a sum bit; merges = the rest
import re,sys,json
def info(fn):
    t=open(fn).read(); t=t[t.index('module add32'):]; sup={'cin':frozenset(['c'])}; dep={'cin':0}; prod={}; g=[]
    for i in range(32): 
        for x in 'ab': sup[f'{x}[{i}]']=frozenset([i]); dep[f'{x}[{i}]']=0
    for m in re.finditer(r'hd__(\w+)_(\d+) (\w+) \((.*)\);',t):
        p=dict(re.findall(r'\.(\w+)\(([^)]*)\)',m[4])); o=p.pop('X',None) or p.pop('Y'); g.append((m[1],o,list(p.values())))
    bot=merge=last=inv=0
    for f,o,i in g:
        sup[o]=frozenset().union(*[sup[x] for x in i]); dep[o]=1+max(dep[x] for x in i)
        if len(sup[o])==1: bot+=1
        elif o.startswith('sum'): last+=1
        elif f in('inv','buf'): inv+=1
        else: merge+=1
    return dict(gates=len(g),bottom=bot,merge_gates=merge,inverters=inv,last=last,steps=max(dep.values()))
if __name__=='__main__':
    for f in sys.argv[1:]: print(f,info(f))
