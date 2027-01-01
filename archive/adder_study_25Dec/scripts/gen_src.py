"""Writes one Verilog file per shortlisted design into ../rtl.
Design name: dse_<adder>_s<stages>_<gating>_r<registers>"""
import pathlib

NAMES = """sk_s3_icg_r16 sk_s3_iso_r16 ks_s3_plain_r16 sk_s3_plain_r16 hc_s3_plain_r16
ks_s2_icg_r16 sk_s2_icg_r16 ks_s3_icg_r16 hc_s3_icg_r16 ripple_s1_icg_r16 bk_s1_icg_r16
sk_s1_icg_r16 bk_s3_icg_r32""".split()

# ---------------------------------------------------------------- adders
HEAD = """// {title}
module add32 (
    input  wire [31:0] a,
    input  wire [31:0] b,
    input  wire        cin,
    output wire [31:0] sum,
    output wire        cout
);
    wire [31:0] g0 = {{a[31:1] & b[31:1], (a[0] & b[0]) | ((a[0] ^ b[0]) & cin)}};  // generate (cin folded into bit 0)
    wire [31:0] p0 = a ^ b;                                                     // propagate
"""
TAIL = """    // {g}[i] = carry out of bit i
    assign sum  = p0 ^ {{{g}[30:0], cin}};
    assign cout = {g}[31];
endmodule
"""

def level(n, dist, cond, src, why):
    """One prefix level: bit i merges with bit `src` when `cond` holds, else passes through."""
    return f"""
    // level {n}: {why}
    wire [31:0] g{n}, p{n};
    genvar i{n};
    generate for (i{n} = 0; i{n} < 32; i{n} = i{n} + 1) begin : l{n}
        if ({cond.format(i=f'i{n}', d=dist)}) begin : merge
            assign g{n}[i{n}] = g{n-1}[i{n}] | (p{n-1}[i{n}] & g{n-1}[{src.format(i=f'i{n}', d=dist)}]);
            assign p{n}[i{n}] = p{n-1}[i{n}] & p{n-1}[{src.format(i=f'i{n}', d=dist)}];
        end else begin : pass
            assign g{n}[i{n}] = g{n-1}[i{n}];
            assign p{n}[i{n}] = p{n-1}[i{n}];
        end
    end endgenerate
"""

def adder(kind):
    if kind == "ripple":
        return """// Ripple-carry adder: each bit waits for the carry from the bit below (32 steps, smallest).
module add32 (
    input  wire [31:0] a,
    input  wire [31:0] b,
    input  wire        cin,
    output wire [31:0] sum,
    output wire        cout
);
    wire [32:0] c;
    assign c[0] = cin;
    genvar i;
    generate for (i = 0; i < 32; i = i + 1) begin : fa
        assign sum[i] = a[i] ^ b[i] ^ c[i];
        assign c[i+1] = (a[i] & b[i]) | (c[i] & (a[i] ^ b[i]));
    end endgenerate
    assign cout = c[32];
endmodule
"""
    lv = []
    if kind == "ks":
        title = "Kogge-Stone: every bit merges at every level. 5 levels, low fan-out, many wires."
        for d in (1, 2, 4, 8, 16):
            lv.append((d, "{i} >= {d}", "{i} - {d}", f"combine with the bit {d} below"))
    elif kind == "sk":
        title = "Sklansky: 5 levels, fewer cells than Kogge-Stone, but some bits drive many others."
        for d in (1, 2, 4, 8, 16):
            lv.append((d, "({i} & {d}) != 0", "({i} / {d}) * {d} - 1", f"upper half of each {2*d}-bit block reads the top of the lower half"))
    elif kind == "bk":
        title = "Brent-Kung: a tree up, then a tree down. Fewest merge cells, 9 levels."
        for d in (1, 2, 4, 8, 16):
            lv.append((d, "({i} % (2*{d})) == 2*{d} - 1", "{i} - {d}", f"tree up, block size {2*d}"))
        for d in (8, 4, 2, 1):
            lv.append((d, "({i} % (2*{d})) == {d} - 1 && {i} >= 2*{d}", "{i} - {d}", f"tree down, distance {d}"))
    elif kind == "hc":
        title = "Han-Carlson: Kogge-Stone on the odd bits only, then one last level for the even bits."
        lv.append((1, "({i} % 2) == 1", "{i} - 1", "odd bits pair with the bit below"))
        for d in (2, 4, 8, 16):
            lv.append((d, "({i} % 2) == 1 && {i} >= {d}", "{i} - {d}", f"odd bits only, distance {d}"))
        lv.append((1, "({i} % 2) == 0 && {i} >= 2", "{i} - 1", "even bits pick up the carry from the odd bit below"))
    body = "".join(level(n, d, c, s, w) for n, (d, c, s, w) in enumerate(lv, 1))
    return HEAD.format(title=title) + body + TAIL.format(g=f"g{len(lv)}")

