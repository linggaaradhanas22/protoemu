# SPDX-License-Identifier: Apache-2.0
# RC5 receive on pad 6: two frames, then a 100-half-bit idle observation.
.owners 0x00
.open_drain 0
.entry 0

    set r5, 2
frame:
    edge_save p6, 0
    edge_delta p6, 1, r1
    jnz r2, bad
    mov r2, r1
    ult r2, 48000
    jnz r2, bad
    mov r2, r1
    ult r2, 59001
    jnz r2, init
    jump bad
init:
    mov r0, r1
    shr r0, 1
    set r3, 1
    set r4, 0
    set r7, 13
bit:
    cap p6, r3, 1, 0
    addoff_r r1
    cap p6, r4, 1, 0
    addoff_r r1
    loop r7, bit
    xor r4, r3
    set r2, 16383
    xor r4, r2
    jnz r4, bad
    mov r2, r3
    ult r2, 12288
    jnz r2, bad
    host_put r3
    fence 0
    loop r5, frame
    set r7, 100
tail:
    addoff_r r1
    loop r7, tail
    fence 0
    halt
bad:
    set r3, 65535
    host_put r3
    halt
