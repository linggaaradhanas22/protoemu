# SPDX-License-Identifier: Apache-2.0
# EVAL-054: match one SETUP(0,0) and GET_DESCRIPTOR DATA0 at 40 cycles/bit.
# p0 is D-, p1 is D+. This matches stored NRZI samples, not arbitrary packets.
.entry 0
.owners 0x03, 0
.open_drain 0

    edge_save p0, 0
    addoff 20
    set r1, 0x5472
    call match16
    set r1, 0xaaa5
    call match16
    call match_eop

    edge_save p0, 0
    addoff 20
    set r1, 0x5428
    call match16
    set r1, 0xab15
    call match16
    set r1, 0x55aa
    call match16
    set r1, 0xaaaa
    call match16
    set r1, 0xb555
    call match16
    set r1, 0xcf64
    call match16
    call match_eop

    # Send NRZI SYNC and ACK PID. Schedule only paired pad changes.
    addoff 100
    pad2 p0, 0, 1, p1, 1, 1, 0
    pad2 p0, 1, 1, p1, 0, 1, 40
    pad2 p0, 0, 1, p1, 1, 1, 80
    pad2 p0, 1, 1, p1, 0, 1, 120
    pad2 p0, 0, 1, p1, 1, 1, 160
    pad2 p0, 1, 1, p1, 0, 1, 200
    pad2 p0, 0, 1, p1, 1, 1, 240
    pad2 p0, 1, 1, p1, 0, 1, 320
    pad2 p0, 0, 1, p1, 1, 1, 400
    pad2 p0, 1, 1, p1, 0, 1, 440
    addoff 480
    pad2 p0, 0, 1, p1, 1, 1, 40
    pad2 p0, 0, 1, p1, 0, 1, 160
    pad2 p0, 1, 1, p1, 0, 1, 240
    pad2 p0, 0, 0, p1, 0, 0, 280
    halt

match16:
    set r3, 16
match_bit:
    cap p0, r2, 1, 0
    addoff 40
    loop r3, match_bit
    xor r2, r1
    jnz r2, ignore
    ret

match_eop:
    set r2, 0
    set r4, 0
    set r3, 3
match_eop_bit:
    cap p0, r2, 1, 0
    cap p1, r4, 1, 10
    addoff 40
    loop r3, match_eop_bit
    add r2, -1
    jnz r2, ignore
    jnz r4, ignore
    ret

ignore:
    halt
