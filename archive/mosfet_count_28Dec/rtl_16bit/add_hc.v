// Han-Carlson: Kogge-Stone on the odd bits only, then one last level for the even bits.
module add32 (
    input  wire [15:0] a,
    input  wire [15:0] b,
    input  wire        cin,
    output wire [15:0] sum,
    output wire        cout
);
    wire [15:0] g0 = {a[15:1] & b[15:1], (a[0] & b[0]) | ((a[0] ^ b[0]) & cin)};  // generate (cin folded into bit 0)
    wire [15:0] p0 = a ^ b;                                                     // propagate

    // level 1: odd bits pair with the bit below
    wire [15:0] g1, p1;
    genvar i1;
    generate for (i1 = 0; i1 < 16; i1 = i1 + 1) begin : l1
        if ((i1 % 2) == 1) begin : merge
            assign g1[i1] = g0[i1] | (p0[i1] & g0[i1 - 1]);
            assign p1[i1] = p0[i1] & p0[i1 - 1];
        end else begin : pass
            assign g1[i1] = g0[i1];
            assign p1[i1] = p0[i1];
        end
    end endgenerate

    // level 2: odd bits only, distance 2
    wire [15:0] g2, p2;
    genvar i2;
    generate for (i2 = 0; i2 < 16; i2 = i2 + 1) begin : l2
        if ((i2 % 2) == 1 && i2 >= 2) begin : merge
            assign g2[i2] = g1[i2] | (p1[i2] & g1[i2 - 2]);
            assign p2[i2] = p1[i2] & p1[i2 - 2];
        end else begin : pass
            assign g2[i2] = g1[i2];
            assign p2[i2] = p1[i2];
        end
    end endgenerate

    // level 3: odd bits only, distance 4
    wire [15:0] g3, p3;
    genvar i3;
    generate for (i3 = 0; i3 < 16; i3 = i3 + 1) begin : l3
        if ((i3 % 2) == 1 && i3 >= 4) begin : merge
            assign g3[i3] = g2[i3] | (p2[i3] & g2[i3 - 4]);
            assign p3[i3] = p2[i3] & p2[i3 - 4];
        end else begin : pass
            assign g3[i3] = g2[i3];
            assign p3[i3] = p2[i3];
        end
    end endgenerate

    // level 4: odd bits only, distance 8
    wire [15:0] g4, p4;
    genvar i4;
    generate for (i4 = 0; i4 < 16; i4 = i4 + 1) begin : l4
        if ((i4 % 2) == 1 && i4 >= 8) begin : merge
            assign g4[i4] = g3[i4] | (p3[i4] & g3[i4 - 8]);
            assign p4[i4] = p3[i4] & p3[i4 - 8];
        end else begin : pass
            assign g4[i4] = g3[i4];
            assign p4[i4] = p3[i4];
        end
    end endgenerate

    // level 5: even bits pick up the carry from the odd bit below
    wire [15:0] g5, p5;
    genvar i5;
    generate for (i5 = 0; i5 < 16; i5 = i5 + 1) begin : l5
        if ((i5 % 2) == 0 && i5 >= 2) begin : merge
            assign g5[i5] = g4[i5] | (p4[i5] & g4[i5 - 1]);
            assign p5[i5] = p4[i5] & p4[i5 - 1];
        end else begin : pass
            assign g5[i5] = g4[i5];
            assign p5[i5] = p4[i5];
        end
    end endgenerate
    // g5[i] = carry out of bit i
    assign sum  = p0 ^ {g5[14:0], cin};
    assign cout = g5[15];
endmodule
