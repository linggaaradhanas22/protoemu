`timescale 1ns/1ps

module deadline_x_tb;
    reg q13, q14;
    wire inv13, a13, b13, d13, n14, b14, d14;

    // Two CHG-029 deadline D cones at 642416666 ps, with side inputs
    // fixed to the values observed immediately before the arm edge.
    sg13cmos5l_inv_1    c50364 (.A(q13), .Y(inv13));
    sg13cmos5l_nor3_1   c50375 (.A(inv13), .B(1'b0), .C(1'b0), .Y(a13));
    sg13cmos5l_a21oi_1  c50376 (.A1(1'b0), .A2(1'b0), .B1(q13), .Y(b13));
    sg13cmos5l_o21ai_1  c50378 (.A1(a13), .A2(b13), .B1(1'b1), .Y(d13));
    sg13cmos5l_nor2_1   c50390 (.A(q14), .B(1'b0), .Y(n14));
    sg13cmos5l_a21oi_1  c50391 (.A1(q14), .A2(1'b1), .B1(n14), .Y(b14));
    sg13cmos5l_or2_1    c50392 (.A(1'b0), .B(b14), .X(d14));

    integer i;
    initial begin
        for (i=0; i<4; i=i+1) begin
            {q13,q14} = i[1:0];
            #1;
            $display("Q13,Q14=%b%b D13,D14=%b%b", q13,q14,d13,d14);
            if ({d13,d14} !== 2'b00) $fatal(1, "binary inputs must produce zero");
        end
        {q13,q14} = 2'bxx;
        #1;
        $display("Q13,Q14=%b%b D13,D14=%b%b", q13,q14,d13,d14);
        if ({d13,d14} !== 2'bxx) $fatal(1, "expected four-state pessimism");
        $finish;
    end
endmodule
