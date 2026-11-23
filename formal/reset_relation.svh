// SPDX-License-Identifier: Apache-2.0
// Shared inductive relation. Each assertion is proved, not assumed at the pins.
`define SAME(path) assert (a.path == b.path);
always @* if (reset_done) begin
    // Timer, pad synchronizers and registered pins.
    `SAME(cycle)
    `SAME(pads.input_meta) `SAME(pads.input_sync)
    assert (pins_a == pins_b);

    // Program-store responses and all resettable core state.
    `SAME(fetch_rsp_valid) `SAME(fetch_rsp_fault) `SAME(fetch_instruction)
    `SAME(core.started) `SAME(core.fault_pending) `SAME(core.rr_next) `SAME(core.redirect)
    `SAME(core.fetch_live) `SAME(core.fetch_ctx) `SAME(core.fetch_overflow)
    `SAME(core.active) `SAME(core.stamp_valid) `SAME(core.guard_open)
    `SAME(core_faulted) `SAME(core_fault_ctx) `SAME(core_fault_pc) `SAME(core_fault_cause)

    // Host state. A reply's context matters only while gathering or releasing words.
    `SAME(host.cs_prev) `SAME(host.sck_prev) `SAME(host.rx_live) `SAME(host.tx_live)
    `SAME(host.launched) `SAME(host.have_config) `SAME(host.have_data) `SAME(host.stop_pending)
    `SAME(host.rx_index) `SAME(host.rx_length) `SAME(host.rx_bit) `SAME(host.rx_shift)
    `SAME(host.rx_bad_length) `SAME(host.rx_overrun) `SAME(host.opcode)
    `SAME(host.rx_crc) `SAME(host.received_crc) `SAME(host.word_low)
    `SAME(host.word_phase) `SAME(host.word_index) `SAME(host.payload_words)
    `SAME(host.build_reply) `SAME(host.gather) `SAME(host.deferred_pop)
    if (a.host.gather != 0 || a.host.deferred_pop != 0) begin `SAME(host.reply_ctx) end
    `SAME(host.reply_status) `SAME(host.reply_length) `SAME(host.crc_index)
    `SAME(host.reply_body) `SAME(host.reply_crc) `SAME(host.tx_seen) `SAME(host.tx_pos)
    `SAME(host_ready) `SAME(load_active) `SAME(image_valid) `SAME(word_count) `SAME(start)
    `SAME(enable_ctx) `SAME(entry0) `SAME(entry1) `SAME(owner0) `SAME(owner1) `SAME(open_drain)
    `SAME(prog_write_valid) `SAME(prog_write_index) `SAME(prog_write_word)

    `SAME(drive.live) `SAME(capture.previous)

    // Wrapper interfaces. The store and FIFOs qualify reads internally.
    `SAME(host_miso) `SAME(flush) `SAME(pad_safe) `SAME(image_running)
    `SAME(fetch_req_valid) `SAME(fetch_pc)
    `SAME(drive_valid) `SAME(drive_ctx) `SAME(drive_deadline)
    `SAME(drive_mask) `SAME(drive_value) `SAME(drive_oe)
    `SAME(drive_credit) `SAME(drive_ready) `SAME(drive_reject) `SAME(drive_empty)
    `SAME(update_mask) `SAME(update_value) `SAME(update_oe)
    `SAME(capture_arm) `SAME(capture_consume) `SAME(capture_ctx) `SAME(capture_pin)
    `SAME(capture_mode) `SAME(capture_polarity) `SAME(capture_level) `SAME(capture_guarded)
    `SAME(capture_target) `SAME(capture_timeout) `SAME(capture_arm_reject) `SAME(capture_ready)
    `SAME(capture_bit) `SAME(capture_expired) `SAME(capture_stamp)
    `SAME(ingress_ready) `SAME(ingress_words) `SAME(ingress_pop)
    `SAME(egress_ready) `SAME(egress_push) `SAME(egress_word) `SAME(core_done)
end

