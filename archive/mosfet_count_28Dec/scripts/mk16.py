import re,glob,os
os.makedirs('g16',exist_ok=True)
Z=glob.glob('zip/*/')[0]
g=open(Z+'flow/gen.py').read()
i=g.index('# ---------------------------------------------------------------- core')
a,c=g[:i],g[i:]
def w16(t):
    for x,y in (('[31:0]','[15:0]'),('[30:0]','[14:0]'),('[31:1]','[15:1]'),('[32:0]','[16:0]'),('[31]','[15]'),('< 32','< 16'),("32'd0","16'd0"),("31'd0","15'd0"),('32*','16*'),(': 32]',': 16]'),('[4:0]         shamt','[3:0]         shamt'),('x_b[4:0]','x_b[3:0]'),('c[32]','c[16]')): t=t.replace(x,y)
    return t
a16=w16(a).replace('(1, 2, 4, 8, 16)','(1, 2, 4, 8)').replace('(8, 4, 2, 1)','(4, 2, 1)').replace('(2, 4, 8, 16)','(2, 4, 8)')
ns={'__name__':'x'}; exec(a16,ns); adder16=ns['adder']
KEEP=('instr,','imm_i  =')
def core16(txt,add):
    head=txt[:txt.index('endmodule')+9]; o=[]
    for l in head.split('\n'):
        if 'instr[' in l and 'imm_i' in l: l="    wire [15:0] imm_i  = {{4{instr[31]}}, instr[31:20]};"
        elif 'instr' in l and '[31:0] instr' in l or 'instr[' in l: pass
        else: l=w16(l)
        o.append(l)
    r='\n'.join(o)
    if '_r32' in txt: r=r.replace('k < 16','k < 32')
    return r+'\n'+adder16(add)
for f in sorted(glob.glob(Z+'rtl/*.v')):
    n=os.path.basename(f)[:-2]; t=open(f).read()
    open(f'g16/{n}.v','w').write(core16(t,n.split('_')[1]))
S='/mnt/project-files/alu_research/synthesis_check_25Dec/rtl_2stage_5adders/'
for f in glob.glob(S+'*.v'):
    n=os.path.basename(f)[:-2]
    open(f'g16/{n}.v','w').write(core16(open(f).read(),n.split('_')[1]))
for k in('ripple','bk','hc','sk','ks'): open(f'g16/add_{k}.v','w').write(adder16(k))
# hand-mapped 16 bit
m=open('/mnt/project-files/alu_research/adder_study_25Dec/scripts/mapped.py').read()
m=re.sub(r"src = open.*\n",'',m); m16=m.replace('n=32','n=16').replace('(1,2,4,8,16)','(1,2,4,8)').replace('(8,4,2,1)','(4,2,1)').replace('(2,4,8,16)','(2,4,8)').replace('range(32)','range(16)').replace('range(1, 32)','range(1, 16)').replace('G[31]','G[15]').replace('[31:0]','[15:0]')
for tag,src in(('16',m16),('32',m)):
    ns={'__name__':'x'}; exec(src,ns)
    for k in('ripple','bk','hc','sk','ks'): open(f'g16/map{tag}_{k}.v','w').write(ns['build'](k))
# testbench
t=open(Z+'sim/tb_rv_alu.v').read()
o=[]
for l in t.split('\n'):
    if 'result;' in l or 'ref_regs [' in l or 'function [31:0] ref_alu' in l or 'input is_op;' in l or 'reg [31:0] sra' in l or 'output [31:0] res' in l or 'hr [' in l: l=l.replace('[31:0]','[15:0]')
    l=l.replace("ok; reg [31:0] a, b;","ok; reg [15:0] a, b;").replace('b[4:0]','b[3:0]').replace("{{20{ins[31]}}","{{4{ins[31]}}").replace('reg [31:0] ins, r;','reg [31:0] ins; reg [15:0] r;').replace("res = 32'd0","res = 16'd0")
    o.append(l)
open('g16/tb.v','w').write('\n'.join(o))
open('g16/tba.v','w').write('''module tba; reg [15:0] a,b; reg c; wire [15:0] s; wire co; integer i,e; add32 u(.a(a),.b(b),.cin(c),.sum(s),.cout(co));
initial begin e=0; for(i=0;i<200000;i=i+1) begin a=$random; b=(i%4==0)? ~a ^ (1<<(i%17)) : $random; c=$random; #1; if({co,s}!=={1'b0,a}+{1'b0,b}+c) e=e+1; end $display("ADD16 errors %0d",e); $finish; end endmodule''')
ops={'and':'assign y=a&b;','or':'assign y=a|b;','xor':'assign y=a^b;','add':'assign y=a+b;','sub':'assign y=a-b;','addsub':'assign y= m ? a-b : a+b;','slt_signed':'assign y=$signed(a)<$signed(b);','sltu':'assign y=a<b;','sll':'assign y=a<<b[LG-1:0];','srl':'assign y=a>>b[LG-1:0];','sra':'assign y=$signed(a)>>>b[LG-1:0];','reg_1word':'reg [W-1:0] q; always @(posedge clk) q<=a; assign y=q;'}
for W,LG in((16,4),(32,5)):
  for k,v in ops.items():
    open(f'g16/op{W}_{k}.v','w').write(f"module op{W}_{k}(input clk,input m,input [{W-1}:0] a,b,output [{W-1}:0] y); {v.replace('LG-1',str(LG-1)).replace('W-1',str(W-1))} endmodule")
