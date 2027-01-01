// map_ripple_s2_icg_r16: adder = ripple, 2 stages (read | ALU + write), clock-gate cells + operand isolation, 16 registers
// Rebuilt from design G. Runs the RV32I register-register and register-immediate ALU instructions.
module map_ripple_s2_icg_r16 (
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
    wire do_exec  = instr_valid & legal;
    wire d_sub    = (is_op & instr[30] & (funct3 == 3'b000)) | (funct3 == 3'b010) | (funct3 == 3'b011);
    reg  [31:0] alu_out;

    // ================= Pipeline registers =================
    reg          ex_valid, ex_illegal;
    reg [31:0]   ex_a, ex_b;
    reg [2:0]    ex_funct3;
    reg          ex_sub, ex_sra;
    reg [3:0]    ex_rd;

    // ================= Register file (16 x 32, x0 = 0) =================
    wire [32*16-1:0] rf;
    assign rf[31:0] = 32'd0;
    genvar k;
    generate for (k = 1; k < 16; k = k + 1) begin : g_reg
        reg [31:0] mem;
        wire gclk;                              // this register is clocked only when written
        sky130_fd_sc_hd__dlclkp_4 u_icg (.CLK(clk), .GATE(ex_valid & (ex_rd == k)), .GCLK(gclk));
        always @(posedge gclk) mem <= alu_out;
        assign rf[32*k +: 32] = mem;
    end endgenerate

    // ================= Register read =================
    wire [3:0] ra1 = rs1[3:0];
    wire [3:0] ra2 = rs2[3:0];
    wire [31:0] rs1_val = (ra1 == 0) ? 32'd0 :
                          ((ra1 == ex_rd) & ex_valid) ? alu_out :   // forward from ALU stage
                          rf[32*ra1 +: 32];
    wire [31:0] rs2_val = (ra2 == 0) ? 32'd0 :
                          (ex_valid & (ex_rd == ra2)) ? alu_out :   // forward from ALU stage
                          rf[32*ra2 +: 32];
    wire [31:0] op_b    = is_opimm ? imm_i : rs2_val;

    // ================= Stage 1 -> stage 2 =================
    always @(posedge clk or negedge rst_n)
        if (!rst_n) begin ex_valid <= 1'b0; ex_illegal <= 1'b0; end
        else        begin ex_valid <= do_exec; ex_illegal <= instr_valid & ~legal; end
    wire gclk_ex;                               // operand registers load only for real instructions
    sky130_fd_sc_hd__dlclkp_4 u_icg_ex (.CLK(clk), .GATE(do_exec), .GCLK(gclk_ex));
    always @(posedge gclk_ex) begin
        ex_a      <= rs1_val;
        ex_b      <= op_b;
        ex_funct3 <= funct3;
        ex_sub    <= d_sub;
        ex_sra    <= instr[30];
        ex_rd     <= rd[3:0];
    end
    wire [31:0] x_a  = ex_a, x_b = ex_b;
    wire [2:0]  x_f3 = ex_funct3;
    wire        x_sub = ex_sub, x_sra = ex_sra;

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
            3'b011:  alu_out = {31'd0, lt_u};
            3'b000:  alu_out = add_out;
            3'b101:  alu_out = x_sra ? sra_res : (x_a >> shamt);
            3'b010:  alu_out = {31'd0, lt_s};
            3'b110:  alu_out = x_a | x_b;
            3'b001:  alu_out = x_a << shamt;
            3'b100:  alu_out = x_a ^ x_b;
            default: alu_out = x_b & x_a;
        endcase
    end

    // ================= Outputs =================
    wire gclk_res;
    sky130_fd_sc_hd__dlclkp_4 u_icg_res (.CLK(clk), .GATE(ex_valid), .GCLK(gclk_res));
    always @(posedge gclk_res) result <= alu_out;
    always @(posedge clk or negedge rst_n)
        if (!rst_n) begin result_valid <= 1'b0; illegal <= 1'b0; end
        else        begin result_valid <= ex_valid; illegal <= ex_illegal; end
endmodule

module add32 (input wire [31:0] a, input wire [31:0] b, input wire cin, output wire [31:0] sum, output wire cout);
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
    sky130_fd_sc_hd__xor2_1 u33 (.A(a[16]), .B(b[16]), .X(n17));
    wire n18;
    sky130_fd_sc_hd__xor2_1 u35 (.A(a[17]), .B(b[17]), .X(n18));
    wire n19;
    sky130_fd_sc_hd__xor2_1 u37 (.A(a[18]), .B(b[18]), .X(n19));
    wire n20;
    sky130_fd_sc_hd__xor2_1 u39 (.A(a[19]), .B(b[19]), .X(n20));
    wire n21;
    sky130_fd_sc_hd__xor2_1 u41 (.A(a[20]), .B(b[20]), .X(n21));
    wire n22;
    sky130_fd_sc_hd__xor2_1 u43 (.A(a[21]), .B(b[21]), .X(n22));
    wire n23;
    sky130_fd_sc_hd__xor2_1 u45 (.A(a[22]), .B(b[22]), .X(n23));
    wire n24;
    sky130_fd_sc_hd__xor2_1 u47 (.A(a[23]), .B(b[23]), .X(n24));
    wire n25;
    sky130_fd_sc_hd__xor2_1 u49 (.A(a[24]), .B(b[24]), .X(n25));
    wire n26;
    sky130_fd_sc_hd__xor2_1 u51 (.A(a[25]), .B(b[25]), .X(n26));
    wire n27;
    sky130_fd_sc_hd__xor2_1 u53 (.A(a[26]), .B(b[26]), .X(n27));
    wire n28;
    sky130_fd_sc_hd__xor2_1 u55 (.A(a[27]), .B(b[27]), .X(n28));
    wire n29;
    sky130_fd_sc_hd__xor2_1 u57 (.A(a[28]), .B(b[28]), .X(n29));
    wire n30;
    sky130_fd_sc_hd__xor2_1 u59 (.A(a[29]), .B(b[29]), .X(n30));
    wire n31;
    sky130_fd_sc_hd__xor2_1 u61 (.A(a[30]), .B(b[30]), .X(n31));
    wire n32;
    sky130_fd_sc_hd__xor2_1 u63 (.A(a[31]), .B(b[31]), .X(n32));
    wire n33;
    sky130_fd_sc_hd__nand2_1 u65 (.A(a[0]), .B(b[0]), .Y(n33));
    wire n34;
    sky130_fd_sc_hd__nand2_1 u67 (.A(a[1]), .B(b[1]), .Y(n34));
    wire n35;
    sky130_fd_sc_hd__nand2_1 u69 (.A(a[2]), .B(b[2]), .Y(n35));
    wire n36;
    sky130_fd_sc_hd__nand2_1 u71 (.A(a[3]), .B(b[3]), .Y(n36));
    wire n37;
    sky130_fd_sc_hd__nand2_1 u73 (.A(a[4]), .B(b[4]), .Y(n37));
    wire n38;
    sky130_fd_sc_hd__nand2_1 u75 (.A(a[5]), .B(b[5]), .Y(n38));
    wire n39;
    sky130_fd_sc_hd__nand2_1 u77 (.A(a[6]), .B(b[6]), .Y(n39));
    wire n40;
    sky130_fd_sc_hd__nand2_1 u79 (.A(a[7]), .B(b[7]), .Y(n40));
    wire n41;
    sky130_fd_sc_hd__nand2_1 u81 (.A(a[8]), .B(b[8]), .Y(n41));
    wire n42;
    sky130_fd_sc_hd__nand2_1 u83 (.A(a[9]), .B(b[9]), .Y(n42));
    wire n43;
    sky130_fd_sc_hd__nand2_1 u85 (.A(a[10]), .B(b[10]), .Y(n43));
    wire n44;
    sky130_fd_sc_hd__nand2_1 u87 (.A(a[11]), .B(b[11]), .Y(n44));
    wire n45;
    sky130_fd_sc_hd__nand2_1 u89 (.A(a[12]), .B(b[12]), .Y(n45));
    wire n46;
    sky130_fd_sc_hd__nand2_1 u91 (.A(a[13]), .B(b[13]), .Y(n46));
    wire n47;
    sky130_fd_sc_hd__nand2_1 u93 (.A(a[14]), .B(b[14]), .Y(n47));
    wire n48;
    sky130_fd_sc_hd__nand2_1 u95 (.A(a[15]), .B(b[15]), .Y(n48));
    wire n49;
    sky130_fd_sc_hd__nand2_1 u97 (.A(a[16]), .B(b[16]), .Y(n49));
    wire n50;
    sky130_fd_sc_hd__nand2_1 u99 (.A(a[17]), .B(b[17]), .Y(n50));
    wire n51;
    sky130_fd_sc_hd__nand2_1 u101 (.A(a[18]), .B(b[18]), .Y(n51));
    wire n52;
    sky130_fd_sc_hd__nand2_1 u103 (.A(a[19]), .B(b[19]), .Y(n52));
    wire n53;
    sky130_fd_sc_hd__nand2_1 u105 (.A(a[20]), .B(b[20]), .Y(n53));
    wire n54;
    sky130_fd_sc_hd__nand2_1 u107 (.A(a[21]), .B(b[21]), .Y(n54));
    wire n55;
    sky130_fd_sc_hd__nand2_1 u109 (.A(a[22]), .B(b[22]), .Y(n55));
    wire n56;
    sky130_fd_sc_hd__nand2_1 u111 (.A(a[23]), .B(b[23]), .Y(n56));
    wire n57;
    sky130_fd_sc_hd__nand2_1 u113 (.A(a[24]), .B(b[24]), .Y(n57));
    wire n58;
    sky130_fd_sc_hd__nand2_1 u115 (.A(a[25]), .B(b[25]), .Y(n58));
    wire n59;
    sky130_fd_sc_hd__nand2_1 u117 (.A(a[26]), .B(b[26]), .Y(n59));
    wire n60;
    sky130_fd_sc_hd__nand2_1 u119 (.A(a[27]), .B(b[27]), .Y(n60));
    wire n61;
    sky130_fd_sc_hd__nand2_1 u121 (.A(a[28]), .B(b[28]), .Y(n61));
    wire n62;
    sky130_fd_sc_hd__nand2_1 u123 (.A(a[29]), .B(b[29]), .Y(n62));
    wire n63;
    sky130_fd_sc_hd__nand2_1 u125 (.A(a[30]), .B(b[30]), .Y(n63));
    wire n64;
    sky130_fd_sc_hd__nand2_1 u127 (.A(a[31]), .B(b[31]), .Y(n64));
    wire n65;
    sky130_fd_sc_hd__maj3_1 u129 (.A(a[0]), .B(b[0]), .C(cin), .X(n65));
    wire n66;
    sky130_fd_sc_hd__nor2_1 u131 (.A(a[0]), .B(b[0]), .Y(n66));
    wire n67;
    sky130_fd_sc_hd__nor2_1 u133 (.A(a[1]), .B(b[1]), .Y(n67));
    wire n68;
    sky130_fd_sc_hd__nor2_1 u135 (.A(a[2]), .B(b[2]), .Y(n68));
    wire n69;
    sky130_fd_sc_hd__nor2_1 u137 (.A(a[3]), .B(b[3]), .Y(n69));
    wire n70;
    sky130_fd_sc_hd__nor2_1 u139 (.A(a[4]), .B(b[4]), .Y(n70));
    wire n71;
    sky130_fd_sc_hd__nor2_1 u141 (.A(a[5]), .B(b[5]), .Y(n71));
    wire n72;
    sky130_fd_sc_hd__nor2_1 u143 (.A(a[6]), .B(b[6]), .Y(n72));
    wire n73;
    sky130_fd_sc_hd__nor2_1 u145 (.A(a[7]), .B(b[7]), .Y(n73));
    wire n74;
    sky130_fd_sc_hd__nor2_1 u147 (.A(a[8]), .B(b[8]), .Y(n74));
    wire n75;
    sky130_fd_sc_hd__nor2_1 u149 (.A(a[9]), .B(b[9]), .Y(n75));
    wire n76;
    sky130_fd_sc_hd__nor2_1 u151 (.A(a[10]), .B(b[10]), .Y(n76));
    wire n77;
    sky130_fd_sc_hd__nor2_1 u153 (.A(a[11]), .B(b[11]), .Y(n77));
    wire n78;
    sky130_fd_sc_hd__nor2_1 u155 (.A(a[12]), .B(b[12]), .Y(n78));
    wire n79;
    sky130_fd_sc_hd__nor2_1 u157 (.A(a[13]), .B(b[13]), .Y(n79));
    wire n80;
    sky130_fd_sc_hd__nor2_1 u159 (.A(a[14]), .B(b[14]), .Y(n80));
    wire n81;
    sky130_fd_sc_hd__nor2_1 u161 (.A(a[15]), .B(b[15]), .Y(n81));
    wire n82;
    sky130_fd_sc_hd__nor2_1 u163 (.A(a[16]), .B(b[16]), .Y(n82));
    wire n83;
    sky130_fd_sc_hd__nor2_1 u165 (.A(a[17]), .B(b[17]), .Y(n83));
    wire n84;
    sky130_fd_sc_hd__nor2_1 u167 (.A(a[18]), .B(b[18]), .Y(n84));
    wire n85;
    sky130_fd_sc_hd__nor2_1 u169 (.A(a[19]), .B(b[19]), .Y(n85));
    wire n86;
    sky130_fd_sc_hd__nor2_1 u171 (.A(a[20]), .B(b[20]), .Y(n86));
    wire n87;
    sky130_fd_sc_hd__nor2_1 u173 (.A(a[21]), .B(b[21]), .Y(n87));
    wire n88;
    sky130_fd_sc_hd__nor2_1 u175 (.A(a[22]), .B(b[22]), .Y(n88));
    wire n89;
    sky130_fd_sc_hd__nor2_1 u177 (.A(a[23]), .B(b[23]), .Y(n89));
    wire n90;
    sky130_fd_sc_hd__nor2_1 u179 (.A(a[24]), .B(b[24]), .Y(n90));
    wire n91;
    sky130_fd_sc_hd__nor2_1 u181 (.A(a[25]), .B(b[25]), .Y(n91));
    wire n92;
    sky130_fd_sc_hd__nor2_1 u183 (.A(a[26]), .B(b[26]), .Y(n92));
    wire n93;
    sky130_fd_sc_hd__nor2_1 u185 (.A(a[27]), .B(b[27]), .Y(n93));
    wire n94;
    sky130_fd_sc_hd__nor2_1 u187 (.A(a[28]), .B(b[28]), .Y(n94));
    wire n95;
    sky130_fd_sc_hd__nor2_1 u189 (.A(a[29]), .B(b[29]), .Y(n95));
    wire n96;
    sky130_fd_sc_hd__nor2_1 u191 (.A(a[30]), .B(b[30]), .Y(n96));
    wire n97;
    sky130_fd_sc_hd__nor2_1 u193 (.A(a[31]), .B(b[31]), .Y(n97));
    wire n98;
    sky130_fd_sc_hd__inv_2 u195 (.A(n65), .Y(n98));
    wire n99;
    sky130_fd_sc_hd__o21ai_1 u197 (.A1(n67), .A2(n98), .B1(n34), .Y(n99));
    wire n100;
    sky130_fd_sc_hd__inv_2 u199 (.A(n99), .Y(n100));
    wire n101;
    sky130_fd_sc_hd__o21ai_1 u201 (.A1(n68), .A2(n100), .B1(n35), .Y(n101));
    wire n102;
    sky130_fd_sc_hd__inv_2 u203 (.A(n101), .Y(n102));
    wire n103;
    sky130_fd_sc_hd__o21ai_1 u205 (.A1(n69), .A2(n102), .B1(n36), .Y(n103));
    wire n104;
    sky130_fd_sc_hd__inv_2 u207 (.A(n103), .Y(n104));
    wire n105;
    sky130_fd_sc_hd__o21ai_1 u209 (.A1(n70), .A2(n104), .B1(n37), .Y(n105));
    wire n106;
    sky130_fd_sc_hd__inv_2 u211 (.A(n105), .Y(n106));
    wire n107;
    sky130_fd_sc_hd__o21ai_1 u213 (.A1(n71), .A2(n106), .B1(n38), .Y(n107));
    wire n108;
    sky130_fd_sc_hd__inv_2 u215 (.A(n107), .Y(n108));
    wire n109;
    sky130_fd_sc_hd__o21ai_1 u217 (.A1(n72), .A2(n108), .B1(n39), .Y(n109));
    wire n110;
    sky130_fd_sc_hd__inv_2 u219 (.A(n109), .Y(n110));
    wire n111;
    sky130_fd_sc_hd__o21ai_1 u221 (.A1(n73), .A2(n110), .B1(n40), .Y(n111));
    wire n112;
    sky130_fd_sc_hd__inv_2 u223 (.A(n111), .Y(n112));
    wire n113;
    sky130_fd_sc_hd__o21ai_1 u225 (.A1(n74), .A2(n112), .B1(n41), .Y(n113));
    wire n114;
    sky130_fd_sc_hd__inv_2 u227 (.A(n113), .Y(n114));
    wire n115;
    sky130_fd_sc_hd__o21ai_1 u229 (.A1(n75), .A2(n114), .B1(n42), .Y(n115));
    wire n116;
    sky130_fd_sc_hd__inv_2 u231 (.A(n115), .Y(n116));
    wire n117;
    sky130_fd_sc_hd__o21ai_1 u233 (.A1(n76), .A2(n116), .B1(n43), .Y(n117));
    wire n118;
    sky130_fd_sc_hd__inv_2 u235 (.A(n117), .Y(n118));
    wire n119;
    sky130_fd_sc_hd__o21ai_1 u237 (.A1(n77), .A2(n118), .B1(n44), .Y(n119));
    wire n120;
    sky130_fd_sc_hd__inv_2 u239 (.A(n119), .Y(n120));
    wire n121;
    sky130_fd_sc_hd__o21ai_1 u241 (.A1(n78), .A2(n120), .B1(n45), .Y(n121));
    wire n122;
    sky130_fd_sc_hd__inv_2 u243 (.A(n121), .Y(n122));
    wire n123;
    sky130_fd_sc_hd__o21ai_1 u245 (.A1(n79), .A2(n122), .B1(n46), .Y(n123));
    wire n124;
    sky130_fd_sc_hd__inv_2 u247 (.A(n123), .Y(n124));
    wire n125;
    sky130_fd_sc_hd__o21ai_1 u249 (.A1(n80), .A2(n124), .B1(n47), .Y(n125));
    wire n126;
    sky130_fd_sc_hd__inv_2 u251 (.A(n125), .Y(n126));
    wire n127;
    sky130_fd_sc_hd__o21ai_1 u253 (.A1(n81), .A2(n126), .B1(n48), .Y(n127));
    wire n128;
    sky130_fd_sc_hd__inv_2 u255 (.A(n127), .Y(n128));
    wire n129;
    sky130_fd_sc_hd__o21ai_1 u257 (.A1(n82), .A2(n128), .B1(n49), .Y(n129));
    wire n130;
    sky130_fd_sc_hd__inv_2 u259 (.A(n129), .Y(n130));
    wire n131;
    sky130_fd_sc_hd__o21ai_1 u261 (.A1(n83), .A2(n130), .B1(n50), .Y(n131));
    wire n132;
    sky130_fd_sc_hd__inv_2 u263 (.A(n131), .Y(n132));
    wire n133;
    sky130_fd_sc_hd__o21ai_1 u265 (.A1(n84), .A2(n132), .B1(n51), .Y(n133));
    wire n134;
    sky130_fd_sc_hd__inv_2 u267 (.A(n133), .Y(n134));
    wire n135;
    sky130_fd_sc_hd__o21ai_1 u269 (.A1(n85), .A2(n134), .B1(n52), .Y(n135));
    wire n136;
    sky130_fd_sc_hd__inv_2 u271 (.A(n135), .Y(n136));
    wire n137;
    sky130_fd_sc_hd__o21ai_1 u273 (.A1(n86), .A2(n136), .B1(n53), .Y(n137));
    wire n138;
    sky130_fd_sc_hd__inv_2 u275 (.A(n137), .Y(n138));
    wire n139;
    sky130_fd_sc_hd__o21ai_1 u277 (.A1(n87), .A2(n138), .B1(n54), .Y(n139));
    wire n140;
    sky130_fd_sc_hd__inv_2 u279 (.A(n139), .Y(n140));
    wire n141;
    sky130_fd_sc_hd__o21ai_1 u281 (.A1(n88), .A2(n140), .B1(n55), .Y(n141));
    wire n142;
    sky130_fd_sc_hd__inv_2 u283 (.A(n141), .Y(n142));
    wire n143;
    sky130_fd_sc_hd__o21ai_1 u285 (.A1(n89), .A2(n142), .B1(n56), .Y(n143));
    wire n144;
    sky130_fd_sc_hd__inv_2 u287 (.A(n143), .Y(n144));
    wire n145;
    sky130_fd_sc_hd__o21ai_1 u289 (.A1(n90), .A2(n144), .B1(n57), .Y(n145));
    wire n146;
    sky130_fd_sc_hd__inv_2 u291 (.A(n145), .Y(n146));
    wire n147;
    sky130_fd_sc_hd__o21ai_1 u293 (.A1(n91), .A2(n146), .B1(n58), .Y(n147));
    wire n148;
    sky130_fd_sc_hd__inv_2 u295 (.A(n147), .Y(n148));
    wire n149;
    sky130_fd_sc_hd__o21ai_1 u297 (.A1(n92), .A2(n148), .B1(n59), .Y(n149));
    wire n150;
    sky130_fd_sc_hd__inv_2 u299 (.A(n149), .Y(n150));
    wire n151;
    sky130_fd_sc_hd__o21ai_1 u301 (.A1(n93), .A2(n150), .B1(n60), .Y(n151));
    wire n152;
    sky130_fd_sc_hd__inv_2 u303 (.A(n151), .Y(n152));
    wire n153;
    sky130_fd_sc_hd__o21ai_1 u305 (.A1(n94), .A2(n152), .B1(n61), .Y(n153));
    wire n154;
    sky130_fd_sc_hd__inv_2 u307 (.A(n153), .Y(n154));
    wire n155;
    sky130_fd_sc_hd__o21ai_1 u309 (.A1(n95), .A2(n154), .B1(n62), .Y(n155));
    wire n156;
    sky130_fd_sc_hd__inv_2 u311 (.A(n155), .Y(n156));
    wire n157;
    sky130_fd_sc_hd__o21ai_1 u313 (.A1(n96), .A2(n156), .B1(n63), .Y(n157));
    wire n158;
    sky130_fd_sc_hd__inv_2 u315 (.A(n157), .Y(n158));
    wire n159;
    sky130_fd_sc_hd__o21ai_1 u317 (.A1(n97), .A2(n158), .B1(n64), .Y(n159));
    sky130_fd_sc_hd__xor2_1 u318 (.A(n1), .B(cin), .X(sum[0]));
    sky130_fd_sc_hd__xor2_1 u319 (.A(n2), .B(n65), .X(sum[1]));
    sky130_fd_sc_hd__xor2_1 u320 (.A(n3), .B(n99), .X(sum[2]));
    sky130_fd_sc_hd__xor2_1 u321 (.A(n4), .B(n101), .X(sum[3]));
    sky130_fd_sc_hd__xor2_1 u322 (.A(n5), .B(n103), .X(sum[4]));
    sky130_fd_sc_hd__xor2_1 u323 (.A(n6), .B(n105), .X(sum[5]));
    sky130_fd_sc_hd__xor2_1 u324 (.A(n7), .B(n107), .X(sum[6]));
    sky130_fd_sc_hd__xor2_1 u325 (.A(n8), .B(n109), .X(sum[7]));
    sky130_fd_sc_hd__xor2_1 u326 (.A(n9), .B(n111), .X(sum[8]));
    sky130_fd_sc_hd__xor2_1 u327 (.A(n10), .B(n113), .X(sum[9]));
    sky130_fd_sc_hd__xor2_1 u328 (.A(n11), .B(n115), .X(sum[10]));
    sky130_fd_sc_hd__xor2_1 u329 (.A(n12), .B(n117), .X(sum[11]));
    sky130_fd_sc_hd__xor2_1 u330 (.A(n13), .B(n119), .X(sum[12]));
    sky130_fd_sc_hd__xor2_1 u331 (.A(n14), .B(n121), .X(sum[13]));
    sky130_fd_sc_hd__xor2_1 u332 (.A(n15), .B(n123), .X(sum[14]));
    sky130_fd_sc_hd__xor2_1 u333 (.A(n16), .B(n125), .X(sum[15]));
    sky130_fd_sc_hd__xor2_1 u334 (.A(n17), .B(n127), .X(sum[16]));
    sky130_fd_sc_hd__xor2_1 u335 (.A(n18), .B(n129), .X(sum[17]));
    sky130_fd_sc_hd__xor2_1 u336 (.A(n19), .B(n131), .X(sum[18]));
    sky130_fd_sc_hd__xor2_1 u337 (.A(n20), .B(n133), .X(sum[19]));
    sky130_fd_sc_hd__xor2_1 u338 (.A(n21), .B(n135), .X(sum[20]));
    sky130_fd_sc_hd__xor2_1 u339 (.A(n22), .B(n137), .X(sum[21]));
    sky130_fd_sc_hd__xor2_1 u340 (.A(n23), .B(n139), .X(sum[22]));
    sky130_fd_sc_hd__xor2_1 u341 (.A(n24), .B(n141), .X(sum[23]));
    sky130_fd_sc_hd__xor2_1 u342 (.A(n25), .B(n143), .X(sum[24]));
    sky130_fd_sc_hd__xor2_1 u343 (.A(n26), .B(n145), .X(sum[25]));
    sky130_fd_sc_hd__xor2_1 u344 (.A(n27), .B(n147), .X(sum[26]));
    sky130_fd_sc_hd__xor2_1 u345 (.A(n28), .B(n149), .X(sum[27]));
    sky130_fd_sc_hd__xor2_1 u346 (.A(n29), .B(n151), .X(sum[28]));
    sky130_fd_sc_hd__xor2_1 u347 (.A(n30), .B(n153), .X(sum[29]));
    sky130_fd_sc_hd__xor2_1 u348 (.A(n31), .B(n155), .X(sum[30]));
    sky130_fd_sc_hd__xor2_1 u349 (.A(n32), .B(n157), .X(sum[31]));
    sky130_fd_sc_hd__buf_2 u350 (.A(n159), .X(cout));
endmodule
