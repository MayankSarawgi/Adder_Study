// dse_ripple_s2_icg_r16: adder = ripple, 2 stages (read | ALU + write), clock-gate cells + operand isolation, 16 registers
// Rebuilt from design G. Runs the RV32I register-register and register-immediate ALU instructions.
module dse_ripple_s2_icg_r16 (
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
                          (ex_valid & (ex_rd == ra1)) ? alu_out :   // forward from ALU stage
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
            3'b000:  alu_out = add_out;
            3'b001:  alu_out = x_a << shamt;
            3'b010:  alu_out = {31'd0, lt_s};
            3'b011:  alu_out = {31'd0, lt_u};
            3'b100:  alu_out = x_a ^ x_b;
            3'b101:  alu_out = x_sra ? sra_res : (x_a >> shamt);
            3'b110:  alu_out = x_b | x_a;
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

// Ripple-carry adder: each bit waits for the carry from the bit below (32 steps, smallest).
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
