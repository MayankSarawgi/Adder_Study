# Makes the follow-up cores: every one is the 2-stage Sklansky core with one or more changes to the ALU surroundings or the pipeline.
#   python3 mkvar.py  -> rtl_v/<name>_v<k>.v   (module name core_<name>)
import re, random
ORIG = open('rtl_core/sk_s2_v0.v').read()
ADD  = ORIG[ORIG.index('// Sklansky: 5'):]
MAP  = {k: open(f'rtl_core/map{k}_s2_v0.v').read() for k in ('sk', 'ks')}
MAP  = {k: s[s.index('endmodule') + 10:] for k, s in MAP.items()}

def sub1(s, a, b):
    assert s.count(a) == 1, (s.count(a), a[:70]); return s.replace(a, b)
def between(s, a, b, new):
    i = s.index(a); j = s.index(b, i); return s[:i] + new + s[j:]

SEL_REG = '''        s_add <= funct3 == 3'b000; s_sll <= funct3 == 3'b001; s_slt <= funct3 == 3'b010; s_sltu <= funct3 == 3'b011;
        s_xor <= funct3 == 3'b100; s_srx <= funct3 == 3'b101; s_or  <= funct3 == 3'b110; s_and  <= funct3 == 3'b111;
'''
SHIFT = {  # name: Verilog giving sll_o and srx_o (right logical or arithmetic); shl = shift left, sg = fill bit
 'rev': '''    // one right shifter; left shifts go through it bit-reversed
    wire [31:0] rin, rout; genvar q;
    generate for (q = 0; q < 32; q = q + 1) begin : g_rev assign rin[q] = shl ? x_a[31-q] : x_a[q]; assign sll_o[q] = rout[31-q]; end endgenerate
    wire signed [32:0] rwide = $signed({sg, rin}) >>> shamt;
    assign rout = rwide[31:0]; assign srx_o = rout;
''',
 'mask': '''    // rotate right once, then mask off the wrapped bits
    wire [4:0]  ramt = shl ? -shamt : shamt;
    wire [63:0] rr   = {x_a, x_a} >> ramt;
    wire [31:0] mr   = 32'hffffffff >> shamt, ml = 32'hffffffff << shamt;
    assign sll_o = rr[31:0] & ml;
    assign srx_o = (rr[31:0] & mr) | ({32{sg}} & ~mr);
''',
 'r4': '''    // radix-4: decoded selects, three AND-OR levels instead of five 2:1 mux levels
    wire [3:0] d0 = 4'b1 << shamt[1:0], d1 = 4'b1 << shamt[3:2]; wire d2 = shamt[4]; wire [2:0] s3 = {3{sg}};
    wire [31:0] r0 = ({32{d0[0]}} & x_a) | ({32{d0[1]}} & {sg, x_a[31:1]}) | ({32{d0[2]}} & {{2{sg}}, x_a[31:2]}) | ({32{d0[3]}} & {{3{sg}}, x_a[31:3]});
    wire [31:0] r1 = ({32{d1[0]}} & r0) | ({32{d1[1]}} & {{4{sg}}, r0[31:4]}) | ({32{d1[2]}} & {{8{sg}}, r0[31:8]}) | ({32{d1[3]}} & {{12{sg}}, r0[31:12]});
    assign srx_o = d2 ? {{16{sg}}, r1[31:16]} : r1;
    wire [31:0] l0 = ({32{d0[0]}} & x_a) | ({32{d0[1]}} & {x_a[30:0], 1'b0}) | ({32{d0[2]}} & {x_a[29:0], 2'b0}) | ({32{d0[3]}} & {x_a[28:0], 3'b0});
    wire [31:0] l1 = ({32{d1[0]}} & l0) | ({32{d1[1]}} & {l0[27:0], 4'b0}) | ({32{d1[2]}} & {l0[23:0], 8'b0}) | ({32{d1[3]}} & {l0[19:0], 12'b0});
    assign sll_o = d2 ? {l1[15:0], 16'b0} : l1;
'''}

