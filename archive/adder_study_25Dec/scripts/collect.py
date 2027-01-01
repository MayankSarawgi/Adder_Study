import json,glob,os,csv,sys
rows=[]
for d in sorted(glob.glob('runs/*/')):
    t=d.split('/')[1]; rs=sorted(glob.glob(d+'runs/*/'))
    if not rs: continue
    st=[s for s in glob.glob(rs[-1]+'*/state_out.json')]
    cfg=json.load(open(rs[-1]+'resolved.json')); T=float(cfg['CLOCK_PERIOD'])
    def get(pat,c):
        f=[s for s in st if pat in s]
        if not f: return {}
        m=json.load(open(f[0]))['metrics']; return m
    a=get('stamidpnr-3','')or{}; b=get('stapostpnr','')or{}
    fl=[s for s in st if 'lvs' in s]; fin=max(st,key=lambda s:int(os.path.basename(os.path.dirname(s)).split('-')[0])) if st else None
    m=json.load(open(fin))['metrics'] if fin else {}
    r=dict(run=t,T=T,strat=cfg['SYNTH_STRATEGY'],util=cfg['FP_CORE_UTIL'])
    k='timing__setup__ws__corner:'
    if a: r['pre_ns']=round(T-float(a[k+'nom_ss_100C_1v60']),3); r['pre_area']=round(float(a['design__instance__area__stdcell'])); r['pre_power_uW']=round(1e6*float(a['power__total']),1)
    if b:
        r['post_ns']=round(T-float(b['timing__setup__ws']),3); r['post_nom_ss_ns']=round(T-float(b[k+'nom_ss_100C_1v60']),3); r['post_area']=round(float(b['design__instance__area__stdcell'])); r['post_power_uW']=round(1e6*float(b['power__total']),1); r['wire_um']=b.get('route__wirelength')
        for n,q in (('drc','magic__drc_error__count'),('kdrc','klayout__drc_error__count'),('lvs','design__lvs_error__count'),('hold','timing__hold__ws')): r[n]=m.get(q)
    rows.append(r)
F=['run','T','strat','util','pre_ns','pre_area','pre_power_uW','post_ns','post_nom_ss_ns','post_area','post_power_uW','wire_um','drc','kdrc','lvs','hold']
w=csv.DictWriter(open('all.csv','w'),F); w.writeheader(); w.writerows(rows)
if len(sys.argv)>1:
    for r in rows:
        if any(p in r['run'] for p in sys.argv[1:]): print({k:r.get(k) for k in ('run','pre_ns','pre_area','post_ns','post_nom_ss_ns','post_area','drc','lvs')})
