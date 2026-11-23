// SPDX-License-Identifier: Apache-2.0
// TEST-SYS-002: Track which unreset storage can be read after reset.
`default_nettype none

// The guided chip proof can assume only the lemmas proved by the standalone jobs.
`ifdef RESET_USE_LEMMAS
`define FRESHNESS assume
`else
`define FRESHNESS assert
`endif

module written_prefix (
    input wire clk, rst_n, write_en,
    input wire [6:0] index,
    output reg [7:0] prefix = 0,
    output reg past_reset = 0
);
    always @(posedge clk) begin
        if (!rst_n) begin
            past_reset <= 1;
            prefix <= 0;
        end else if (write_en && {1'b0, index} == prefix) begin
            prefix <= prefix + 1'b1;
        end
    end
endmodule

// A complete image must publish only a prefix of words rewritten since reset.
module program_freshness (
    input wire clk, rst_n, load_active, running, image_valid, prog_write_valid,
    input wire rx_live, rx_bad_length, have_data, stop_pending,
    input wire [6:0] prog_write_index, word_index,
    input wire [1:0] word_phase,
    input wire [7:0] word_count, opcode,
    input wire [8:0] rx_index, rx_length, image_bytes
);
    wire [7:0] prefix;
    wire past_reset;
    wire [8:0] bytes_seen = rx_index - 9'd3;
    wire [8:0] body_seen = bytes_seen < image_bytes ? bytes_seen : image_bytes;
    wire [8:0] index_bytes = {1'b0, word_index, 1'b0} + {2'b0, word_index};
    wire [8:0] written_bytes = {prefix, 1'b0} + {1'b0, prefix};
    wire [8:0] pending_bytes = prog_write_valid ? 9'd3 : 9'd0;
    written_prefix tracker(clk, rst_n, prog_write_valid && load_active && !running && !image_valid,
                           prog_write_index, prefix, past_reset);

    always @* if (past_reset) begin
        `FRESHNESS (prefix <= 128 && word_count <= 128);
        `FRESHNESS (!stop_pending || !rx_live);
        if (rx_live && rx_index < 3) `FRESHNESS (word_index == 0 && word_phase == 0);
        if (have_data || image_valid) `FRESHNESS (word_count <= prefix);
        if (prog_write_valid) begin
            `FRESHNESS (rx_live && load_active && !have_data && !running);
            `FRESHNESS ({1'b0, prog_write_index} <= prefix);
        end
        if (rx_live && load_active && !have_data && opcode == 2 && rx_index >= 3 &&
            !rx_bad_length && rx_length == image_bytes) begin
            `FRESHNESS (index_bytes + {7'b0, word_phase} == (body_seen == 384 ? 9'd0 : body_seen));
            `FRESHNESS (word_phase < 3);
            `FRESHNESS ({1'b0, written_bytes} + {1'b0, pending_bytes} + {8'b0, word_phase} >= {1'b0, body_seen});
            if (prog_write_valid) begin
                `FRESHNESS (word_index == prog_write_index + 7'd1);
                `FRESHNESS (word_phase == 0 && rx_index <= 9'd387);
                `FRESHNESS (bytes_seen == body_seen);
            end
        end
    end
endmodule

`ifndef RESET_USE_LEMMAS
module store_freshness (
    input wire clk, rst_n, load_active, running, image_valid, prog_write_valid,
    input wire fetch_req_valid, fetch_rsp_valid, fetch_rsp_fault,
    input wire [6:0] prog_write_index, fetch_pc,
    input wire [7:0] word_count,
    input wire [23:0] prog_write_word, fetch_instruction,
    input wire [23:0] words [0:127]
);
    wire write_en = prog_write_valid && load_active && !running && !image_valid;
    wire [7:0] prefix;
    wire past_reset;
    written_prefix tracker(clk, rst_n, write_en, prog_write_index, prefix, past_reset);

    // A symbolic address checks the same property for all 128 words.
    reg [6:0] watched;
    reg written;
    reg [23:0] latest;
    reg pending = 0;
    reg [23:0] expected;
    wire watched_fetch = past_reset && rst_n && fetch_req_valid && running && image_valid && !load_active &&
                         {1'b0, fetch_pc} < word_count && fetch_pc == watched;
    always @(posedge clk) begin
        if (!rst_n) begin
            watched <= fetch_pc;
            written <= 0;
        end
        else if (write_en && prog_write_index == watched) begin
            written <= 1;
            latest <= prog_write_word;
        end
        pending <= watched_fetch;
        if (watched_fetch) expected <= latest;
    end

    always @* if (past_reset) begin
        // Discharged by program_freshness using the same write signals and prefix rule.
        if (image_valid) assume (word_count <= prefix);
        if ({1'b0, watched} < prefix) assert (written);
        if (written) assert (words[watched] == latest);
        if (watched_fetch) assert (written);
        if (pending) assert (fetch_rsp_valid && !fetch_rsp_fault && fetch_instruction == expected);
    end
endmodule

bind program_store store_freshness store_fresh (
    .clk(clk), .rst_n(rst_n), .load_active(load_active), .running(running), .image_valid(image_valid),
    .prog_write_valid(prog_write_valid), .fetch_req_valid(fetch_req_valid), .fetch_pc(fetch_pc),
    .fetch_rsp_valid(fetch_rsp_valid), .fetch_rsp_fault(fetch_rsp_fault), .fetch_instruction(fetch_instruction),
    .prog_write_index(prog_write_index), .prog_write_word(prog_write_word), .word_count(word_count), .words(words)
);
`endif

bind host_loader program_freshness program_fresh (
    .clk(clk), .rst_n(rst_n), .load_active(load_active), .running(running), .image_valid(image_valid),
    .prog_write_valid(prog_write_valid), .prog_write_index(prog_write_index), .word_count(word_count),
    .rx_live(rx_live), .rx_bad_length(rx_bad_length), .have_data(have_data),
    .stop_pending(stop_pending), .word_index(word_index), .word_phase(word_phase), .opcode(opcode),
    .rx_index(rx_index), .rx_length(rx_length), .image_bytes(image_bytes)
);

module fifo_freshness (
    input wire clk, rst_n, clear, write_one, stage_one, last_word, eg_push,
    input wire [2:0] in_head, in_tail, eg_head, eg_tail, staged, stage_addr, commit_addr, peek_addr,
    input wire [3:0] in_used, eg_used,
    input wire [1:0] host_peek
);
    reg [7:0] in_written, eg_written;
    reg past_reset = 0;
    always @(posedge clk) begin
        if (!rst_n) past_reset <= 1;
        if (!rst_n || clear) begin
            in_written <= 0;
            eg_written <= 0;
        end else begin
            if (write_one) in_written[in_tail] <= 1;
            else if (stage_one) in_written[stage_addr] <= 1;
            else if (last_word) in_written[commit_addr] <= 1;
            if (eg_push) eg_written[eg_tail] <= 1;
        end
    end

    always @* if (past_reset) begin
        `FRESHNESS (staged <= 4 && {1'b0, in_used} + {2'b0, staged} <= 8);
        `FRESHNESS (eg_used <= 8);
        `FRESHNESS (in_tail == 3'(in_head + in_used));
        `FRESHNESS (eg_tail == 3'(eg_head + eg_used));
        if (in_used != 0) `FRESHNESS (in_written[in_head]);
        if ({2'b0, host_peek} < eg_used) `FRESHNESS (eg_written[peek_addr]);
    end

    // Strengthen induction with every committed or staged slot, not only the head.
    for (genvar j = 0; j < 8; j++) begin : live_slot
        wire [2:0] in_offset = j[2:0] - in_head;
        wire [2:0] eg_offset = j[2:0] - eg_head;
        always @* if (past_reset) begin
            if ({1'b0, in_offset} < in_used + {1'b0, staged}) `FRESHNESS (in_written[j]);
            if ({1'b0, eg_offset} < eg_used) `FRESHNESS (eg_written[j]);
        end
    end
endmodule

// Bind the monitor to each concrete context; the same host controls both.
bind host_payload fifo_freshness fifo0 (
    .clk(clk), .rst_n(rst_n), .clear(clear), .host_peek(host_peek),
    .write_one(context_fifo[0].write_one), .stage_one(context_fifo[0].stage_one),
    .last_word(context_fifo[0].last_word), .eg_push(context_fifo[0].eg_push),
    .in_head(context_fifo[0].in_head), .in_tail(context_fifo[0].in_tail), .in_used(context_fifo[0].in_used),
    .eg_head(context_fifo[0].eg_head), .eg_tail(context_fifo[0].eg_tail), .eg_used(context_fifo[0].eg_used),
    .staged(context_fifo[0].staged), .stage_addr(context_fifo[0].stage_addr),
    .commit_addr(context_fifo[0].commit_addr), .peek_addr(context_fifo[0].peek_addr)
);
bind host_payload fifo_freshness fifo1 (
    .clk(clk), .rst_n(rst_n), .clear(clear), .host_peek(host_peek),
    .write_one(context_fifo[1].write_one), .stage_one(context_fifo[1].stage_one),
    .last_word(context_fifo[1].last_word), .eg_push(context_fifo[1].eg_push),
    .in_head(context_fifo[1].in_head), .in_tail(context_fifo[1].in_tail), .in_used(context_fifo[1].in_used),
    .eg_head(context_fifo[1].eg_head), .eg_tail(context_fifo[1].eg_tail), .eg_used(context_fifo[1].eg_used),
    .staged(context_fifo[1].staged), .stage_addr(context_fifo[1].stage_addr),
    .commit_addr(context_fifo[1].commit_addr), .peek_addr(context_fifo[1].peek_addr)
);

`undef FRESHNESS
`default_nettype wire
