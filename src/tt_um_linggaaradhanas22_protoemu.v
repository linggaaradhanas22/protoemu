// SPDX-License-Identifier: Apache-2.0
// Tiny Tapeout wrapper for BLK-PADS, BLK-HOST, BLK-PROGRAM, BLK-TIMER,
// BLK-CORE, BLK-DRIVE and BLK-CAPTURE (ARCH-B).

`default_nettype none

module tt_um_linggaaradhanas22_protoemu (
    input  wire [7:0] ui_in,
    output wire [7:0] uo_out,
    input  wire [7:0] uio_in,
    output wire [7:0] uio_out,
    output wire [7:0] uio_oe,
    input  wire       ena,
    input  wire       clk,      // clock
    input  wire       rst_n     // reset_n - low to reset
);
    wire [23:0] cycle;
    wire selected, host_cs_n, host_sck, host_mosi, host_miso, host_ready;
    wire prog_write_valid, load_active, image_valid, image_running;
    wire [6:0] prog_write_index, entry0, entry1, fetch_pc;
    wire [23:0] prog_write_word, fetch_instruction;
    wire [7:0] word_count, owner0, owner1, open_drain, pin_sample;
    wire start, flush, pad_safe;
    wire [1:0] enable_ctx;
    wire _unused_core_running, core_done, core_faulted, core_fault_safe, core_fault_ctx;
    wire [7:0] core_fault_pc;
    wire [2:0] core_fault_cause;
    wire fetch_req_valid, fetch_rsp_valid, fetch_rsp_fault;
    wire drive_valid, drive_ctx, drive_credit, drive_ready, drive_reject, drive_empty;
    wire [23:0] drive_deadline;
    wire [7:0] drive_mask, drive_value, drive_oe, update_mask, update_value, update_oe;
    wire capture_arm, capture_consume, capture_ctx, capture_level, capture_guarded;
    wire capture_arm_reject, capture_bit, capture_expired;
    wire [2:0] capture_pin;
    wire [1:0] capture_mode, capture_polarity, capture_ready;
    wire [23:0] capture_target, capture_stamp;
    wire [15:0] capture_timeout, egress_word;
    wire [1:0] ingress_ready, egress_ready, ingress_pop, egress_push;
    wire [31:0] ingress_words;

    cycle_timer timer (.clk(clk), .rst_n(rst_n), .cycle(cycle));

    pad_adapter pads (
        .clk(clk), .rst_n(rst_n), .ena(ena),
        .ui_in(ui_in), .uo_out(uo_out), .uio_in(uio_in), .uio_out(uio_out), .uio_oe(uio_oe),
        .pin_sample(pin_sample), .selected(selected), .host_cs_n(host_cs_n), .host_sck(host_sck),
        .host_mosi(host_mosi), .host_miso(host_miso), .host_ready(host_ready),
        .safe(pad_safe), .open_drain(open_drain), .update_mask(update_mask),
        .update_value(update_value), .update_oe(update_oe)
    );

    host_loader host (
        .clk(clk), .rst_n(rst_n), .selected(selected), .host_cs_n(host_cs_n), .host_sck(host_sck),
        .host_mosi(host_mosi), .host_miso(host_miso), .host_ready(host_ready),
        .prog_write_valid(prog_write_valid), .prog_write_index(prog_write_index), .prog_write_word(prog_write_word),
        .load_active(load_active), .image_valid(image_valid), .running(image_running), .word_count(word_count),
        .start(start), .flush(flush), .safe(pad_safe), .enable_ctx(enable_ctx), .entry0(entry0), .entry1(entry1),
        .owner0(owner0), .owner1(owner1), .open_drain(open_drain),
        .core_done(core_done), .core_faulted(core_faulted), .core_fault_safe(core_fault_safe),
        .core_fault_ctx(core_fault_ctx), .core_fault_pc(core_fault_pc), .core_fault_cause(core_fault_cause),
        .ingress_pop(ingress_pop), .egress_push(egress_push), .egress_word(egress_word),
        .ingress_ready(ingress_ready), .egress_ready(egress_ready), .ingress_words(ingress_words)
    );

    program_store store (
        .clk(clk), .rst_n(rst_n), .prog_write_valid(prog_write_valid),
        .prog_write_index(prog_write_index), .prog_write_word(prog_write_word),
        .load_active(load_active), .image_valid(image_valid), .running(image_running), .word_count(word_count),
        .fetch_req_valid(fetch_req_valid), .fetch_pc(fetch_pc), .fetch_rsp_valid(fetch_rsp_valid),
        .fetch_rsp_fault(fetch_rsp_fault), .fetch_instruction(fetch_instruction)
    );

    issue_core core (
        .clk(clk), .rst_n(rst_n), .cycle(cycle), .start(start), .flush(flush),
        .enable_ctx(enable_ctx), .entry0(entry0), .entry1(entry1), .running(_unused_core_running),
        .done(core_done), .faulted(core_faulted), .fault_safe(core_fault_safe), .fault_ctx(core_fault_ctx),
        .fault_pc(core_fault_pc), .fault_cause(core_fault_cause),
        .fetch_req_valid(fetch_req_valid), .fetch_pc(fetch_pc), .fetch_rsp_valid(fetch_rsp_valid),
        .fetch_rsp_fault(fetch_rsp_fault), .fetch_instruction(fetch_instruction),
        .drive_valid(drive_valid), .drive_ctx(drive_ctx), .drive_deadline(drive_deadline),
        .drive_mask(drive_mask), .drive_value(drive_value), .drive_oe(drive_oe),
        .drive_credit(drive_credit), .drive_ready(drive_ready), .drive_reject(drive_reject), .drive_empty(drive_empty),
        .capture_arm(capture_arm), .capture_consume(capture_consume), .capture_ctx(capture_ctx),
        .capture_pin(capture_pin), .capture_mode(capture_mode), .capture_polarity(capture_polarity),
        .capture_level(capture_level), .capture_guarded(capture_guarded), .capture_target(capture_target),
        .capture_timeout(capture_timeout), .capture_arm_reject(capture_arm_reject), .capture_ready(capture_ready),
        .capture_bit(capture_bit), .capture_expired(capture_expired), .capture_stamp(capture_stamp),
        .ingress_ready(ingress_ready), .egress_ready(egress_ready), .ingress_words(ingress_words),
        .ingress_pop(ingress_pop), .egress_push(egress_push), .egress_word(egress_word)
    );

    timed_drive drive (
        .clk(clk), .rst_n(rst_n), .flush(flush), .cycle(cycle), .owner0(owner0), .owner1(owner1),
        .drive_valid(drive_valid), .drive_ctx(drive_ctx), .drive_deadline(drive_deadline),
        .drive_mask(drive_mask), .drive_value(drive_value), .drive_oe(drive_oe),
        .drive_credit(drive_credit), .drive_ready(drive_ready), .drive_reject(drive_reject), .drive_empty(drive_empty),
        .update_mask(update_mask), .update_value(update_value), .update_oe(update_oe)
    );

    timed_capture capture (
        .clk(clk), .rst_n(rst_n), .flush(flush), .cycle(cycle), .pin_sample(pin_sample),
        .capture_arm(capture_arm), .capture_consume(capture_consume), .capture_ctx(capture_ctx),
        .capture_pin(capture_pin), .capture_mode(capture_mode), .capture_polarity(capture_polarity),
        .capture_level(capture_level), .capture_guarded(capture_guarded), .capture_target(capture_target),
        .capture_timeout(capture_timeout), .capture_arm_reject(capture_arm_reject), .capture_ready(capture_ready),
        .capture_bit(capture_bit), .capture_expired(capture_expired), .capture_stamp(capture_stamp)
    );
endmodule

`default_nettype wire
