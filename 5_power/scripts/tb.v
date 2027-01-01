// one new addition per clock; inputs change 0.8 ns after the edge; every result checked; all wires recorded once the first results are out
`timescale 1ns/1ps
module tb; reg clk=0; reg [64:0] v[0:20009]; reg [64:0] x=0; wire [31:0] s; wire co; reg [32:0] e1=0,e2=0; integer i,bad=0;
 `DUT dut(.clk(clk),.a(x[64:33]),.b(x[32:1]),.cin(x[0]),.sum(s),.cout(co));
 always #(`P/2.0) clk=~clk;
 always @(posedge clk) begin e2<=e1; e1<={1'b0,x[64:33]}+{1'b0,x[32:1]}+x[0]; end
 initial begin $sdf_annotate(`SDF,dut); $readmemh(`VEC,v);
  for(i=0;i<10+`N;i=i+1) begin @(posedge clk);
   if(i==10) begin $dumpfile(`VCD); $dumpvars(0,dut); end
   #0.8 x=v[i]; @(negedge clk); if(i>5 && {co,s}!==e2) bad=bad+1; end
  @(posedge clk); $display("ADDITIONS %0d WRONG %0d",`N,bad); $finish; end endmodule