def build(name, opt):
    o = set(opt.split()); s = ORIG[:ORIG.index('// Sklansky: 5')]
    s = s.replace('dse_sk_s2_icg_r16', 'core_' + name); s = re.sub(r'^//.*\n//.*\n', f'// core_{name}: 2-stage Sklansky core with changes: {opt or "none"}\n', s)
    sh = [x[2:] for x in o if x.startswith('sh')]
    # ---- result select ----
    if 'sel' in o:                      # decode the select one stage earlier into one-hot registers, then AND-OR
        s = sub1(s, '    reg          ex_sub, ex_sra;\n', '    reg          ex_sub, ex_sra;\n    reg          s_add, s_sll, s_slt, s_sltu, s_xor, s_srx, s_or, s_and;\n')
        s = sub1(s, '        ex_funct3 <= funct3;\n', SEL_REG)
        s = sub1(s, '    reg [2:0]    ex_funct3;\n', ''); s = sub1(s, '    wire [2:0]  x_f3 = ex_funct3;\n', '')
        s = between(s, '    always @(*) begin\n        case (x_f3)', '    // ================= Outputs', '''    always @(*) alu_out = ({32{s_add}} & add_out) | ({32{s_sll}} & (x_a << shamt)) | ({32{s_srx}} & (x_sra ? sra_res : (x_a >> shamt)))
        | ({32{s_xor}} & (x_a ^ x_b)) | ({32{s_or}} & (x_a | x_b)) | ({32{s_and}} & (x_a & x_b)) | {31'd0, (s_slt & lt_s) | (s_sltu & lt_u)};

''')
    if sh:
        shl = 's_sll' if 'sel' in o else "(x_f3 == 3'b001)"
        s = sub1(s, '    wire signed [31:0] sra_res = $signed(x_a) >>> shamt;\n',
                 f'    wire [31:0] sll_o, srx_o; wire shl = {shl}; wire sg = x_sra & x_a[31] & ~shl;\n' + SHIFT[sh[0]])
        s = s.replace('(x_a << shamt)', 'sll_o').replace('x_a << shamt', 'sll_o').replace('(x_sra ? sra_res : (x_a >> shamt))', 'srx_o').replace('x_sra ? sra_res : (x_a >> shamt)', 'srx_o')
    # ---- load on the shift amount: one register copy for each half of the shifter users ----
    if 'dup' in o:
        s = sub1(s, '    reg          ex_sub, ex_sra;\n', '    reg          ex_sub, ex_sra;\n    (* keep *) reg [4:0] sh1, sh2, sh3;      // private copies of the shift amount\n')
        s = sub1(s, '        ex_b      <= op_b;\n', '        ex_b      <= op_b;\n        sh1 <= op_b[4:0]; sh2 <= op_b[4:0]; sh3 <= op_b[4:0];\n')
        s = s.replace('$signed(x_a) >>> shamt', '$signed(x_a) >>> sh1').replace('x_a << shamt', 'x_a << sh2').replace('x_a >> shamt', 'x_a >> sh3')
    # ---- adder's second operand inverted before the register ----
    if 'badd' in o:
        s = sub1(s, '    reg          ex_sub, ex_sra;\n', '    reg          ex_sub, ex_sra;\n    reg [31:0]   ex_badd;                 // operand b, already inverted for subtract\n')
        s = sub1(s, '        ex_b      <= op_b;\n', '        ex_b      <= op_b;\n        ex_badd   <= op_b ^ {32{d_sub}};\n')
        s = sub1(s, '.b(x_sub ? ~x_b : x_b)', '.b(ex_badd)')
    # ---- forwarding as one last 2:1 mux ----
    if 'fwd2' in o:
        s = between(s, '    wire [31:0] rs1_val = ', '    // ================= Stage 1 -> stage 2', '''    wire fa = ex_valid & (ex_rd == ra1) & (ra1 != 0), fb = ex_valid & (ex_rd == ra2) & (ra2 != 0) & ~is_opimm;
    wire [31:0] rb = is_opimm ? imm_i : rf[32*ra2 +: 32];
    wire [31:0] rs1_val = fa ? alu_out : rf[32*ra1 +: 32];      // the late ALU result meets only one 2:1 mux
    wire [31:0] op_b    = fb ? alu_out : rb;

''')
    # ---- write-back stage: registers are written from 'result' ----
    if 'wb' in o or 'wbx' in o:
        s = sub1(s, '    reg [3:0]    ex_rd;\n', "    reg [3:0]    ex_rd;\n    reg          wb_valid;                  // write-back stage: value is in 'result'\n    reg [3:0]    wb_rd;\n")
        s = sub1(s, '.GATE(ex_valid & (ex_rd == k))', '.GATE(wb_valid & (wb_rd == k))'); s = sub1(s, 'mem <= alu_out', 'mem <= result')
        s = s.replace("begin result_valid <= 1'b0; illegal", "begin wb_valid <= 1'b0; result_valid <= 1'b0; illegal").replace('begin result_valid <= ex_valid;', 'begin wb_valid <= ex_valid; result_valid <= ex_valid;')
        s = sub1(s, 'illegal <= ex_illegal; end\n', 'illegal <= ex_illegal; end\n    always @(posedge clk) if (ex_valid) wb_rd <= ex_rd;\n')
        if 'wb' in o:
            for r in '12': s = re.sub(rf'(\(ex_valid & \(ex_rd == ra{r}\)\) \? alu_out : .*\n)', rf'\1                          (wb_valid & (wb_rd == ra{r})) ? result  :   // forward from write-back\n', s)
            assert s.count('? result  :') == 2
    # ---- forwarding moved to the front of the ALU stage ----
    if 'fx' in o or 'wbx' in o:
        old = '(wb_valid & (wb_rd == ra{r})) ? result  :   // forward from write-back' if 'wbx' in o else ''
        for r in '12':
            s = re.sub(rf' *\(ex_valid & \(ex_rd == ra{r}\)\) \? alu_out : .*\n', ('                          ' + old.format(r=r) + '\n') if old else '', s)
        s = sub1(s, '    reg          ex_sub, ex_sra;\n', "    reg          ex_sub, ex_sra;\n    reg          fw_a, fw_b;                // this operand is the previous result: take it from 'result'\n")
        s = sub1(s, '        ex_b      <= op_b;\n', '''        ex_b      <= op_b;
        fw_a      <= ex_valid & (ex_rd == ra1) & (ra1 != 0);
        fw_b      <= ex_valid & (ex_rd == ra2) & (ra2 != 0) & ~is_opimm;
''')
        s = sub1(s, 'wire [31:0] x_a  = ex_a, x_b = ex_b;', 'wire [31:0] x_a  = fw_a ? result : ex_a, x_b = fw_b ? result : ex_b;')
    if 'late' in o:                     # fixed gates so the late sum bits always meet the fewest gates (synthesis cannot see that they are late)
        s = sub1(s, 'alu_out = ({32{s_add}} & add_out) | ', 'alu_rest = ')
        s = sub1(s, 'always @(*) alu_rest = ', 'wire [31:0] alu_rest;\n    assign alu_rest = ')
        s = sub1(s, '    reg  [31:0] alu_out;\n', '    wire [31:0] alu_out;\n')
        s = sub1(s, '    // ================= Outputs', '''    genvar m;
    generate for (m = 0; m < 32; m = m + 1) begin : g_late
        sky130_fd_sc_hd__a21o_2 u_sel (.A1(add_out[m]), .A2(s_add), .B1(alu_rest[m]), .X(alu_out[m]));
    end endgenerate

    // ================= Outputs''')
        i = s.index('    wire [31:0] rs1_val = '); j = s.index('    // ================= Stage 1 -> stage 2')
        w = ['(wb_valid & (wb_rd == ra%d)) ? result : ' % r if 'wb' in o else '' for r in (1, 2)]
        s = s[:i] + f'''    wire fa = ex_valid & (ex_rd == ra1) & (ra1 != 0), fb = ex_valid & (ex_rd == ra2) & (ra2 != 0) & ~is_opimm;
    wire [31:0] ra_v = (fa | (ra1 == 0)) ? 32'd0 : {w[0]}rf[32*ra1 +: 32];                  // everything that is ready early
    wire [31:0] rb_v = fb ? 32'd0 : is_opimm ? imm_i : (ra2 == 0) ? 32'd0 : {w[1]}rf[32*ra2 +: 32];
    wire [31:0] rs1_val, op_b;
    genvar f;
    generate for (f = 0; f < 32; f = f + 1) begin : g_fwd
        sky130_fd_sc_hd__a21o_2 u_a (.A1(alu_out[f]), .A2(fa), .B1(ra_v[f]), .X(rs1_val[f]));
        sky130_fd_sc_hd__a21o_2 u_b (.A1(alu_out[f]), .A2(fb), .B1(rb_v[f]), .X(op_b[f]));
    end endgenerate

''' + s[j:]
    if 'cmp' in o:                      # same idea for the compare result: carry out -> one mux -> one OR -> bit 0
        s = sub1(s, '    // ================= Outputs', '''    wire flip = s_slt & (x_a[31] ^ x_b[31]);           // signed compare with different signs: answer is the other way round
    wire c_if1 = flip, c_if0 = (s_slt | s_sltu) & ~flip; wire lt_bit;
    sky130_fd_sc_hd__mux2_2 u_lt (.A0(c_if0), .A1(c_if1), .S(add_cout), .X(lt_bit));
    sky130_fd_sc_hd__or2_2  u_b0 (.A(lt_bit), .B(alu_rest[0]), .X(alu_out[0]));

    // ================= Outputs''')
        s = sub1(s, 'for (m = 0; m < 32; m = m + 1) begin : g_late', 'for (m = 1; m < 32; m = m + 1) begin : g_late')
        s = sub1(s, "{31'd0, (s_slt & lt_s) | (s_sltu & lt_u)}", "{31'd0, s_add & add_out[0]}")
    if 'slt' in o:                      # signed compare from the carry out instead of from sum bit 31 (one gate level less after the adder)
        s = sub1(s, 'wire lt_s = (x_a[31] ^ x_b[31]) ? x_a[31] : add_out[31]; ', 'wire lt_s = lt_u ^ (x_a[31] ^ x_b[31]); ')
    add = MAP['sk'] if 'map' in o else MAP['ks'] if 'mapks' in o else ADD
    return s + add

