module op16_shift3(input clk,input m,input [15:0] a,b,input [1:0] k,output [15:0] y); assign y= k==0? a<<b[3:0] : k==1 ? a>>b[3:0] : $signed($signed(a)>>>b[3:0]); endmodule

