# proves every search start (p) and every cleaned version (g), and the chosen finals; shows MOSFETs before/after clean-up
import sys,re,glob,os,statistics as S
sys.path.insert(0,'/home/user/adder_study/verify')
import check as C, multiprocessing as mp
R='/home/user/adder_study/'
def one(f):
    try: r=C.go(f);return f,not r[1],r[3]
    except Exception as e: return f,repr(e)[:80],0
fs=[f for d in('2*/searches','3*/searches/repaired_recipe') for f in glob.glob(R+d+'/*.v') if not re.search(r'_(16|64)\.',f)]
with mp.Pool() as P: res={f:(ok,m) for f,ok,m in P.map(one,fs)}
p=[f for f in res if re.search(r'\.p\d\.v',f)];g=[f for f in res if re.search(r'\.g\d\.v',f)]
print('before clean-up proven',sum(res[f][0] is True for f in p),'of',len(p),'| after',sum(res[f][0] is True for f in g),'of',len(g))
print([ (f,res[f]) for f in res if res[f][0] is not True][:5])
runs=sorted({re.sub(r'\.g\d\.v','',f) for f in g})
for r in runs:
    c=sorted((res[f][1],f) for f in g if f.startswith(r+'.g'))[0]
    b=c[1].replace('.g','.p')
    print(os.path.basename(r),'start',res[b][1],'-> cleaned',c[0],'%.1f%%'%(100*(c[0]/res[b][1]-1)))