S1 = open('rtl_core/sk_s1_v0.v').read().replace('dse_sk_s1_icg_r16', 'core_p1')

# 4 stages: read | EX1 | EX2 | write back. An instruction that needs the result of the one just before it waits one cycle (ready = 0).
def p4():
    s = build('p4', 'wbx')
    s = s.replace('2-stage Sklansky core with changes: wbx', '4 stages (read | ALU part 1 | ALU part 2 | write back); needs one wait cycle for back-to-back dependencies')
    s = sub1(s, '    output reg         illegal\n', '    output reg         illegal,\n    output wire        ready            // 0 = hold instr for one more cycle\n')
    s = sub1(s, 'wire do_exec  = instr_valid & legal;', 'wire do_exec  = instr_valid & legal & ready;')
    s = sub1(s, 'ex_illegal <= instr_valid & ~legal;', 'ex_illegal <= instr_valid & ~legal & ready;')
    s = sub1(s, '    reg          wb_valid; ', '    reg          e2_valid, e2_illegal;      // second half of the ALU\n    reg [3:0]    e2_rd;\n    reg          wb_valid; ')
    s = sub1(s, '    // ================= Stage 1 -> stage 2', '''    assign ready = ~(ex_valid & (((ex_rd == ra1) & (ra1 != 0)) | ((ex_rd == ra2) & (ra2 != 0) & is_op)));

    // ================= Stage 1 -> stage 2''')
    s = s.replace('fw_a      <= ex_valid & (ex_rd == ra1)', 'fw_a      <= e2_valid & (e2_rd == ra1)').replace('fw_b      <= ex_valid & (ex_rd == ra2)', 'fw_b      <= e2_valid & (e2_rd == ra2)')
    s = between(s, '    // ================= ALU =', '    // ================= Outputs', '''    // ================= ALU part 1: 16-bit adds, coarse shift, logic =================
    wire [31:0] y_b = x_b ^ {32{x_sub}};
    wire [15:0] lo, hi0, hi1; wire c_lo, c0, c1;
    add16 u_lo (.a(x_a[15:0]),  .b(y_b[15:0]),  .cin(x_sub), .sum(lo),  .cout(c_lo));
    add16 u_h0 (.a(x_a[31:16]), .b(y_b[31:16]), .cin(1'b0),  .sum(hi0), .cout(c0));
    add16 u_h1 (.a(x_a[31:16]), .b(y_b[31:16]), .cin(1'b1),  .sum(hi1), .cout(c1));
    wire        sg  = x_sra & x_a[31];
    wire [31:0] sl1 = x_a << {x_b[4:2], 2'b0};
    wire signed [32:0] sr1 = $signed({sg, x_a}) >>> {x_b[4:2], 2'b0};
    wire [31:0] logic_o = (x_f3 == 3'b100) ? (x_a ^ x_b) : (x_f3 == 3'b110) ? (x_a | x_b) : (x_a & x_b);
    reg [15:0] m_lo, m_h0, m_h1; reg m_c, m_c0, m_c1, m_sg, m_sa, m_sb;
    reg [31:0] m_t; reg [1:0] m_sh;                 // m_t: half-shifted value or logic result
    reg m_add, m_sll, m_srx, m_log, m_slt, m_sltu;
    wire gclk_e2;
    sky130_fd_sc_hd__dlclkp_4 u_icg_e2 (.CLK(clk), .GATE(ex_valid), .GCLK(gclk_e2));
    always @(posedge gclk_e2) begin
        m_lo <= lo; m_h0 <= hi0; m_h1 <= hi1; m_c <= c_lo; m_c0 <= c0; m_c1 <= c1; m_sg <= sg; m_sa <= x_a[31]; m_sb <= x_b[31];
        m_t <= (x_f3 == 3'b001) ? sl1 : (x_f3 == 3'b101) ? sr1[31:0] : logic_o; m_sh <= x_b[1:0]; e2_rd <= ex_rd;
        m_add <= x_f3 == 3'b000; m_sll <= x_f3 == 3'b001; m_srx <= x_f3 == 3'b101; m_log <= x_f3[2] & (x_f3 != 3'b101); m_slt <= x_f3 == 3'b010; m_sltu <= x_f3 == 3'b011;
    end
    always @(posedge clk or negedge rst_n)
        if (!rst_n) begin e2_valid <= 1'b0; e2_illegal <= 1'b0; end
        else        begin e2_valid <= ex_valid; e2_illegal <= ex_illegal; end

    // ================= ALU part 2: pick the upper half, fine shift, result select =================
    wire [31:0] add_out = {m_c ? m_h1 : m_h0, m_lo};
    wire lt_u = ~(m_c ? m_c1 : m_c0);
    wire lt_s = lt_u ^ (m_sa ^ m_sb);
    wire signed [32:0] sr2 = $signed({m_sg, m_t}) >>> m_sh;
    always @(*) alu_out = ({32{m_add}} & add_out) | ({32{m_sll}} & (m_t << m_sh)) | ({32{m_srx}} & sr2[31:0]) | ({32{m_log}} & m_t)
        | {31'd0, (m_slt & lt_s) | (m_sltu & lt_u)};

''')
    i = s.index('    // ================= Outputs'); t = s[i:]
    t = t.replace('ex_valid', 'e2_valid').replace('ex_illegal', 'e2_illegal').replace('ex_rd', 'e2_rd')
    s = s[:i] + t[:t.index('endmodule')] + 'endmodule\n\n'
    a = ADD.replace('add32', 'add16').replace('31:0', '15:0').replace('31:1', '15:1').replace('30:0', '14:0').replace('< 32', '< 16')
    a = between(a, '    // level 5', '    // g5[i]', '').replace('g5[14:0]', 'g4[14:0]').replace('g5[31]', 'g4[15]').replace('g5[i]', 'g4[i]').replace('5 levels', '4 levels')
    s = s.replace('core_p4', 'core_mp4'); import mapped; a = mapped.build('sk', 16)
    return s + a

