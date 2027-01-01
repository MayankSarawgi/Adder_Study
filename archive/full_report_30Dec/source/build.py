import csv,json
F='/mnt/project-files/alu_research/FINAL_adder_numbers/every_pair.csv'
P={(r['design'],r['against'],r['measure']):r for r in csv.DictReader(open(F))}
q=lambda a,b,m:[float(P[a,b,m][c]) for c in('change_pct','low95','high95')]
V=[]
for a in('Jump 2-6-14-8, b','Jump 2-6-14-8, a','Jump 2-6-10-12, a','Jump 2-6-10-12, b','Small hybrid','Fast hybrid'):
    d=P[a,'Sklansky','delay_ns'];V.append(dict(n=a,s={'tie':'Tie','lower':'Faster'}[d['verdict']],d=float(d['change_pct']),m=q(a,'Sklansky','mosfets'),a=q(a,'Sklansky','area_um2'),hc=q(a,'Han-Carlson','mosfets'),ks=q(a,'Kogge-Stone','mosfets'),bk=q(a,'Brent-Kung','mosfets')))
    assert all(P[a,b,'mosfets']['verdict']=='lower' for b in('Sklansky','Han-Carlson','Kogge-Stone','Brent-Kung'))
import re
s=open('src.html').read()
h,m,t=s.partition('<body>');bd,m2,js=t.partition('<script>')
bd=re.sub(r'>[^<]+',lambda x:re.sub(r'\b\d+(?:-\d+){2,}(?: b| a)?\b',lambda y:'<span class="nb">'+y[0]+'</span>',x[0]),bd)
s=h+m+bd+m2+js
s=s.replace('/*T*/',open('table.json').read()).replace('/*V*/',json.dumps(V))
open('pg/index.html','w').write(s.replace('/*D*/null','null'))
open('pg/print.html','w').write(s.replace('/*D*/null',open('draw.json').read()))
