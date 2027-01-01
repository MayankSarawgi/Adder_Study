// Ripple-carry adder: each bit waits for the carry from the bit below (32 steps, smallest).
module add32 (
    input  wire [15:0] a,
    input  wire [15:0] b,
    input  wire        cin,
    output wire [15:0] sum,
    output wire        cout
);
    wire [16:0] c;
    assign c[0] = cin;
    genvar i;
    generate for (i = 0; i < 16; i = i + 1) begin : fa
        assign sum[i] = a[i] ^ b[i] ^ c[i];
        assign c[i+1] = (a[i] & b[i]) | (c[i] & (a[i] ^ b[i]));
    end endgenerate
    assign cout = c[16];
endmodule
