// own post-layout test: 40,000 operand pairs (random, long-carry, near-overflow, single-bit) against an arithmetic model, 2-cycle latency
`timescale 1ns/1ps
module tb; reg clk=0, cin; reg [31:0] a,b; wire [31:0] s; wire co; `DUT d(.clk(clk),.a(a),.b(b),.cin(cin),.sum(s),.cout(co));
 reg [32:0] q[0:1]; integer n,bad=0,k; always #5 clk=~clk;
 always @(posedge clk) begin q[1]<=q[0]; q[0]<={1'b0,a}+{1'b0,b}+cin; end
 initial begin for(n=0;n<40000;n=n+1) begin @(negedge clk); if(n>4 && {co,s}!==q[1]) bad=bad+1;
  k=$urandom_range(31); a=$urandom; cin=$urandom;
  case(n%4) 0:b=$urandom; 1:b=~a; 2:b=~a+(32'd1<<k); 3:begin a=32'hFFFFFFFF>>k; b=32'd1<<($urandom_range(31)); end endcase end
  $display("%0d wrong of 40000",bad); $finish; end endmodule
