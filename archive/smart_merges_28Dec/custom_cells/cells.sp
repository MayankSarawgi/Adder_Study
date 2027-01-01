* Custom merge cells, same transistor widths as the sky130 _1 cells. Order: inputs, VGND VPWR, outputs
.subckt m9hi G1 P1 G0 P0 VGND VPWR NG NP
* full merge, 9 transistors: the P1 NMOS (x to ground) serves both outputs
Xs x P1 VGND VGND sky130_fd_pr__nfet_01v8 w=0.65 l=0.15
Xa NG G0 x VGND sky130_fd_pr__nfet_01v8 w=0.65 l=0.15
Xb NP P0 x VGND sky130_fd_pr__nfet_01v8 w=0.65 l=0.15
Xc NG G1 VGND VGND sky130_fd_pr__nfet_01v8 w=0.65 l=0.15
Xd y P1 VPWR VPWR sky130_fd_pr__pfet_01v8_hvt w=1 l=0.15
Xe y G0 VPWR VPWR sky130_fd_pr__pfet_01v8_hvt w=1 l=0.15
Xf NG G1 y VPWR sky130_fd_pr__pfet_01v8_hvt w=1 l=0.15
Xg NP P1 VPWR VPWR sky130_fd_pr__pfet_01v8_hvt w=1 l=0.15
Xh NP P0 VPWR VPWR sky130_fd_pr__pfet_01v8_hvt w=1 l=0.15
.ends
.subckt m9lo NG1 NP1 NG0 NP0 VGND VPWR G P
Xs x NP1 VPWR VPWR sky130_fd_pr__pfet_01v8_hvt w=1 l=0.15
Xa G NG0 x VPWR sky130_fd_pr__pfet_01v8_hvt w=1 l=0.15
Xb P NP0 x VPWR sky130_fd_pr__pfet_01v8_hvt w=1 l=0.15
Xc G NG1 VPWR VPWR sky130_fd_pr__pfet_01v8_hvt w=1 l=0.15
Xd y NP1 VGND VGND sky130_fd_pr__nfet_01v8 w=0.65 l=0.15
Xe y NG0 VGND VGND sky130_fd_pr__nfet_01v8 w=0.65 l=0.15
Xf G NG1 y VGND sky130_fd_pr__nfet_01v8 w=0.65 l=0.15
Xg P NP1 VGND VGND sky130_fd_pr__nfet_01v8 w=0.65 l=0.15
Xh P NP0 VGND VGND sky130_fd_pr__nfet_01v8 w=0.65 l=0.15
.ends
.subckt n3hi G2 P2 G1 P1 C VGND VPWR NC
* full merge + last merge in one step, 10 transistors: NC = !(G2 + P2(G1 + P1 C))
X1 NC G2 VGND VGND sky130_fd_pr__nfet_01v8 w=0.65 l=0.15
X2 x P2 VGND VGND sky130_fd_pr__nfet_01v8 w=0.65 l=0.15
X3 NC G1 x VGND sky130_fd_pr__nfet_01v8 w=0.65 l=0.15
X4 z P1 x VGND sky130_fd_pr__nfet_01v8 w=0.65 l=0.15
X5 NC C z VGND sky130_fd_pr__nfet_01v8 w=0.65 l=0.15
X6 y G2 VPWR VPWR sky130_fd_pr__pfet_01v8_hvt w=1 l=0.15
X7 NC P2 y VPWR sky130_fd_pr__pfet_01v8_hvt w=1 l=0.15
X8 q G1 y VPWR sky130_fd_pr__pfet_01v8_hvt w=1 l=0.15
X9 NC P1 q VPWR sky130_fd_pr__pfet_01v8_hvt w=1 l=0.15
X10 NC C q VPWR sky130_fd_pr__pfet_01v8_hvt w=1 l=0.15
.ends
