module op32_shift3(input clk,input m,input [31:0] a,b,input [1:0] k,output [31:0] y); assign y= k==0? a<<b[4:0] : k==1 ? a>>b[4:0] : $signed($signed(a)>>>b[4:0]); endmodule

