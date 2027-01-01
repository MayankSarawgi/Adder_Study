// Post-layout check: adder between registers against Verilog's own +, 20,000 random pairs plus carry-chain corners
`timescale 1ns/1ps
module tb; reg clk=0; reg [31:0] a,b; reg cin; wire [31:0] s; wire co; integer i, err=0;
 reg [32:0] e1,e2; `DUT u(.clk(clk),.a(a),.b(b),.cin(cin),.sum(s),.cout(co)); always #10 clk=~clk;
 always @(posedge clk) begin e1<=a+b+cin; e2<=e1; end
 initial begin a=0;b=0;cin=0; repeat(4) @(negedge clk);
  for(i=0;i<20000;i=i+1) begin @(negedge clk); if(i>3 && {co,s}!==e2) err=err+1; a=$random;b=$random;cin=$random; if(i%3==0) b=~a ^ (i%5==0 ? (1<<(i%32)) : 0); end
  $display("POSTLAYOUT %0d errors %s",err,err==0?"PASS":"FAIL"); $finish; end endmodule
