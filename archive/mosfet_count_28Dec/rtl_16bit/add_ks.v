// Kogge-Stone: every bit merges at every level. 5 levels, low fan-out, many wires.
module add32 (
    input  wire [15:0] a,
    input  wire [15:0] b,
    input  wire        cin,
    output wire [15:0] sum,
    output wire        cout
);
    wire [15:0] g0 = {a[15:1] & b[15:1], (a[0] & b[0]) | ((a[0] ^ b[0]) & cin)};  // generate (cin folded into bit 0)
    wire [15:0] p0 = a ^ b;                                                     // propagate

    // level 1: combine with the bit 1 below
    wire [15:0] g1, p1;
    genvar i1;
    generate for (i1 = 0; i1 < 16; i1 = i1 + 1) begin : l1
        if (i1 >= 1) begin : merge
            assign g1[i1] = g0[i1] | (p0[i1] & g0[i1 - 1]);
            assign p1[i1] = p0[i1] & p0[i1 - 1];
        end else begin : pass
            assign g1[i1] = g0[i1];
            assign p1[i1] = p0[i1];
        end
    end endgenerate

    // level 2: combine with the bit 2 below
    wire [15:0] g2, p2;
    genvar i2;
    generate for (i2 = 0; i2 < 16; i2 = i2 + 1) begin : l2
        if (i2 >= 2) begin : merge
            assign g2[i2] = g1[i2] | (p1[i2] & g1[i2 - 2]);
            assign p2[i2] = p1[i2] & p1[i2 - 2];
        end else begin : pass
            assign g2[i2] = g1[i2];
            assign p2[i2] = p1[i2];
        end
    end endgenerate

    // level 3: combine with the bit 4 below
    wire [15:0] g3, p3;
    genvar i3;
    generate for (i3 = 0; i3 < 16; i3 = i3 + 1) begin : l3
        if (i3 >= 4) begin : merge
            assign g3[i3] = g2[i3] | (p2[i3] & g2[i3 - 4]);
            assign p3[i3] = p2[i3] & p2[i3 - 4];
        end else begin : pass
            assign g3[i3] = g2[i3];
            assign p3[i3] = p2[i3];
        end
    end endgenerate

    // level 4: combine with the bit 8 below
    wire [15:0] g4, p4;
    genvar i4;
    generate for (i4 = 0; i4 < 16; i4 = i4 + 1) begin : l4
        if (i4 >= 8) begin : merge
            assign g4[i4] = g3[i4] | (p3[i4] & g3[i4 - 8]);
            assign p4[i4] = p3[i4] & p3[i4 - 8];
        end else begin : pass
            assign g4[i4] = g3[i4];
            assign p4[i4] = p3[i4];
        end
    end endgenerate
    // g4[i] = carry out of bit i
    assign sum  = p0 ^ {g4[14:0], cin};
    assign cout = g4[15];
endmodule