# ---------------------------------------------------------------- core
def core(name):
    _, add, st, gate, r = name.split("_")
    stages, regs = int(st[1]), int(r[1:])
    aw = 4 if regs == 16 else 5
    icg = gate == "icg"
    words = {1: "single cycle", 2: "2 stages (read | ALU + write)", 3: "3 stages (read | ALU | write-back)"}
    gw = {"plain": "no gating (enables only)", "iso": "operand isolation", "icg": "clock-gate cells + operand isolation"}
    v = [f"""// {name}: adder = {add}, {words[stages]}, {gw[gate]}, {regs} registers
// Rebuilt from design G. Runs the RV32I register-register and register-immediate ALU instructions.
module {name} (
    input  wire        clk,
    input  wire        rst_n,
    input  wire        instr_valid,
    input  wire [31:0] instr,
    output reg  [31:0] result,
    output reg         result_valid,
    output reg         illegal
);
    // ================= Decode =================
    wire [6:0]  opcode = instr[6:0];
    wire [4:0]  rd     = instr[11:7];
    wire [2:0]  funct3 = instr[14:12];
    wire [4:0]  rs1    = instr[19:15];
    wire [4:0]  rs2    = instr[24:20];
    wire [6:0]  funct7 = instr[31:25];
    wire [31:0] imm_i  = {{{{20{{instr[31]}}}}, instr[31:20]}};

    wire is_op    = (opcode == 7'b0110011);
    wire is_opimm = (opcode == 7'b0010011);
    wire f7_zero  = (funct7 == 7'b0000000);
    wire f7_alt   = (funct7 == 7'b0100000);
    wire op_ok    = is_op & (f7_zero | (f7_alt & ((funct3 == 3'b000) | (funct3 == 3'b101))));
    wire opimm_ok = is_opimm & ((funct3 == 3'b001) ? f7_zero :
                                (funct3 == 3'b101) ? (f7_zero | f7_alt) : 1'b1);
"""]
    v.append("    wire regs_ok  = (rd < 16) & (rs1 < 16) & (~is_op | (rs2 < 16));\n" if regs == 16
             else "    wire regs_ok  = 1'b1;                       // all 32 register numbers exist\n")
    v.append("""    wire legal    = (op_ok | opimm_ok) & regs_ok;
    wire do_exec  = instr_valid & legal;
    wire d_sub    = (is_op & instr[30] & (funct3 == 3'b000)) | (funct3 == 3'b010) | (funct3 == 3'b011);
""")
    v.append("    reg  [31:0] alu_out;\n")
    # write port
    if stages == 1:
        we, wa, wd = "do_exec", f"rd[{aw-1}:0]", "alu_out"
    elif stages == 2:
        we, wa, wd = "ex_valid", "ex_rd", "alu_out"
    else:
        we, wa, wd = "wb_valid", "wb_rd", "result"
    if stages > 1:
        v.append(f"""
    // ================= Pipeline registers =================
    reg          ex_valid, ex_illegal;
    reg [31:0]   ex_a, ex_b;
    reg [2:0]    ex_funct3;
    reg          ex_sub, ex_sra;
    reg [{aw-1}:0]    ex_rd;
""")
    if stages == 3:
        v.append(f"    reg          wb_valid;                  // write-back stage: value is in 'result'\n    reg [{aw-1}:0]    wb_rd;\n")
    v.append(f"""
    // ================= Register file ({regs} x 32, x0 = 0) =================
    wire [32*{regs}-1:0] rf;
    assign rf[31:0] = 32'd0;
    genvar k;
    generate for (k = 1; k < {regs}; k = k + 1) begin : g_reg
        reg [31:0] mem;
""")
    if icg:
        v.append(f"""        wire gclk;                              // this register is clocked only when written
        sky130_fd_sc_hd__dlclkp_4 u_icg (.CLK(clk), .GATE({we} & ({wa} == k)), .GCLK(gclk));
        always @(posedge gclk) mem <= {wd};
""")
    else:
        v.append(f"        always @(posedge clk) if ({we} & ({wa} == k)) mem <= {wd};\n")
    v.append("        assign rf[32*k +: 32] = mem;\n    end endgenerate\n")
    # read
    v.append(f"""
    // ================= Register read =================
    wire [{aw-1}:0] ra1 = rs1[{aw-1}:0];
    wire [{aw-1}:0] ra2 = rs2[{aw-1}:0];
""")
    def read(n):
        s = f"(ra{n} == 0) ? 32'd0 :\n"
        if stages >= 2:
            s += f"                          (ex_valid & (ex_rd == ra{n})) ? alu_out :   // forward from ALU stage\n"
        if stages == 3:
            s += f"                          (wb_valid & (wb_rd == ra{n})) ? result  :   // forward from write-back\n"
        return s + f"                          rf[32*ra{n} +: 32]"
    v.append(f"    wire [31:0] rs1_val = {read(1)};\n    wire [31:0] rs2_val = {read(2)};\n")
    v.append("    wire [31:0] op_b    = is_opimm ? imm_i : rs2_val;\n")
    if stages == 1:
        v.append("""
    // operand isolation: ALU inputs stay at zero when there is nothing to do
    wire [31:0] x_a  = rs1_val & {32{do_exec}};
    wire [31:0] x_b  = op_b    & {32{do_exec}};
    wire [2:0]  x_f3 = funct3;
    wire        x_sub = d_sub, x_sra = instr[30];
""")
    else:
        v.append("""
    // ================= Stage 1 -> stage 2 =================
    always @(posedge clk or negedge rst_n)
        if (!rst_n) begin ex_valid <= 1'b0; ex_illegal <= 1'b0; end
        else        begin ex_valid <= do_exec; ex_illegal <= instr_valid & ~legal; end
""")
        body = """
        ex_a      <= rs1_val;
        ex_b      <= op_b;
        ex_funct3 <= funct3;
        ex_sub    <= d_sub;
        ex_sra    <= instr[30];
        ex_rd     <= rd[%d:0];
    end
""" % (aw - 1)
        if icg:
            v.append("""    wire gclk_ex;                               // operand registers load only for real instructions
    sky130_fd_sc_hd__dlclkp_4 u_icg_ex (.CLK(clk), .GATE(do_exec), .GCLK(gclk_ex));
    always @(posedge gclk_ex) begin""" + body)
        elif gate == "iso":
            v.append("    always @(posedge clk) if (do_exec) begin    // operand isolation: hold on bubbles" + body)
        else:
            v.append("    always @(posedge clk) begin                 // loads every cycle" + body)
        v.append("""    wire [31:0] x_a  = ex_a, x_b = ex_b;
    wire [2:0]  x_f3 = ex_funct3;
    wire        x_sub = ex_sub, x_sra = ex_sra;
""")
    v.append("""
    // ================= ALU =================
    wire [4:0]         shamt   = x_b[4:0];
    wire signed [31:0] sra_res = $signed(x_a) >>> shamt;
    wire [31:0] add_out;
    wire        add_cout;
    add32 u_add (.a(x_a), .b(x_sub ? ~x_b : x_b), .cin(x_sub), .sum(add_out), .cout(add_cout));
    wire lt_u = ~add_cout;                                           // a < b unsigned
    wire lt_s = (x_a[31] ^ x_b[31]) ? x_a[31] : add_out[31];         // a < b signed

    always @(*) begin
        case (x_f3)
            3'b000:  alu_out = add_out;
            3'b001:  alu_out = x_a << shamt;
            3'b010:  alu_out = {31'd0, lt_s};
            3'b011:  alu_out = {31'd0, lt_u};
            3'b100:  alu_out = x_a ^ x_b;
            3'b101:  alu_out = x_sra ? sra_res : (x_a >> shamt);
            3'b110:  alu_out = x_a | x_b;
            default: alu_out = x_a & x_b;
        endcase
    end

    // ================= Outputs =================
""")
    ov = "do_exec" if stages == 1 else "ex_valid"
    if icg:
        v.append(f"""    wire gclk_res;
    sky130_fd_sc_hd__dlclkp_4 u_icg_res (.CLK(clk), .GATE({ov}), .GCLK(gclk_res));
    always @(posedge gclk_res) result <= alu_out;
""")
    else:
        v.append(f"    always @(posedge clk) if ({ov}) result <= alu_out;\n")
    il = "instr_valid & ~legal" if stages == 1 else "ex_illegal"
    wbr = "wb_valid <= 1'b0; " if stages == 3 else ""
    wbs = "wb_valid <= ex_valid; " if stages == 3 else ""
    v.append(f"""    always @(posedge clk or negedge rst_n)
        if (!rst_n) begin {wbr}result_valid <= 1'b0; illegal <= 1'b0; end
        else        begin {wbs}result_valid <= {ov}; illegal <= {il}; end
""")
    if stages == 3:
        v.append("    always @(posedge clk) if (ex_valid) wb_rd <= ex_rd;\n")
    v.append("endmodule\n\n" + adder(add))
    return "".join(v)

root = pathlib.Path(__file__).resolve().parent.parent
for n in NAMES:
    (root / "rtl" / f"dse_{n}.v").write_text(core("dse_" + n))
print(len(NAMES), "designs written")
