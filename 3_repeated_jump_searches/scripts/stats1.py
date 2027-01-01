import re,glob,statistics as S,math,sys
def g(k): return [int(re.search(r'est [\d.]+ gates \d+ mos (\d+)',open(f'e/{k}_{i}.log').read())[1]) for i in range(1,7)]
D={k:g(k) for k in 'e14_ev2 e14_lf2 e10_ev2 e10_lf2 o14_ev2 o14_lf2 e14_sk'.split()}
def ci(p,q):
    d=S.mean(p)-S.mean(q); a,b=S.variance(p)/len(p),S.variance(q)/len(q); s=math.sqrt(a+b); df=s**4/((a*a+b*b)/5)
    from scipy.stats import t; h=t.ppf(.975,df)*s; return round(d),round(d-h),round(d+h)
for a,b in [('e14_ev2','e14_lf2'),('e10_ev2','e10_lf2'),('o14_lf2','o14_ev2'),('e14_sk','e14_lf2')]: print(a,'minus',b,ci(D[a],D[b]))
m=[x-y for a,b in [('e14_ev2','e14_lf2'),('e10_ev2','e10_lf2'),('o14_lf2','o14_ev2')] for x,y in zip(D[a],D[b])]
print('aligned minus misaligned, 18 same-seed pairs',S.mean(m),'se',S.stdev(m)/18**.5,'better in',sum(x<0 for x in m),sorted(m))
