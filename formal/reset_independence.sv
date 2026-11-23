// SPDX-License-Identifier: Apache-2.0
// TEST-SYS-002: observable reset convergence and state independence.
`default_nettype none

module reset_independence #(
    parameter CHECK_FOREVER = 1
) (
    input wire clk,
    input wire run_rst_n, ena,
    input wire [7:0] ui_in, uio_in
);
    reg [2:0] reset_edges = 0;
    wire reset_done = reset_edges == 4;
    wire rst_n = reset_done && run_rst_n;
    always @(posedge clk)
        if (!reset_done) reset_edges <= reset_edges + 3'd1;

    wire [23:0] pins_a, pins_b;
    tt_um_linggaaradhanas22_protoemu a (
        .clk(clk), .rst_n(rst_n), .ena(ena), .ui_in(ui_in), .uio_in(uio_in),
        .uo_out(pins_a[23:16]), .uio_out(pins_a[15:8]), .uio_oe(pins_a[7:0])
    );
    tt_um_linggaaradhanas22_protoemu b (
        .clk(clk), .rst_n(rst_n), .ena(ena), .ui_in(ui_in), .uio_in(uio_in),
        .uo_out(pins_b[23:16]), .uio_out(pins_b[15:8]), .uio_oe(pins_b[7:0])
    );

    always @(posedge clk) begin
        // The fourth edge also establishes a known, released pin state.
`ifndef RESET_COMPOSE
        if (reset_done && !$past(reset_done))
            assert (pins_a == 24'b0 && pins_b == 24'b0);
`endif
        if (CHECK_FOREVER && reset_done)
            assert (pins_a == pins_b);
    end
`ifdef RESET_COMPOSE
    `include "reset_relation.svh"
`endif
endmodule

`default_nettype wire
