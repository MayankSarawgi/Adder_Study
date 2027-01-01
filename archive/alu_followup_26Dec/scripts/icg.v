module sky130_fd_sc_hd__dlclkp_4(input CLK,GATE,output GCLK); reg q; always @(CLK or GATE) if(!CLK) q=GATE; assign GCLK=CLK&q; endmodule
module sky130_fd_sc_hd__a21o_2(input A1,A2,B1,output X); assign X=(A1&A2)|B1; endmodule
module sky130_fd_sc_hd__mux2_2(input A0,A1,S,output X); assign X=S?A1:A0; endmodule
module sky130_fd_sc_hd__or2_2(input A,B,output X); assign X=A|B; endmodule
