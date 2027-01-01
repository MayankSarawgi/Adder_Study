`timescale 1ns/1ps
// random + carry-chain corner test of the bare adder module against Verilog's own +
module tb; reg [31:0] a,b; reg cin; wire [31:0] s; wire co; integer sd=20261228,i,j,err=0,n=0; reg [32:0] e;
 add32 u(.a(a),.b(b),.cin(cin),.sum(s),.cout(co));
 task chk; begin #100; e=a+b+cin; n=n+1; if({co,s}!==e) err=err+1; end endtask
 initial begin
  for(i=0;i<8;i=i+1) begin a={32{i[0]}}; b={32{i[1]}}; cin=i[2]; chk; end
  for(i=0;i<32;i=i+1) for(j=0;j<=32;j=j+1) begin // a carry born at bit i, run on to bit j
    a=(33'd1<<j)-1; a=a&~((32'd1<<i)-1); b=32'd1<<i; cin=0; chk; b=0; cin=1; chk; b=~a; cin=0; chk; cin=1; chk; a=~a; b=32'd1<<i; chk; end
  for(i=0;i<2000000;i=i+1) begin a=$random(sd);b=$random(sd);cin=$random(sd); if(i%3==0) b=~a^(i%5==0?(1<<(i%32)):0); chk; end
  $display("%0d checks, %0d errors %s",n,err,err==0?"PASS":"FAIL"); $finish; end endmodule
