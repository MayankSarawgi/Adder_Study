// dse_bk_s3_icg_r32: adder = bk, 3 stages (read | ALU | write-back), clock-gate cells + operand isolation, 32 registers
// Rebuilt from design G. Runs the RV32I register-register and register-immediate ALU instructions.
module dse_bk_s3_icg_r32 (
    input  wire        clk,
    input  wire        rst_n,
    input  wire        instr_valid,
    input  wire [31:0] instr,
    output reg  [15:0] result,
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
    wire [15:0] imm_i  = {{4{instr[31]}}, instr[31:20]};

    wire is_op    = (opcode == 7'b0110011);
    wire is_opimm = (opcode == 7'b0010011);
    wire f7_zero  = (funct7 == 7'b0000000);
    wire f7_alt   = (funct7 == 7'b0100000);
    wire op_ok    = is_op & (f7_zero | (f7_alt & ((funct3 == 3'b000) | (funct3 == 3'b101))));
    wire opimm_ok = is_opimm & ((funct3 == 3'b001) ? f7_zero :
                                (funct3 == 3'b101) ? (f7_zero | f7_alt) : 1'b1);
    wire regs_ok  = 1'b1;                       // all 32 register numbers exist
    wire legal    = (op_ok | opimm_ok) & regs_ok;
    wire do_exec  = instr_valid & legal;
    wire d_sub    = (is_op & instr[30] & (funct3 == 3'b000)) | (funct3 == 3'b010) | (funct3 == 3'b011);
    reg  [15:0] alu_out;

    // ================= Pipeline registers =================
    reg          ex_valid, ex_illegal;
    reg [15:0]   ex_a, ex_b;
    reg [2:0]    ex_funct3;
    reg          ex_sub, ex_sra;
    reg [4:0]    ex_rd;
    reg          wb_valid;                  // write-back stage: value is in 'result'
    reg [4:0]    wb_rd;

    // ================= Register file (32 x 32, x0 = 0) =================
    wire [16*32-1:0] rf;
    assign rf[15:0] = 16'd0;
    genvar k;
    generate for (k = 1; k < 32; k = k + 1) begin : g_reg
        reg [15:0] mem;
        wire gclk;                              // this register is clocked only when written
        sky130_fd_sc_hd__dlclkp_4 u_icg (.CLK(clk), .GATE(wb_valid & (wb_rd == k)), .GCLK(gclk));
        always @(posedge gclk) mem <= result;
        assign rf[16*k +: 16] = mem;
    end endgenerate

    // ================= Register read =================
    wire [4:0] ra1 = rs1[4:0];
    wire [4:0] ra2 = rs2[4:0];
    wire [15:0] rs1_val = (ra1 == 0) ? 16'd0 :
                          (ex_valid & (ex_rd == ra1)) ? alu_out :   // forward from ALU stage
                          (wb_valid & (wb_rd == ra1)) ? result  :   // forward from write-back
                          rf[16*ra1 +: 16];
    wire [15:0] rs2_val = (ra2 == 0) ? 16'd0 :
                          (ex_valid & (ex_rd == ra2)) ? alu_out :   // forward from ALU stage
                          (wb_valid & (wb_rd == ra2)) ? result  :   // forward from write-back
                          rf[16*ra2 +: 16];
    wire [15:0] op_b    = is_opimm ? imm_i : rs2_val;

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
        ex_rd     <= rd[4:0];
    end
    wire [15:0] x_a  = ex_a, x_b = ex_b;
    wire [2:0]  x_f3 = ex_funct3;
    wire        x_sub = ex_sub, x_sra = ex_sra;

    // ================= ALU =================
    wire [3:0]         shamt   = x_b[3:0];
    wire signed [15:0] sra_res = $signed(x_a) >>> shamt;
    wire [15:0] add_out;
    wire        add_cout;
    add32 u_add (.a(x_a), .b(x_sub ? ~x_b : x_b), .cin(x_sub), .sum(add_out), .cout(add_cout));
    wire lt_u = ~add_cout;                                           // a < b unsigned
    wire lt_s = (x_a[15] ^ x_b[15]) ? x_a[15] : add_out[15];         // a < b signed

    always @(*) begin
        case (x_f3)
            3'b000:  alu_out = add_out;
            3'b001:  alu_out = x_a << shamt;
            3'b010:  alu_out = {15'd0, lt_s};
            3'b011:  alu_out = {15'd0, lt_u};
            3'b100:  alu_out = x_a ^ x_b;
            3'b101:  alu_out = x_sra ? sra_res : (x_a >> shamt);
            3'b110:  alu_out = x_a | x_b;
            default: alu_out = x_a & x_b;
        endcase
    end

    // ================= Outputs =================
    wire gclk_res;
    sky130_fd_sc_hd__dlclkp_4 u_icg_res (.CLK(clk), .GATE(ex_valid), .GCLK(gclk_res));
    always @(posedge gclk_res) result <= alu_out;
    always @(posedge clk or negedge rst_n)
        if (!rst_n) begin wb_valid <= 1'b0; result_valid <= 1'b0; illegal <= 1'b0; end
        else        begin wb_valid <= ex_valid; result_valid <= ex_valid; illegal <= ex_illegal; end
    always @(posedge clk) if (ex_valid) wb_rd <= ex_rd;
endmodule
// Brent-Kung: a tree up, then a tree down. Fewest merge cells, 9 levels.
module add32 (
    input  wire [15:0] a,
    input  wire [15:0] b,
    input  wire        cin,
    output wire [15:0] sum,
    output wire        cout
);
    wire [15:0] g0 = {a[15:1] & b[15:1], (a[0] & b[0]) | ((a[0] ^ b[0]) & cin)};  // generate (cin folded into bit 0)
    wire [15:0] p0 = a ^ b;                                                     // propagate

    // level 1: tree up, block size 2
    wire [15:0] g1, p1;
    genvar i1;
    generate for (i1 = 0; i1 < 16; i1 = i1 + 1) begin : l1
        if ((i1 % (2*1)) == 2*1 - 1) begin : merge
            assign g1[i1] = g0[i1] | (p0[i1] & g0[i1 - 1]);
            assign p1[i1] = p0[i1] & p0[i1 - 1];
        end else begin : pass
            assign g1[i1] = g0[i1];
            assign p1[i1] = p0[i1];
        end
    end endgenerate

    // level 2: tree up, block size 4
    wire [15:0] g2, p2;
    genvar i2;
    generate for (i2 = 0; i2 < 16; i2 = i2 + 1) begin : l2
        if ((i2 % (2*2)) == 2*2 - 1) begin : merge
            assign g2[i2] = g1[i2] | (p1[i2] & g1[i2 - 2]);
            assign p2[i2] = p1[i2] & p1[i2 - 2];
        end else begin : pass
            assign g2[i2] = g1[i2];
            assign p2[i2] = p1[i2];
        end
    end endgenerate

    // level 3: tree up, block size 8
    wire [15:0] g3, p3;
    genvar i3;
    generate for (i3 = 0; i3 < 16; i3 = i3 + 1) begin : l3
        if ((i3 % (2*4)) == 2*4 - 1) begin : merge
            assign g3[i3] = g2[i3] | (p2[i3] & g2[i3 - 4]);
            assign p3[i3] = p2[i3] & p2[i3 - 4];
        end else begin : pass
            assign g3[i3] = g2[i3];
            assign p3[i3] = p2[i3];
        end
    end endgenerate

    // level 4: tree up, block size 16
    wire [15:0] g4, p4;
    genvar i4;
    generate for (i4 = 0; i4 < 16; i4 = i4 + 1) begin : l4
        if ((i4 % (2*8)) == 2*8 - 1) begin : merge
            assign g4[i4] = g3[i4] | (p3[i4] & g3[i4 - 8]);
            assign p4[i4] = p3[i4] & p3[i4 - 8];
        end else begin : pass
            assign g4[i4] = g3[i4];
            assign p4[i4] = p3[i4];
        end
    end endgenerate

    // level 5: tree down, distance 4
    wire [15:0] g5, p5;
    genvar i5;
    generate for (i5 = 0; i5 < 16; i5 = i5 + 1) begin : l5
        if ((i5 % (2*4)) == 4 - 1 && i5 >= 2*4) begin : merge
            assign g5[i5] = g4[i5] | (p4[i5] & g4[i5 - 4]);
            assign p5[i5] = p4[i5] & p4[i5 - 4];
        end else begin : pass
            assign g5[i5] = g4[i5];
            assign p5[i5] = p4[i5];
        end
    end endgenerate

    // level 6: tree down, distance 2
    wire [15:0] g6, p6;
    genvar i6;
    generate for (i6 = 0; i6 < 16; i6 = i6 + 1) begin : l6
        if ((i6 % (2*2)) == 2 - 1 && i6 >= 2*2) begin : merge
            assign g6[i6] = g5[i6] | (p5[i6] & g5[i6 - 2]);
            assign p6[i6] = p5[i6] & p5[i6 - 2];
        end else begin : pass
            assign g6[i6] = g5[i6];
            assign p6[i6] = p5[i6];
        end
    end endgenerate

    // level 7: tree down, distance 1
    wire [15:0] g7, p7;
    genvar i7;
    generate for (i7 = 0; i7 < 16; i7 = i7 + 1) begin : l7
        if ((i7 % (2*1)) == 1 - 1 && i7 >= 2*1) begin : merge
            assign g7[i7] = g6[i7] | (p6[i7] & g6[i7 - 1]);
            assign p7[i7] = p6[i7] & p6[i7 - 1];
        end else begin : pass
            assign g7[i7] = g6[i7];
            assign p7[i7] = p6[i7];
        end
    end endgenerate
    // g7[i] = carry out of bit i
    assign sum  = p0 ^ {g7[14:0], cin};
    assign cout = g7[15];
endmodule
