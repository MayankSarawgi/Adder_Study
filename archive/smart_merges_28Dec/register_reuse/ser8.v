// reuses one 8-bit adder for 4 cycles; only the carry is kept and overwritten
module ser8 (input wire clk, input wire start, input wire [31:0] a, b, input wire cin, output wire [31:0] sum, output wire cout, output reg done);
  reg [31:0] ra, rb; reg c; reg [1:0] k; reg run;
  wire [8:0] t = ra[7:0] + rb[7:0] + c;
  always @(posedge clk) begin
    done <= run & (&k);
    if (start) begin ra <= a; rb <= b; c <= cin; k <= 0; run <= 1; end
    else if (run) begin ra <= {t[7:0], ra[31:8]}; rb <= rb >> 8; c <= t[8]; k <= k + 1'b1; if (&k) run <= 0; end
  end
  assign sum = ra; assign cout = c;   // the sum is written into the space freed by operand a
endmodule
