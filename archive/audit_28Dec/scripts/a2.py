# page table vs csv vs raw timing
import json,re,csv,statistics as S,collections,math
W='/tmp/w/'
t=open(W+'smart_merges_28Dec/page/index.html').read(); D=json.loads(re.search(r'const D=(\[\[.*?\]\]);',t)[1])
C={r['design']:r for r in csv.DictReader(open(W+'smart_merges_28Dec/summary.csv'))}
keys='design layouts clock_target_ns mean_ns min_ns max_ns mean_mosfets mean_area_um2 wire_um worst_hold_ns mosfets_before_layout merge_gates steps'.split()
bad=0
for r in D:
    for k,v in zip(keys[1:],r[1:]):
        if float(C[r[0]][k])!=float(v): print('MISMATCH',r[0],k,v,C[r[0]][k]); bad+=1
print('smart page rows',len(D),'mismatches',bad)
# claims
f=lambda k,c:float(C[k][c])
for a in 'lean_fast lean_a lean_b lean_c lean_d lean_e lean_mix'.split():
    print(a,*['%s vs %s: area %.1f%% mos %.1f%% ns %.1f%%'%(a,b,*[100*(f(a,c)/f(b,c)-1) for c in('mean_area_um2','mean_mosfets','mean_ns')]) for b in('hybrid_fast','hybrid_small')],sep=' | ')
print('step2 vs small',[round(100*(f('step_2',c)/f('hybrid_small',c)-1),1) for c in('mean_mosfets','mean_area_um2','mean_ns')])
t=open(W+'hybrid_adder_28Dec/page/index.html').read(); print(re.search(r'const D=(\[\[.*?\]\]);',t)[1])
