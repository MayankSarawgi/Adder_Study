import json,csv,glob,re,statistics as S,math,sys,os
sys.path.insert(0,'/home/user/adder_study/verify');import check as C
R='/home/user/adder_study/';post={}
for r in csv.DictReader(open(R+'3_repeated_jump_searches/every_layout.csv')): post[(r['design'],int(float(r['utilisation'])))]=(float(r['delay_ns']),int(r['mosfets']),int(r['mosfets_without_hold']),float(r['area_um2']))
cj=json.load(open(R+'2_equal_effort_and_stress_test/counts.json'))
for l in open(R+'2_equal_effort_and_stress_test/all_runs.jsonl'):
    r=json.loads(l)
    if r['tag'].startswith('fair_sk_fair6_'): c=cj[r['tag']];post[('sk_fair6',int(r['util']))]=(r['min_ns'],c[0],c[2],c[1])
t={8:2.145}
rows=[]
for p,q,name in(('pre_r14','rep_14_8_1','jump 2-6-14-8'),('pre_r10','rep_10_12_1','jump 2-6-10-12'),('pre_sk6','sk_fair6','Sklansky')):
    A=[];B=[]
    for u in range(41,49):
        o=f'/tmp/w/out/{p}_{u}';f=f'/tmp/w/fast/{p}_{u}'
        if os.path.exists(o+'/result.txt'):
            m=json.load(open(glob.glob(o+'/runs/*/final/metrics.json')[0]));nl=f'{o}/{p}.nl.v'
        else:m=json.load(open(sorted(glob.glob(f+'/runs/*/*-openroad-stapostpnr/state_out.json'))[-1]))['metrics'];nl=f'{f}/{p}.nl.v'
        g=C.go(nl);assert not g[1],nl
        assert m['timing__hold_vio__count']==0 and m['route__drc_errors']==0
        v=(3.6-float(m['timing__setup__ws']),g[3],m['design__max_slew_violation__count'],m['design__max_cap_violation__count'])
        A.append(v);B.append(post[(q,u)]);rows.append((name,u,'%.3f'%v[0],v[1],'%.3f'%B[-1][0],B[-1][1]))
        assert v[2]==v[3]==0
    for i,n in((0,'delay'),(1,'mosfets')):
        a=[x[i] for x in A];b=[x[i] for x in B];d=S.mean(b)-S.mean(a);se=math.sqrt(S.variance(a)/8+S.variance(b)/8)
        vm=(S.variance(a)/8+S.variance(b)/8)**2/((S.variance(a)/8)**2/7+(S.variance(b)/8)**2/7)
        # conservative t for Welch df
        tt={7:2.365,8:2.306,9:2.262,10:2.228,11:2.201,12:2.179,13:2.160,14:2.145}[int(vm)]
        print(name,n,'before %.2f after %.2f change %.1f%% [%.1f,%.1f] n=%d'%(S.mean(a),S.mean(b),100*d/S.mean(a),100*(d-tt*se)/S.mean(a),100*(d+tt*se)/S.mean(a),len(a)))
w=csv.writer(open('/tmp/w/before_after_cleanup.csv','w'));w.writerow('adder,utilisation,delay_before,mosfets_before,delay_after,mosfets_after'.split(','));w.writerows(rows)
