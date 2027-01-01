// core_mp4: 4 stages (read | ALU part 1 | ALU part 2 | write back); needs one wait cycle for back-to-back dependencies
module core_mp4 (
    input  wire        clk,
    input  wire        rst_n,
    input  wire        instr_valid,
    input  wire [31:0] instr,
    output reg  [31:0] result,
    output reg         result_valid,
    output reg         illegal,
    output wire        ready            // 0 = hold instr for one more cycle
);
    // ================= Decode =================
    wire [6:0]  opcode = instr[6:0];
    wire [4:0]  rd     = instr[11:7];
    wire [2:0]  funct3 = instr[14:12];
    wire [4:0]  rs1    = instr[19:15];
    wire [4:0]  rs2    = instr[24:20];
    wire [6:0]  funct7 = instr[31:25];
    wire [31:0] imm_i  = {{20{instr[31]}}, instr[31:20]};

    wire is_op    = (opcode == 7'b0110011);
    wire is_opimm = (opcode == 7'b0010011);
    wire f7_zero  = (funct7 == 7'b0000000);
    wire f7_alt   = (funct7 == 7'b0100000);
    wire op_ok    = is_op & (f7_zero | (f7_alt & ((funct3 == 3'b000) | (funct3 == 3'b101))));
    wire opimm_ok = is_opimm & ((funct3 == 3'b001) ? f7_zero :
                                (funct3 == 3'b101) ? (f7_zero | f7_alt) : 1'b1);
    wire regs_ok  = (rd < 16) & (rs1 < 16) & (~is_op | (rs2 < 16));
    wire legal    = (op_ok | opimm_ok) & regs_ok;
    wire do_exec  = instr_valid & legal & ready;
    wire d_sub    = (is_op & instr[30] & (funct3 == 3'b000)) | (funct3 == 3'b010) | (funct3 == 3'b011);
    reg  [31:0] alu_out;

    // ================= Pipeline registers =================
    reg          ex_valid, ex_illegal;
    reg [31:0]   ex_a, ex_b;
    reg [2:0]    ex_funct3;
    reg          ex_sub, ex_sra;
    reg          fw_a, fw_b;                // this operand is the previous result: take it from 'result'
    reg [3:0]    ex_rd;
    reg          e2_valid, e2_illegal;      // second half of the ALU
    reg [3:0]    e2_rd;
    reg          wb_valid;                  // write-back stage: value is in 'result'
    reg [3:0]    wb_rd;

    // ================= Register file (16 x 32, x0 = 0) =================
    wire [32*16-1:0] rf;
    assign rf[31:0] = 32'd0;
    genvar k;
    generate for (k = 1; k < 16; k = k + 1) begin : g_reg
        reg [31:0] mem;
        wire gclk;                              // this register is clocked only when written
        sky130_fd_sc_hd__dlclkp_4 u_icg (.CLK(clk), .GATE(wb_valid & (wb_rd == k)), .GCLK(gclk));
        always @(posedge gclk) mem <= result;
        assign rf[32*k +: 32] = mem;
    end endgenerate

    // ================= Register read =================
    wire [3:0] ra1 = rs1[3:0];
    wire [3:0] ra2 = rs2[3:0];
    wire [31:0] rs1_val = (ra1 == 0) ? 32'd0 :
                          (wb_valid & (wb_rd == ra1)) ? result  :   // forward from write-back
                          rf[32*ra1 +: 32];
    wire [31:0] rs2_val = (ra2 == 0) ? 32'd0 :
                          (wb_valid & (wb_rd == ra2)) ? result  :   // forward from write-back
                          rf[32*ra2 +: 32];
    wire [31:0] op_b    = is_opimm ? imm_i : rs2_val;

    assign ready = ~(ex_valid & (((ex_rd == ra1) & (ra1 != 0)) | ((ex_rd == ra2) & (ra2 != 0) & is_op)));

    // ================= Stage 1 -> stage 2 =================
    always @(posedge clk or negedge rst_n)
        if (!rst_n) begin ex_valid <= 1'b0; ex_illegal <= 1'b0; end
        else        begin ex_valid <= do_exec; ex_illegal <= instr_valid & ~legal & ready; end
    wire gclk_ex;                               // operand registers load only for real instructions
    sky130_fd_sc_hd__dlclkp_4 u_icg_ex (.CLK(clk), .GATE(do_exec), .GCLK(gclk_ex));
    always @(posedge gclk_ex) begin
        ex_a      <= rs1_val;
        ex_b      <= op_b;
        fw_a      <= e2_valid & (e2_rd == ra1) & (ra1 != 0);
        fw_b      <= e2_valid & (e2_rd == ra2) & (ra2 != 0) & ~is_opimm;
        ex_funct3 <= funct3;
        ex_sub    <= d_sub;
        ex_sra    <= instr[30];
        ex_rd     <= rd[3:0];
    end
    wire [31:0] x_a  = fw_a ? result : ex_a, x_b = fw_b ? result : ex_b;
    wire [2:0]  x_f3 = ex_funct3;
    wire        x_sub = ex_sub, x_sra = ex_sra;

    // ================= ALU part 1: 16-bit adds, coarse shift, logic =================
    wire [31:0] y_b = x_b ^ {32{x_sub}};
    wire [15:0] lo, hi0, hi1; wire c_lo, c0, c1;
    add16 u_lo (.a(x_a[15:0]),  .b(y_b[15:0]),  .cin(x_sub), .sum(lo),  .cout(c_lo));
    add16 u_h0 (.a(x_a[31:16]), .b(y_b[31:16]), .cin(1'b0),  .sum(hi0), .cout(c0));
    add16 u_h1 (.a(x_a[31:16]), .b(y_b[31:16]), .cin(1'b1),  .sum(hi1), .cout(c1));
    wire        sg  = x_sra & x_a[31];
    wire [31:0] sl1 = x_a << {x_b[4:2], 2'b0};
    wire signed [32:0] sr1 = $signed({sg, x_a}) >>> {x_b[4:2], 2'b0};
    wire [31:0] logic_o = (x_f3 == 3'b100) ? (x_a ^ x_b) : (x_f3 == 3'b110) ? (x_b | x_a) : (x_b & x_a);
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

    // ================= Outputs =================
    wire gclk_res;
    sky130_fd_sc_hd__dlclkp_4 u_icg_res (.CLK(clk), .GATE(e2_valid), .GCLK(gclk_res));
    always @(posedge gclk_res) result <= alu_out;
    always @(posedge clk or negedge rst_n)
        if (!rst_n) begin wb_valid <= 1'b0; result_valid <= 1'b0; illegal <= 1'b0; end
        else        begin wb_valid <= e2_valid; result_valid <= e2_valid; illegal <= e2_illegal; end
    always @(posedge clk) if (e2_valid) wb_rd <= e2_rd;
endmodule

module add16 (input wire [15:0] a, input wire [15:0] b, input wire cin, output wire [15:0] sum, output wire cout);
    wire n1;
    sky130_fd_sc_hd__xor2_1 u1 (.A(a[0]), .B(b[0]), .X(n1));
    wire n2;
    sky130_fd_sc_hd__xor2_1 u3 (.A(a[1]), .B(b[1]), .X(n2));
    wire n3;
    sky130_fd_sc_hd__xor2_1 u5 (.A(a[2]), .B(b[2]), .X(n3));
    wire n4;
    sky130_fd_sc_hd__xor2_1 u7 (.A(a[3]), .B(b[3]), .X(n4));
    wire n5;
    sky130_fd_sc_hd__xor2_1 u9 (.A(a[4]), .B(b[4]), .X(n5));
    wire n6;
    sky130_fd_sc_hd__xor2_1 u11 (.A(a[5]), .B(b[5]), .X(n6));
    wire n7;
    sky130_fd_sc_hd__xor2_1 u13 (.A(a[6]), .B(b[6]), .X(n7));
    wire n8;
    sky130_fd_sc_hd__xor2_1 u15 (.A(a[7]), .B(b[7]), .X(n8));
    wire n9;
    sky130_fd_sc_hd__xor2_1 u17 (.A(a[8]), .B(b[8]), .X(n9));
    wire n10;
    sky130_fd_sc_hd__xor2_1 u19 (.A(a[9]), .B(b[9]), .X(n10));
    wire n11;
    sky130_fd_sc_hd__xor2_1 u21 (.A(a[10]), .B(b[10]), .X(n11));
    wire n12;
    sky130_fd_sc_hd__xor2_1 u23 (.A(a[11]), .B(b[11]), .X(n12));
    wire n13;
    sky130_fd_sc_hd__xor2_1 u25 (.A(a[12]), .B(b[12]), .X(n13));
    wire n14;
    sky130_fd_sc_hd__xor2_1 u27 (.A(a[13]), .B(b[13]), .X(n14));
    wire n15;
    sky130_fd_sc_hd__xor2_1 u29 (.A(a[14]), .B(b[14]), .X(n15));
    wire n16;
    sky130_fd_sc_hd__xor2_1 u31 (.A(a[15]), .B(b[15]), .X(n16));
    wire n17;
    sky130_fd_sc_hd__nand2_1 u33 (.A(a[0]), .B(b[0]), .Y(n17));
    wire n18;
    sky130_fd_sc_hd__nand2_1 u35 (.A(a[1]), .B(b[1]), .Y(n18));
    wire n19;
    sky130_fd_sc_hd__nand2_1 u37 (.A(a[2]), .B(b[2]), .Y(n19));
    wire n20;
    sky130_fd_sc_hd__nand2_1 u39 (.A(a[3]), .B(b[3]), .Y(n20));
    wire n21;
    sky130_fd_sc_hd__nand2_1 u41 (.A(a[4]), .B(b[4]), .Y(n21));
    wire n22;
    sky130_fd_sc_hd__nand2_1 u43 (.A(a[5]), .B(b[5]), .Y(n22));
    wire n23;
    sky130_fd_sc_hd__nand2_1 u45 (.A(a[6]), .B(b[6]), .Y(n23));
    wire n24;
    sky130_fd_sc_hd__nand2_1 u47 (.A(a[7]), .B(b[7]), .Y(n24));
    wire n25;
    sky130_fd_sc_hd__nand2_1 u49 (.A(a[8]), .B(b[8]), .Y(n25));
    wire n26;
    sky130_fd_sc_hd__nand2_1 u51 (.A(a[9]), .B(b[9]), .Y(n26));
    wire n27;
    sky130_fd_sc_hd__nand2_1 u53 (.A(a[10]), .B(b[10]), .Y(n27));
    wire n28;
    sky130_fd_sc_hd__nand2_1 u55 (.A(a[11]), .B(b[11]), .Y(n28));
    wire n29;
    sky130_fd_sc_hd__nand2_1 u57 (.A(a[12]), .B(b[12]), .Y(n29));
    wire n30;
    sky130_fd_sc_hd__nand2_1 u59 (.A(a[13]), .B(b[13]), .Y(n30));
    wire n31;
    sky130_fd_sc_hd__nand2_1 u61 (.A(a[14]), .B(b[14]), .Y(n31));
    wire n32;
    sky130_fd_sc_hd__nand2_1 u63 (.A(a[15]), .B(b[15]), .Y(n32));
    wire n33;
    sky130_fd_sc_hd__maj3_1 u65 (.A(a[0]), .B(b[0]), .C(cin), .X(n33));
    wire n34;
    sky130_fd_sc_hd__nor2_1 u67 (.A(a[0]), .B(b[0]), .Y(n34));
    wire n35;
    sky130_fd_sc_hd__nor2_1 u69 (.A(a[1]), .B(b[1]), .Y(n35));
    wire n36;
    sky130_fd_sc_hd__nor2_1 u71 (.A(a[2]), .B(b[2]), .Y(n36));
    wire n37;
    sky130_fd_sc_hd__nor2_1 u73 (.A(a[3]), .B(b[3]), .Y(n37));
    wire n38;
    sky130_fd_sc_hd__nor2_1 u75 (.A(a[4]), .B(b[4]), .Y(n38));
    wire n39;
    sky130_fd_sc_hd__nor2_1 u77 (.A(a[5]), .B(b[5]), .Y(n39));
    wire n40;
    sky130_fd_sc_hd__nor2_1 u79 (.A(a[6]), .B(b[6]), .Y(n40));
    wire n41;
    sky130_fd_sc_hd__nor2_1 u81 (.A(a[7]), .B(b[7]), .Y(n41));
    wire n42;
    sky130_fd_sc_hd__nor2_1 u83 (.A(a[8]), .B(b[8]), .Y(n42));
    wire n43;
    sky130_fd_sc_hd__nor2_1 u85 (.A(a[9]), .B(b[9]), .Y(n43));
    wire n44;
    sky130_fd_sc_hd__nor2_1 u87 (.A(a[10]), .B(b[10]), .Y(n44));
    wire n45;
    sky130_fd_sc_hd__nor2_1 u89 (.A(a[11]), .B(b[11]), .Y(n45));
    wire n46;
    sky130_fd_sc_hd__nor2_1 u91 (.A(a[12]), .B(b[12]), .Y(n46));
    wire n47;
    sky130_fd_sc_hd__nor2_1 u93 (.A(a[13]), .B(b[13]), .Y(n47));
    wire n48;
    sky130_fd_sc_hd__nor2_1 u95 (.A(a[14]), .B(b[14]), .Y(n48));
    wire n49;
    sky130_fd_sc_hd__nor2_1 u97 (.A(a[15]), .B(b[15]), .Y(n49));
    wire n50;
    sky130_fd_sc_hd__inv_2 u99 (.A(n33), .Y(n50));
    wire n51;
    sky130_fd_sc_hd__o21ai_1 u101 (.A1(n35), .A2(n50), .B1(n18), .Y(n51));
    wire n52;
    sky130_fd_sc_hd__o21ai_1 u103 (.A1(n37), .A2(n19), .B1(n20), .Y(n52));
    wire n53;
    sky130_fd_sc_hd__nor2_1 u105 (.A(n37), .B(n36), .Y(n53));
    wire n54;
    sky130_fd_sc_hd__o21ai_1 u107 (.A1(n39), .A2(n21), .B1(n22), .Y(n54));
    wire n55;
    sky130_fd_sc_hd__nor2_1 u109 (.A(n39), .B(n38), .Y(n55));
    wire n56;
    sky130_fd_sc_hd__o21ai_1 u111 (.A1(n41), .A2(n23), .B1(n24), .Y(n56));
    wire n57;
    sky130_fd_sc_hd__nor2_1 u113 (.A(n41), .B(n40), .Y(n57));
    wire n58;
    sky130_fd_sc_hd__o21ai_1 u115 (.A1(n43), .A2(n25), .B1(n26), .Y(n58));
    wire n59;
    sky130_fd_sc_hd__nor2_1 u117 (.A(n43), .B(n42), .Y(n59));
    wire n60;
    sky130_fd_sc_hd__o21ai_1 u119 (.A1(n45), .A2(n27), .B1(n28), .Y(n60));
    wire n61;
    sky130_fd_sc_hd__nor2_1 u121 (.A(n45), .B(n44), .Y(n61));
    wire n62;
    sky130_fd_sc_hd__o21ai_1 u123 (.A1(n47), .A2(n29), .B1(n30), .Y(n62));
    wire n63;
    sky130_fd_sc_hd__nor2_1 u125 (.A(n47), .B(n46), .Y(n63));
    wire n64;
    sky130_fd_sc_hd__o21ai_1 u127 (.A1(n49), .A2(n31), .B1(n32), .Y(n64));
    wire n65;
    sky130_fd_sc_hd__nor2_1 u129 (.A(n49), .B(n48), .Y(n65));
    wire n66;
    sky130_fd_sc_hd__inv_2 u131 (.A(n51), .Y(n66));
    wire n67;
    sky130_fd_sc_hd__o21ai_1 u133 (.A1(n36), .A2(n66), .B1(n19), .Y(n67));
    wire n68;
    sky130_fd_sc_hd__a21oi_1 u135 (.A1(n53), .A2(n51), .B1(n52), .Y(n68));
    wire n69;
    sky130_fd_sc_hd__inv_2 u137 (.A(n54), .Y(n69));
    wire n70;
    sky130_fd_sc_hd__o21ai_1 u139 (.A1(n40), .A2(n69), .B1(n23), .Y(n70));
    wire n71;
    sky130_fd_sc_hd__inv_2 u141 (.A(n55), .Y(n71));
    wire n72;
    sky130_fd_sc_hd__nor2_1 u143 (.A(n40), .B(n71), .Y(n72));
    wire n73;
    sky130_fd_sc_hd__a21oi_1 u145 (.A1(n57), .A2(n54), .B1(n56), .Y(n73));
    wire n74;
    sky130_fd_sc_hd__nand2_1 u147 (.A(n57), .B(n55), .Y(n74));
    wire n75;
    sky130_fd_sc_hd__inv_2 u149 (.A(n58), .Y(n75));
    wire n76;
    sky130_fd_sc_hd__o21ai_1 u151 (.A1(n44), .A2(n75), .B1(n27), .Y(n76));
    wire n77;
    sky130_fd_sc_hd__inv_2 u153 (.A(n59), .Y(n77));
    wire n78;
    sky130_fd_sc_hd__nor2_1 u155 (.A(n44), .B(n77), .Y(n78));
    wire n79;
    sky130_fd_sc_hd__a21oi_1 u157 (.A1(n61), .A2(n58), .B1(n60), .Y(n79));
    wire n80;
    sky130_fd_sc_hd__nand2_1 u159 (.A(n61), .B(n59), .Y(n80));
    wire n81;
    sky130_fd_sc_hd__inv_2 u161 (.A(n62), .Y(n81));
    wire n82;
    sky130_fd_sc_hd__o21ai_1 u163 (.A1(n48), .A2(n81), .B1(n31), .Y(n82));
    wire n83;
    sky130_fd_sc_hd__inv_2 u165 (.A(n63), .Y(n83));
    wire n84;
    sky130_fd_sc_hd__nor2_1 u167 (.A(n48), .B(n83), .Y(n84));
    wire n85;
    sky130_fd_sc_hd__a21oi_1 u169 (.A1(n65), .A2(n62), .B1(n64), .Y(n85));
    wire n86;
    sky130_fd_sc_hd__nand2_1 u171 (.A(n65), .B(n63), .Y(n86));
    wire n87;
    sky130_fd_sc_hd__o21ai_1 u173 (.A1(n38), .A2(n68), .B1(n21), .Y(n87));
    wire n88;
    sky130_fd_sc_hd__inv_2 u175 (.A(n68), .Y(n88));
    wire n89;
    sky130_fd_sc_hd__a21oi_1 u177 (.A1(n55), .A2(n88), .B1(n54), .Y(n89));
    wire n90;
    sky130_fd_sc_hd__a21oi_1 u179 (.A1(n72), .A2(n88), .B1(n70), .Y(n90));
    wire n91;
    sky130_fd_sc_hd__o21ai_1 u181 (.A1(n74), .A2(n68), .B1(n73), .Y(n91));
    wire n92;
    sky130_fd_sc_hd__o21ai_1 u183 (.A1(n46), .A2(n79), .B1(n29), .Y(n92));
    wire n93;
    sky130_fd_sc_hd__nor2_1 u185 (.A(n46), .B(n80), .Y(n93));
    wire n94;
    sky130_fd_sc_hd__inv_2 u187 (.A(n79), .Y(n94));
    wire n95;
    sky130_fd_sc_hd__a21oi_1 u189 (.A1(n63), .A2(n94), .B1(n62), .Y(n95));
    wire n96;
    sky130_fd_sc_hd__inv_2 u191 (.A(n80), .Y(n96));
    wire n97;
    sky130_fd_sc_hd__nand2_1 u193 (.A(n63), .B(n96), .Y(n97));
    wire n98;
    sky130_fd_sc_hd__a21oi_1 u195 (.A1(n84), .A2(n94), .B1(n82), .Y(n98));
    wire n99;
    sky130_fd_sc_hd__nand2_1 u197 (.A(n84), .B(n96), .Y(n99));
    wire n100;
    sky130_fd_sc_hd__o21ai_1 u199 (.A1(n86), .A2(n79), .B1(n85), .Y(n100));
    wire n101;
    sky130_fd_sc_hd__nor2_1 u201 (.A(n86), .B(n80), .Y(n101));
    wire n102;
    sky130_fd_sc_hd__inv_2 u203 (.A(n91), .Y(n102));
    wire n103;
    sky130_fd_sc_hd__o21ai_1 u205 (.A1(n42), .A2(n102), .B1(n25), .Y(n103));
    wire n104;
    sky130_fd_sc_hd__a21oi_1 u207 (.A1(n59), .A2(n91), .B1(n58), .Y(n104));
    wire n105;
    sky130_fd_sc_hd__a21oi_1 u209 (.A1(n78), .A2(n91), .B1(n76), .Y(n105));
    wire n106;
    sky130_fd_sc_hd__o21ai_1 u211 (.A1(n80), .A2(n102), .B1(n79), .Y(n106));
    wire n107;
    sky130_fd_sc_hd__a21oi_1 u213 (.A1(n93), .A2(n91), .B1(n92), .Y(n107));
    wire n108;
    sky130_fd_sc_hd__o21ai_1 u215 (.A1(n97), .A2(n102), .B1(n95), .Y(n108));
    wire n109;
    sky130_fd_sc_hd__o21ai_1 u217 (.A1(n99), .A2(n102), .B1(n98), .Y(n109));
    wire n110;
    sky130_fd_sc_hd__a21oi_1 u219 (.A1(n101), .A2(n91), .B1(n100), .Y(n110));
    sky130_fd_sc_hd__xor2_1 u220 (.A(n1), .B(cin), .X(sum[0]));
    sky130_fd_sc_hd__xor2_1 u221 (.A(n2), .B(n33), .X(sum[1]));
    sky130_fd_sc_hd__xor2_1 u222 (.A(n3), .B(n51), .X(sum[2]));
    sky130_fd_sc_hd__xor2_1 u223 (.A(n4), .B(n67), .X(sum[3]));
    sky130_fd_sc_hd__xnor2_1 u224 (.A(n5), .B(n68), .Y(sum[4]));
    sky130_fd_sc_hd__xor2_1 u225 (.A(n6), .B(n87), .X(sum[5]));
    sky130_fd_sc_hd__xnor2_1 u226 (.A(n7), .B(n89), .Y(sum[6]));
    sky130_fd_sc_hd__xnor2_1 u227 (.A(n8), .B(n90), .Y(sum[7]));
    sky130_fd_sc_hd__xor2_1 u228 (.A(n9), .B(n91), .X(sum[8]));
    sky130_fd_sc_hd__xor2_1 u229 (.A(n10), .B(n103), .X(sum[9]));
    sky130_fd_sc_hd__xnor2_1 u230 (.A(n11), .B(n104), .Y(sum[10]));
    sky130_fd_sc_hd__xnor2_1 u231 (.A(n12), .B(n105), .Y(sum[11]));
    sky130_fd_sc_hd__xor2_1 u232 (.A(n13), .B(n106), .X(sum[12]));
    sky130_fd_sc_hd__xnor2_1 u233 (.A(n14), .B(n107), .Y(sum[13]));
    sky130_fd_sc_hd__xor2_1 u234 (.A(n15), .B(n108), .X(sum[14]));
    sky130_fd_sc_hd__xor2_1 u235 (.A(n16), .B(n109), .X(sum[15]));
    wire n111;
    sky130_fd_sc_hd__inv_2 u237 (.A(n110), .Y(n111));
    sky130_fd_sc_hd__buf_2 u238 (.A(n111), .X(cout));
endmodule
