
`timescale 1ns/1ps
`ifndef VCDFILE
`define VCDFILE "tb.vcd"
`endif
module tb;
    parameter LAT = 1;      // cycles from instruction in to result out (A = 1, B = 2)
    parameter N   = 3000;
    parameter NR  = 16;     // registers in the design

    reg         clk = 1'b0;
    reg         rst_n = 1'b0;
    reg         instr_valid = 1'b0;
    reg  [31:0] instr = 32'd0;
    wire [31:0] result;
    wire        result_valid, illegal;

    wire ready;
    `DUT dut (.clk(clk), .rst_n(rst_n), .instr_valid(instr_valid), .instr(instr),
              .result(result), .result_valid(result_valid), .illegal(illegal)
`ifdef STALL
              , .ready(ready)
`endif
              );
`ifndef STALL
    assign ready = 1'b1;
`endif
    reg hold = 1'b0; reg keep_v; integer stalls = 0;

    parameter HALF = 5;  // half clock period in ns
    always #HALF clk = ~clk;
    initial if ($test$plusargs("vcd")) begin $dumpfile(`VCDFILE); $dumpvars(0, tb.dut); end

    // ---------- golden reference model: plain behavioural RISC-V, no pipeline ----------
    reg [31:0] ref_regs [0:NR-1];
    reg [4:0]  last_rd;

    function [31:0] enc_r;
        input [6:0] f7; input [4:0] rs2; input [4:0] rs1; input [2:0] f3; input [4:0] rd;
        enc_r = {f7, rs2, rs1, f3, rd, 7'b0110011};
    endfunction

    function [31:0] enc_i;
        input [11:0] imm; input [4:0] rs1; input [2:0] f3; input [4:0] rd;
        enc_i = {imm, rs1, f3, rd, 7'b0010011};
    endfunction

    function [31:0] ref_alu;
        input [2:0] f3; input alt; input is_op; input [31:0] a; input [31:0] b;
        reg [31:0] sra;
        begin
            sra = $signed(a) >>> b[4:0];
            case (f3)
                3'b000:  ref_alu = (is_op && alt) ? (a - b) : (a + b);
                3'b001:  ref_alu = a << b[4:0];
                3'b010:  ref_alu = ($signed(a) < $signed(b)) ? 32'd1 : 32'd0;
                3'b011:  ref_alu = (a < b) ? 32'd1 : 32'd0;
                3'b100:  ref_alu = a ^ b;
                3'b101:  ref_alu = alt ? sra : (a >> b[4:0]);
                3'b110:  ref_alu = a | b;
                default: ref_alu = a & b;
            endcase
        end
    endfunction

    task ref_exec;
        input  [31:0] ins;
        output        v;
        output        il;
        output [31:0] res;
        reg [6:0] opc, f7; reg [4:0] rd_, rs1_, rs2_; reg [2:0] f3;
        reg is_op, is_opimm, ok; reg [31:0] a, b;
        begin
            opc = ins[6:0]; rd_ = ins[11:7]; f3 = ins[14:12];
            rs1_ = ins[19:15]; rs2_ = ins[24:20]; f7 = ins[31:25];
            is_op = (opc == 7'h33); is_opimm = (opc == 7'h13);
            ok = 1'b0;
            if (is_op)
                ok = (f7 == 7'h00) || ((f7 == 7'h20) && ((f3 == 3'd0) || (f3 == 3'd5)));
            else if (is_opimm)
                ok = (f3 == 3'd1) ? (f7 == 7'h00) :
                     (f3 == 3'd5) ? ((f7 == 7'h00) || (f7 == 7'h20)) : 1'b1;
            if ((rd_ >= NR) || (rs1_ >= NR) || (is_op && (rs2_ >= NR))) ok = 1'b0;
            v = ok; il = ~ok; res = 32'd0;
            if (ok) begin
                a = (rs1_ == 0) ? 32'd0 : ref_regs[rs1_[4:0]];
                b = is_opimm ? {{20{ins[31]}}, ins[31:20]}
                             : ((rs2_ == 0) ? 32'd0 : ref_regs[rs2_[4:0]]);
                res = ref_alu(f3, ins[30], is_op, a, b);
                if (rd_ != 0) ref_regs[rd_[4:0]] = res;
            end
        end
    endtask

    // random instruction generator, biased to create back-to-back dependencies
    task gen_instr;
        output [31:0] ins;
        reg [2:0] f3; reg [4:0] r1, r2, rdd; reg [11:0] imm; integer kind;
        begin
            f3   = $random;
            r1   = {$random} % NR;
            r2   = {$random} % NR;
            rdd  = {$random} % NR;
            if ({$random} % 2) r1 = last_rd;       // use the previous result -> forwarding
            if ({$random} % 4 == 0) r2 = last_rd;
            kind = {$random} % 100;
            if (kind < 45) begin                                         // R-type
                if (((f3 == 3'd0) || (f3 == 3'd5)) && ({$random} % 2))
                    ins = enc_r(7'h20, r2, r1, f3, rdd);                 // SUB / SRA
                else
                    ins = enc_r(7'h00, r2, r1, f3, rdd);
            end else if (kind < 92) begin                                // I-type
                imm = $random;
                if (f3 == 3'd1) imm[11:5] = 7'h00;                       // SLLI
                if (f3 == 3'd5) imm[11:5] = ({$random} % 2) ? 7'h20 : 7'h00; // SRLI / SRAI
                ins = enc_i(imm, r1, f3, rdd);
            end else begin
                ins = $random;                                           // random bits: mostly illegal
            end
            last_rd = rdd;
        end
    endtask

    integer cyc, i, errors, checks, hazards;
    reg [31:0] ins, r;
    reg        v, il, prev_v;
    reg [4:0]  prev_rd;
    reg        hv [0:N+15];
    reg        hi [0:N+15];
    reg [31:0] hr [0:N+15];

    initial begin
        errors = 0; checks = 0; hazards = 0; last_rd = 0; prev_v = 0; prev_rd = 0;
        for (i = 0; i < NR; i = i + 1) ref_regs[i] = 32'd0;
        repeat (3) @(negedge clk);
        rst_n = 1'b1;
        for (cyc = 0; cyc < N + LAT + 2; cyc = cyc + 1) begin
            @(negedge clk);
            // 1) check what the core produced for the instruction sent LAT cycles ago
            if (cyc >= LAT) begin
                checks = checks + 1;
                if ((result_valid !== hv[cyc-LAT]) || (illegal !== hi[cyc-LAT]) ||
                    (hv[cyc-LAT] && (result !== hr[cyc-LAT]))) begin
                    errors = errors + 1;
                    if (errors <= 10)
                        $display("MISMATCH @cycle %0d: got v=%b ill=%b res=%h | expected v=%b ill=%b res=%h",
                                 cyc, result_valid, illegal, result, hv[cyc-LAT], hi[cyc-LAT], hr[cyc-LAT]);
                end
            end
            // 2) send the next instruction
            if (hold) instr_valid = 1'b1;            // the core asked us to wait: same instruction again
            else if (cyc < NR-1) begin                     // initialise every register
                instr_valid = 1'b1;
                ins = enc_i($random, 5'd0, 3'd0, cyc + 1);
            end else if (cyc < N) begin
                instr_valid = ({$random} % 10) != 0;     // ~10% empty cycles (bubbles)
                gen_instr(ins);
            end else begin
                instr_valid = 1'b0;
                ins = 32'd0;
            end
            instr = ins;
            #1 hold = instr_valid & ~ready; if (hold) stalls = stalls + 1;
            if (instr_valid & ~hold) ref_exec(ins, v, il, r);
            else begin v = 1'b0; il = 1'b0; r = 32'd0; end
            if (instr_valid && !hold && v && prev_v && (prev_rd != 0) &&
                ((ins[19:15] == prev_rd) || ((ins[6:0] == 7'h33) && (ins[24:20] == prev_rd))))
                hazards = hazards + 1;
            if (!hold) begin prev_v = instr_valid && v; prev_rd = ins[11:7]; end
            hv[cyc] = v; hi[cyc] = il; hr[cyc] = r;
        end
        $display("STALLS %0d", stalls);
        $display("RESULT: %0d cycles checked, %0d back-to-back dependencies exercised, %0d errors -> %s",
                 checks, hazards, errors, (errors == 0) ? "PASS" : "FAIL");
        $finish;
    end
endmodule