for (genvar r = 0; r < 16; r++) begin : core_regs
    always @* if (reset_done) begin `SAME(core.regs[r]) end
end

for (genvar c = 0; c < 2; c++) begin : contexts
    always @* if (reset_done) begin
        `SAME(core.pc[c]) `SAME(core.ret0[c]) `SAME(core.ret1[c]) `SAME(core.depth[c])
        `SAME(core.saved_stamp[c]) `SAME(core.wait_target[c]) `SAME(core.wait_kind[c])
        `SAME(core.wait_rd[c]) `SAME(core.wait_op[c]) `SAME(core.wait_mode[c])
        `SAME(core.wait_mask[c]) `SAME(core.wait_value[c]) `SAME(core.wait_oe[c]) `SAME(core.wait_word[c])

        `SAME(capture.slot[c].state) `SAME(capture.slot[c].guard_open)
        if (a.capture.slot[c].state == 1) begin
            `SAME(capture.slot[c].mode) `SAME(capture.slot[c].polarity) `SAME(capture.slot[c].pin)
            `SAME(capture.slot[c].level) `SAME(capture.slot[c].deadline) `SAME(capture.slot[c].limit)
        end
        if (a.capture.slot[c].state == 2) begin
            `SAME(capture.slot[c].stamp) `SAME(capture.slot[c].sampled_bit) `SAME(capture.slot[c].expired)
        end

        `SAME(host.payload.context_fifo[c].in_head) `SAME(host.payload.context_fifo[c].in_tail)
        `SAME(host.payload.context_fifo[c].eg_head) `SAME(host.payload.context_fifo[c].eg_tail)
        `SAME(host.payload.context_fifo[c].in_used) `SAME(host.payload.context_fifo[c].eg_used)
        `SAME(host.payload.context_fifo[c].staged)
    end
    for (genvar j = 0; j < 8; j++) begin : fifo_slots
        wire [2:0] in_offset = j[2:0] - a.host.payload.context_fifo[c].in_head;
        wire [2:0] eg_offset = j[2:0] - a.host.payload.context_fifo[c].eg_head;
        always @* if (reset_done) begin
            if ({1'b0, in_offset} < a.host.payload.context_fifo[c].in_used +
                                    {1'b0, a.host.payload.context_fifo[c].staged}) begin
                `SAME(host.payload.context_fifo[c].ingress[j])
            end
            if ({1'b0, eg_offset} < a.host.payload.context_fifo[c].eg_used) begin
                `SAME(host.payload.context_fifo[c].egress[j])
            end
        end
    end
end

for (genvar j = 0; j < 4; j++) begin : drive_slots
    always @* if (reset_done && a.drive.live[j]) begin
        `SAME(drive.due_at[j]) `SAME(drive.mask[j]) `SAME(drive.value[j]) `SAME(drive.oe[j])
    end
end

for (genvar j = 0; j < 9; j++) begin : host_bytes
    // A byte written by this receive frame can affect a valid request.
    always @* if (reset_done && a.host.rx_live && a.host.opcode != 2 &&
                  a.host.rx_index > 3+j && a.host.rx_length > j && !a.host.rx_bad_length) begin
        `SAME(host.body[j])
    end
end

always @* if (reset_done) begin
    `SAME(host.program_fresh.prefix)
    assert (a.host.program_fresh.past_reset && b.host.program_fresh.past_reset);
    assert (a.host.payload.fifo0.past_reset && b.host.payload.fifo0.past_reset);
    assert (a.host.payload.fifo1.past_reset && b.host.payload.fifo1.past_reset);
    // Only a live request or reply may control the host-side FIFO transaction.
    assert (!(a.host.rx_live && (a.host.tx_live || a.host.build_reply || a.host_ready || a.host.stop_pending)));
    if (a.host.rx_live && a.host.payload_words != 0) begin
        assert (a.host.opcode == 9 && !a.host.rx_bad_length && a.host.payload_words <= 4);
        assert (a.host.rx_index >= 9'd4 + {5'b0, a.host.payload_words, 1'b0});
        assert (a.host.rx_length >= 9'd1 + {5'b0, a.host.payload_words, 1'b0});
    end
    if (a.host.rx_live && a.host.rx_index >= 3 && !a.host.rx_bad_length) assert (a.host.rx_length <= 384);
end

for (genvar j = 0; j < 128; j++) begin : program_words
    always @* if (reset_done && j < a.host.program_fresh.prefix) begin
        `SAME(store.words[j])
    end
end
`undef SAME
