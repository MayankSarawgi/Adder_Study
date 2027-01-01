// corner-case post-layout test: 32 carry chains x start/length, all-ones, sign overflow, walking bits, back-to-back worst switches
`timescale 1ns/1ps
module tb; reg clk=0, cin; reg [31:0] a,b; wire [31:0] s; wire co; `DUT d(.clk(clk),.a(a),.b(b),.cin(cin),.sum(s),.cout(co));
 reg [32:0] q[0:1]; integer n=0,bad=0,i,j,c,ov=0; reg v; always #5 clk=~clk;
 always @(posedge clk) begin q[1]<=q[0]; q[0]<={1'b0,a}+{1'b0,b}+cin; end
 task t(input [31:0] x,y,input z); begin @(negedge clk); if(n>4) begin if({co,s}!==q[1]) bad=bad+1; end n=n+1; a=x;b=y;cin=z; if(x[31]==y[31]) begin : k reg [31:0] r; r=x+y+z; if(r[31]!=x[31]) ov=ov+1; end end endtask
 initial begin
  for(c=0;c<2;c=c+1) begin
   for(i=0;i<32;i=i+1) for(j=i;j<32;j=j+1) begin // chain of ones i..j, started by bit i or carry-in, both operand orders
     t(((33'd1<<(j+1))-(33'd1<<i)),32'd1<<i,c); t(32'd1<<i,((33'd1<<(j+1))-(33'd1<<i)),c); t(~((33'd1<<(j+1))-(33'd1<<i)),((33'd1<<(j+1))-(33'd1<<i)),c); t(32'd1<<i,32'd1<<j,c); t(~(32'd1<<i),~(32'd1<<j),c); end
   t(0,0,c);t(~0,~0,c);t(~0,0,c);t(0,~0,c);t(32'h7fffffff,1,c);t(32'h7fffffff,32'h7fffffff,c);t(32'h80000000,32'h80000000,c);t(32'h80000000,~0,c);t(32'h55555555,32'haaaaaaaa,c);t(32'haaaaaaaa,32'haaaaaaaa,c);t(32'h55555555,32'h55555555,c);
  end t(0,0,0);t(0,0,0);t(0,0,0);
  $display("%0d wrong of %0d (signed overflow cases %0d)",bad,n,ov); $finish; end endmodule
