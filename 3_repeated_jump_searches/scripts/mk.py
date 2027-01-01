import csv,statistics as S
from compare import C
O='/mnt/project-files/alu_research/search_variation_29Dec/'
w=csv.writer(open(O+'every_layout.csv','w')); K='u delay_ns mosfets area_um2 nohold hold route ant'.split(); w.writerow(['design','utilisation','delay_ns','mosfets','area_um2','mosfets_without_hold','worst_hold_slack_ns','route_errors','antenna_errors'])
w2=csv.writer(open(O+'summary.csv','w')); w2.writerow('design layouts mean_delay_ns mean_mosfets mean_area_um2 mosfets_vs_locked_sklansky_pct'.split())
for k in sorted(C):
    z=list(C[k].values()); [w.writerow([k]+[round(q[x],3) for x in K]) for q in z]
    m=S.mean(q['mosfets'] for q in z); w2.writerow([k,len(z),round(S.mean(q['delay_ns'] for q in z),2),round(m),round(S.mean(q['area_um2'] for q in z)),round(100*(m/2294.25-1),1)])
