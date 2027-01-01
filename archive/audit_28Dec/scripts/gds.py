# independent recount from the GDS: cell references x transistors in the PDK SPICE netlist
import gdstk,sys,re,collections,glob,csv
SP='/home/user/pdk_dl/x/share/pdk/sky130A/libs.ref/sky130_fd_sc_hd/spice/sky130_fd_sc_hd.spice'
M={};cur=None
for l in re.sub(r'\n\+',' ',open(SP).read()).splitlines():
    t=l.split()
    if not t: continue
    if t[0].lower()=='.subckt': cur=t[1];M[cur]=0
    elif t[0].lower()=='.ends': cur=None
    elif cur and re.search(r'fet_01v8|fet_g5v0|special_[np]fet',l): 
        m=re.search(r'\bm(?:ult)?=(\d+)',l); M[cur]+=int(m[1]) if m else 1
old={r[0]:int(r[1]) for r in list(csv.reader(open('/tmp/w/mosfet_count_28Dec/mosfets_per_cell.csv')))[1:]}
diff=[(k,old[k],M.get('sky130_fd_sc_hd__'+k)) for k in old if old[k]!=M.get('sky130_fd_sc_hd__'+k)]
print('cells in table',len(old),'disagreeing with my count',diff[:10],len(diff))
for f in sorted(glob.glob('/tmp/w/*28Dec/layouts/*.gds')):
    top=max(gdstk.read_gds(f).top_level(),key=lambda c:len(c.references)); C=collections.Counter(r.cell_name for r in top.references if r.cell_name.startswith('sky130'))
    # GDS can't tell clock/pin buffers from adder buffers by instance name unless property present
    props=[r.properties for r in top.references if r.properties][:2]
    lg={k:v for k,v in C.items() if not re.search(r'__(df|fill|decap|tap|diode)',k)}
    print(f.split('/')[-1],'all non-filler cells MOS',sum(M[k]*v for k,v in lg.items()),'cells',sum(lg.values()),'flops',sum(v for k,v in C.items() if '__df' in k),'clkbuf',{k[16:]:v for k,v in lg.items() if 'clkbuf' in k or 'dly' in k},'props',len(props) and props[0][:2])
