module add_ripple (input wire clk, input wire [31:0] a, b, input wire cin, output reg [31:0] sum, output reg cout);
    reg [31:0] ra, rb; reg rc; wire [31:0] s; wire c;
    always @(posedge clk) begin ra <= a; rb <= b; rc <= cin; sum <= s; cout <= c; end
    add32 u (.a(ra), .b(rb), .cin(rc), .sum(s), .cout(c));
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
