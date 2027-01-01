module add_plus (input wire clk, input wire [31:0] a, b, input wire cin, output reg [31:0] sum, output reg cout);
    reg [31:0] ra, rb; reg rc; wire [31:0] s; wire c;
    always @(posedge clk) begin ra <= a; rb <= b; rc <= cin; sum <= s; cout <= c; end
    assign {c, s} = ra + rb + rc;
endmodule
