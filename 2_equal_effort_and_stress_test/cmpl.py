import csv,json,collections,statistics as S,sys
from scipy import stats
L=collections.defaultdict(list)
for r in csv.DictReader(open('/mnt/project-files/alu_research/FINAL_adder_numbers/every_layout.csv')): L[r['design']].append((float(r['delay_ns']),float(r['mosfets']),float(r['area_um2']),float(r['mosfets_without_hold'])))
for r in csv.DictReader(open('/mnt/project-files/alu_research/search_variation_29Dec/every_layout.csv')): L[r['design']].append((float(r['delay_ns']),float(r['mosfets']),float(r['area_um2']),float(r['mosfets_without_hold'])))
C=json.load(open('cnt.json'))
for l in open('res.jsonl'):
    r=json.loads(l)
    if r['tag'].startswith('fair_') and r['tag'] in C: L[r['top']].append((r['min_ns'],*C[r['tag']][:3]))
def cmp(a,b,i):
    p,q=[[x[i] for x in L[k]] for k in(a,b)]; d=100*(S.mean(p)/S.mean(q)-1); c=stats.ttest_ind(p,q,equal_var=False).confidence_interval(); n=S.mean(q)/100
    return f"{d:+.1f} [{c.low/n:+.1f},{c.high/n:+.1f}] {'tie' if abs(d)<3 or c.low<=0<=c.high else 'REAL'}"
if __name__=='__main__':
    for b in sys.argv[1].split(','):
        print('vs',b,len(L[b]),[round(S.mean(x[i] for x in L[b]),2) for i in range(4)])
        for a in sys.argv[2].split(','): print(f'  {a:14}',' | '.join(cmp(a,b,i) for i in range(4)))
