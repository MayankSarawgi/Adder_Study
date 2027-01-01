// reuses one 16-bit adder for 2 cycles; only the carry is kept and overwritten
module ser16 (input wire clk, input wire start, input wire [31:0] a, b, input wire cin, output wire [31:0] sum, output wire cout, output reg done);
  reg [31:0] ra, rb; reg c; reg [0:0] k; reg run;
  wire [16:0] t = ra[15:0] + rb[15:0] + c;
  always @(posedge clk) begin
    done <= run & (&k);
    if (start) begin ra <= a; rb <= b; c <= cin; k <= 0; run <= 1; end
    else if (run) begin ra <= {t[15:0], ra[31:16]}; rb <= rb >> 16; c <= t[16]; k <= k + 1'b1; if (&k) run <= 0; end
  end
  assign sum = ra; assign cout = c;   // the sum is written into the space freed by operand a
endmodule
