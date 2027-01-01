# Builds the RTL: registered stand-alone adders and 2-stage / 1-stage cores, with logically equal rewrites.
import re, random, pathlib
src = open('gen_src.py').read()
ns = {'__file__': '/tmp/none/flow/x.py'}
exec(src[:src.index('root = pathlib')], ns)
adder, core = ns['adder'], ns['core']
W = '''module {top} (input wire clk, input wire [31:0] a, b, input wire cin, output reg [31:0] sum, output reg cout);
    reg [31:0] ra, rb; reg rc; wire [31:0] s; wire c;
    always @(posedge clk) begin ra <= a; rb <= b; rc <= cin; sum <= s; cout <= c; end
    {inst}
endmodule
'''
for k in ('ripple','bk','hc','sk','ks','plus'):
    t = f'add_{k}'
    inst = 'assign {c, s} = ra + rb + rc;' if k == 'plus' else 'add32 u (.a(ra), .b(rb), .cin(rc), .sum(s), .cout(c));'
    open(f'rtl_add/{t}.v','w').write(W.format(top=t, inst=inst) + ('' if k == 'plus' else adder(k)))
def variant(s, v):
    random.seed(v)
    if v == 0: return s
    s = re.sub(r'(g(\d)\[i\2\] = )(g\d\[i\d\]) \| \((p\d\[i\d\]) & (g\d\[.*?\])\);',
               lambda m: m[0] if random.random() < .5 else f'{m[1]}({m[5]} & {m[4]}) | {m[3]};', s)
    for a, b in (('p0 = a ^ b;','p0 = b ^ a;'),('x_a ^ x_b;','x_b ^ x_a;'),('x_a | x_b;','x_b | x_a;'),('x_a & x_b;','x_b & x_a;'),
                 ('a[31:1] & b[31:1]','b[31:1] & a[31:1]'),('(ex_valid & (ex_rd == ra1))','((ra1 == ex_rd) & ex_valid)')):
        if random.random() < .5: s = s.replace(a, b)
    return s
for n in ('sk_s1','ks_s1','sk_s2','ks_s2','hc_s2','bk_s2','ripple_s2','hc_s1','bk_s1'):
    d = f'dse_{n}_icg_r16'
    for v in range(5): open(f'rtl_core/{n}_v{v}.v','w').write(variant(core(d), v))
