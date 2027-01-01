# for every design: how many neighbouring-bit groups end on even / odd bits, and final MOSFETs
import sys,re,struct as _s
import importlib.util; sp=importlib.util.spec_from_file_location('st','groups_view.py'); st=importlib.util.module_from_spec(sp); sp.loader.exec_module(st)
for f in sys.argv[1:]:
    r,gr,fan=st.an(f); p=[a for a,b in gr if a-b==1 and b>=0]
    print(f.split('/')[-1][:-2],'mos',r['total'],'gates',r['gates'],'upsize',r['upsize'],'pairs even',sum(a%2==0 for a in p),'odd',sum(a%2 for a in p),'groups',r['distinct groups'],'pairs',p)
