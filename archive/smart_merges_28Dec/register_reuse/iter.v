// one row of 33 full merges reused for 6 cycles; g and p registers are overwritten each cycle
module iter (input wire clk, input wire start, input wire [31:0] a, b, input wire cin, output wire [31:0] sum, output wire cout, output reg done);
  reg [32:0] g, p; reg [31:0] x; reg [5:0] st;   // st: one-hot step
  reg [32:0] gs, ps; integer i, d;
  always @* begin gs = 0; ps = 0;
    for (d = 0; d < 6; d = d + 1) for (i = 0; i < 33; i = i + 1) if (i >= (1 << d)) begin gs[i] = gs[i] | (st[d] & g[i-(1<<d)]); ps[i] = ps[i] | (st[d] & p[i-(1<<d)]); end end
  always @(posedge clk) begin
    done <= st[5];
    if (start) begin g <= {a & b, cin}; p <= {a | b, 1'b0}; x <= a ^ b; st <= 1; end
    else if (|st) begin g <= g | (p & gs); p <= p & ps; st <= st << 1; end end
  assign sum = x ^ g[31:0]; assign cout = g[32];
endmodule