def variant(s, v):                    # logically equal rewrites, used as repeats (as in the first study)
    random.seed(v)
    if v == 0: return s
    s = re.sub(r'(g(\d)\[i\2\] = )(g\d\[i\d\]) \| \((p\d\[i\d\]) & (g\d\[.*?\])\);', lambda m: m[0] if random.random() < .5 else f'{m[1]}({m[5]} & {m[4]}) | {m[3]};', s)
    for a, b in (('p0 = a ^ b;', 'p0 = b ^ a;'), ('x_a ^ x_b', 'x_b ^ x_a'), ('x_a | x_b', 'x_b | x_a'), ('x_a & x_b', 'x_b & x_a'), ('a[31:1] & b[31:1]', 'b[31:1] & a[31:1]'),
                 ('a[15:1] & b[15:1]', 'b[15:1] & a[15:1]'), ('(ex_valid & (ex_rd == ra1))', '((ra1 == ex_rd) & ex_valid)')):
        if random.random() < .5: s = s.replace(a, b)
    return s

NEW = dict(z1='sel badd slt late cmp', z2='sel badd slt late cmp wb', z3="sel badd slt late cmp wb shr4", z4="sel badd slt late cmp shr4", y1='sel badd slt late', y2='sel badd slt late wb', y3='sel badd slt late wb shr4', y4='sel badd slt late wb dup', x1='sel badd slt', x2='sel badd slt shr4', x3='sel badd slt dup', x4='sel badd slt wb', x5='sel badd slt fwd2', x6='sel badd slt shr4 wb', slt='slt', x7='sel slt wbx', x8='sel slt shr4 wbx',
           sel='sel', shr4='shr4', fwd2='fwd2', dup='dup', badd='badd', shrev='shrev', shmask='shmask', fx='fx', wb='wb', wbx='wbx',
           selbadd='sel badd', selr4='sel shr4', selfwd2='sel fwd2', selbaddr4='sel badd shr4', all4='sel badd shr4 dup fwd2', selwb='sel wb', selwbx='sel wbx', selbaddwb='sel badd wb', selr4wbx='sel shr4 wbx')
DESIGNS = {'mkz4': 'mapks sel badd slt late cmp shr4', 'mkz1': 'mapks sel badd slt late cmp', 'mkz2': 'mapks sel badd slt late cmp wb', "mkz3": "mapks sel badd slt late cmp wb shr4", 'mky2': 'mapks sel badd slt late wb', 'mkx1': 'mapks sel badd slt', 'mkx4': 'mapks sel badd slt wb', 'm': 'map', 'mk': 'mapks', 'mkselbadd': 'mapks sel badd', **{'m' + n: 'map ' + o for n, o in NEW.items()}}
if __name__ == '__main__':
    src = {n: build(n, o) for n, o in DESIGNS.items()}; src['mp1'] = S1.replace('core_p1', 'core_mp1').replace(ADD, MAP['sk']); src['mp4'] = p4()
    for n, s in src.items():
        for v in range(3): open(f'rtl_v/{n}_v{v}.v', 'w').write(variant(s, v))
    print(len(src), 'designs')
