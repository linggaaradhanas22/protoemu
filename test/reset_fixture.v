// SPDX-License-Identifier: Apache-2.0
`timescale 1ns / 1ps
`default_nettype none

module reset_fixture #(parameter RUN_CLOCK = 0) ();
    reg clk, rst_n, ena;
    reg clock_enable = 0;
    reg [7:0] ui_in, uio_in;
    wire [7:0] uo_out, uio_out, uio_oe;

    if (RUN_CLOCK) begin : free_clock
        initial begin
            clk = 0;
            forever begin
                wait (clock_enable);
                // Three complete cycles in 50 ns at 1 ps precision.
                #8.333 clk = 1; #8.333 clk = 0;
                #8.333 clk = 1; #8.334 clk = 0;
                #8.333 clk = 1; #8.334 clk = 0;
            end
        end
    end

    tt_um_linggaaradhanas22_protoemu chip (
        .clk(clk), .rst_n(rst_n), .ena(ena), .ui_in(ui_in), .uio_in(uio_in),
        .uo_out(uo_out), .uio_out(uio_out), .uio_oe(uio_oe)
    );
endmodule

`default_nettype wire
