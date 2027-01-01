# write the group skeleton of a finished adder as a start file for the pattern search
import sys,importlib.util; sp=importlib.util.spec_from_file_location('st','groups_view.py'); st=importlib.util.module_from_spec(sp); sp.loader.exec_module(st)
r,gr,_=st.an(sys.argv[1]); d={i:[-1] for i in range(32)}
for a,b in gr:
    if b>=0 and b!=a: d[a].append(b)
open(sys.argv[2],'w').write('// skeleton\n// '+' '.join(f'{m}:'+','.join(map(str,sorted(set(v),reverse=True)))+',' for m,v in d.items())+'\n')
