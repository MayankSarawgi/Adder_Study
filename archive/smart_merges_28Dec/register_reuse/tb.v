`timescale 1ns/1ps
module tb; reg clk=0,start=0; reg [31:0] a,b; reg cin; wire [31:0] s; wire co,done; integer i,err=0; integer n;
 `DUT u(.clk(clk),.start(start),.a(a),.b(b),.cin(cin),.sum(s),.cout(co),.done(done)); always #5 clk=~clk; reg [32:0] e;
 initial begin repeat(3) @(negedge clk); for(i=0;i<3000;i=i+1) begin a=$random;b=i%3?$random:~a;cin=$random; e=a+b+cin; start=1; @(negedge clk); start=0; a=$random; n=0; @(negedge clk); while(!done && n<80) begin @(negedge clk); n=n+1; end if({co,s}!==e) err=err+1; end
 $display("%0d errors, %0d cycles after start",err,n+1); $finish; end endmodule