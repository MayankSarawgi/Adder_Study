# independent proof: gate behaviour from the PDK's own Verilog models, yosys + abc SAT equivalence, sequential netlist -> comb by cutting the registers
import re,sys,gzip,glob,subprocess as sp,tempfile,os
from concurrent.futures import ThreadPoolExecutor as T
R='/home/user/adder_study/';B='/home/user/adder_tools/profile/bin/'
V=open('/home/user/adder_tools/pdk/share/pdk/sky130A/libs.ref/sky130_fd_sc_hd/verilog/sky130_fd_sc_hd.v').read()
MOD={}
for m in re.finditer(r'\nmodule +(sky130_fd_sc_hd__\w+) *\(.*?\nendmodule',V,re.S):
    if 'specify' not in m[0] and 'udp_' not in m[0] and not re.search(r'\binput +VPWR',m[0]): MOD.setdefault(m[1],m[0])
W=tempfile.mkdtemp()
open(W+'/g.v','w').write('module gold(input [64:0] i, output [32:0] z); assign z=i[31:0]+i[63:32]+i[64]; endmodule')
sp.run([B+'yosys','-qqp',f'read_verilog {W}/g.v; synth -flatten -top gold; aigmap; write_aiger {W}/g.aig'],check=True)
# register -> wire: the output then is the pure function a+b+cin of the inputs
DF=''.join(f'module sky130_fd_sc_hd__dfxtp_{k}(output Q,input CLK,D); assign Q=D; endmodule\n' for k in(1,2,4))
def one(f,brk=False):
    t=(gzip.open(f,'rt') if f.endswith('.gz') else open(f)).read()
    if '.nl.v' not in f: t=t[t.index('module add32'):]
    t=re.sub(r'^\s*sky130_\w\w_sc_hd__(fill|decap|tap|diode)\w*\s.*?;\n','',t,flags=re.M|re.S)
    if brk: t,n=re.subn(r'(sky130_fd_sc_hd__)a21oi(_\d\s)',r'\1o21ai\2',t,count=1); assert n
    use=set(re.findall(r'sky130_fd_sc_hd__\w+',t));top=re.search(r'module (\w+)',t)[1]
    d=tempfile.mkdtemp(dir=W);open(d+'/c.v','w').write(DF+'\n'.join(MOD[c] for c in use if 'dfxtp' not in c));open(d+'/p.v','w').write(t+f'\nmodule wrap(input [64:0] i, output [32:0] z); {top} x(.a(i[31:0]),.b(i[63:32]),.cin(i[64]),.sum(z[31:0]),.cout(z[32])'+(',.clk(1\'b0)' if '.nl.v' in f else '')+'); endmodule\n')
    r=sp.run([B+'yosys','-qqp',f'read_verilog {d}/c.v {d}/p.v; hierarchy -check -top wrap; proc; flatten; opt_clean; aigmap; write_aiger -symbols {d}/p.aig'],capture_output=True,text=True)
    if r.returncode: return f,'ERR '+r.stderr[-200:]
    return f,' '.join(l for l in sp.run([B+'yosys-abc','-c',f'&r {d}/p.aig; &cec -T 60 {W}/g.aig'],capture_output=True,text=True).stdout.splitlines() if re.search('quivalent|ndecided|rror|iffer',l))
if __name__=='__main__':
    G=lambda p:sorted(glob.glob(R+p))
    S={'locked designs':G('1*/verilog/*.v'),'locked layouts':G('1*/netlists/*.gz'),'equal-effort layouts':G('2*/netlists/fair_*.gz'),'repeat jump layouts':G('3*/netlists/*.gz')}
    if sys.argv[1:]=='t'.split(): S={'try':G('1*/verilog/jump_14_8_b.v')+G('1*/netlists/jump_14_8_b_45*')}
    f0=G('1*/netlists/jump_14_8_b_45*')[0];print('broken:',one(f0,True)[1][:60])
    with T(4) as P:
        for k,fs in S.items():
            r=list(P.map(one,fs));ok=sum('Networks are equivalent' in x[1] for x in r);print(k,ok,'of',len(r),[x for x in r if 'Networks are equivalent' not in x[1]][:3],flush=True)
