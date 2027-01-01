import json,re
d=json.load(open('../page_data.json')); d.pop('pts')
s=open('src.html').read(); b=open('body.html').read()
b=re.sub(r'\b2-6-1\d-\d+(?: [ab]\b)?',lambda m:'<span class="nb">'+m[0]+'</span>',b)
s=s.replace('@H1@','Our jump and hybrid adders use 18 to 23% less energy than Sklansky').replace('@LEAD@','''<p>The savings in MOSFETs and area carry over to power, at the same speed or slightly better. The small hybrid uses the least energy of the fast adders, and the jump adders are 3 to 6% behind it.</p>
<div class="k"><div><b>3.28 pJ</b>per addition for the small hybrid. Sklansky needs 4.26 pJ.</div><div><b>0.66 mW</b>at 200 million additions per second, against 0.85 mW.</div><div><b>16 × 8</b>adders times layouts, each run with 5,000 random additions.</div><div><b>Unchanged</b>The locked speed, MOSFET and area numbers.</div></div>''').replace('@BODY@',b)
s=s.replace('/*D*/',json.dumps(d)).replace('/*LB*/',json.dumps({'sk_sized':['Sklansky',12,4,0],'hc_sized':['Han-Carlson',12,4,0],'ks_sized':['Kogge-Stone',13,4,0],'bk_sized':['Brent-Kung',0,-14,0],'hybrid_fast':['Fast hybrid',-10,18,0],'hybrid_small':['Small hybrid',12,8,0]}))
open('index.html','w').write(s)
