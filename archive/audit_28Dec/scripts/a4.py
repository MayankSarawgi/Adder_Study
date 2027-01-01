import csv,re,statistics as S
R={r['run']:r for r in csv.DictReader(open('/tmp/w/adder_study_25Dec/all.csv'))}
T='''AREA_3 8.58 7.55 5.68 6.48 5.68 7.49
DELAY_1 10.26 9.12 6.69 7.51 6.41 8.99
DELAY_0 10.51 9.70 6.95 7.89 6.65 9.71
DELAY_3 10.51 9.62 7.14 7.67 6.73 9.84
DELAY_4 6.63 8.07 7.18 7.66 9.27 7.28
AREA_0 14.90 12.32 9.39 9.77 11.19 10.87'''
bad=[];n=0
for l in T.splitlines():
    q=l.split()
    for a,v in zip('ripple bk hc sk ks plus'.split(),q[1:]):
        r=R.get(f'a_{a}_{q[0]}'); n+=1
        if not r or abs(float(r['post_ns'])-float(v))>.0051: bad.append((a,q[0],v,r and r['post_ns']))
print('recipe table',n,'cells, bad',bad)
W={}
for l in open('/tmp/w/adder_study_25Dec/re_t7.txt'):
    a=l.split(); W[a[0]]=7-float(a[-1])*1e9
for k,m,lo,hi,ar in(('sk',7.29,7.24,7.38,39640),('mapks',7.33,7.29,7.41,46700),('ks',7.36,7.25,7.44,39560),('mapsk',7.37,7.30,7.44,46630),('hc',7.79,7.66,7.85,40070),('bk',9.74,0,0,39870),('ripple',10.07,0,0,39610)):
    t=[f't7_{k}_s2_v{i}' for i in range(3) if f't7_{k}_s2_v{i}' in W]; x=[W[i] for i in t]
    print(k,'doc',m,lo,hi,ar,'raw %.3f %.3f %.3f'%(S.mean(x),min(x),max(x)),round(S.mean(float(R[i]['pre_area']) for i in t)))
f=[r for r in R.values() if r['drc'] not in('',None)]
print('finished',len(f),'with DRC/LVS nonzero',[r['run'] for r in f if (r['drc'],r['kdrc'],r['lvs'])!=('0','0','0')]); print('hold<0',[(r['run'],r['hold']) for r in f if float(r['hold'])<0])
