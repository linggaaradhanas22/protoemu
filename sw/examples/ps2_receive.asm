# SPDX-License-Identifier: Apache-2.0
# PS/2 host-to-device receiver: three 11-bit frames on clock p6 and data p7.
# Each frame is start 0, eight data bits LSB first, odd parity and stop 1.
# The device only listens; both lines stay released.
.owners 0x00
.open_drain 0
.entry 0
    set r5, 3
frame:
    set r1, 0
    set r3, 0
    edge_save p6, 0
    cap p7, r2, 0, 8
    jnz r2, bad
    edge_save p6, 0
    cap p7, r2, 0, 8
    xor r3, r2
    jnz r2, d0
    jump d0e
d0:
    add r1, 1
d0e:
    edge_save p6, 0
    cap p7, r2, 0, 8
    xor r3, r2
    jnz r2, d1
    jump d1e
d1:
    add r1, 2
d1e:
    edge_save p6, 0
    cap p7, r2, 0, 8
    xor r3, r2
    jnz r2, d2
    jump d2e
d2:
    add r1, 4
d2e:
    edge_save p6, 0
    cap p7, r2, 0, 8
    xor r3, r2
    jnz r2, d3
    jump d3e
d3:
    add r1, 8
d3e:
    edge_save p6, 0
    cap p7, r2, 0, 8
    xor r3, r2
    jnz r2, d4
    jump d4e
d4:
    add r1, 16
d4e:
    edge_save p6, 0
    cap p7, r2, 0, 8
    xor r3, r2
    jnz r2, d5
    jump d5e
d5:
    add r1, 32
d5e:
    edge_save p6, 0
    cap p7, r2, 0, 8
    xor r3, r2
    jnz r2, d6
    jump d6e
d6:
    add r1, 64
d6e:
    edge_save p6, 0
    cap p7, r2, 0, 8
    xor r3, r2
    jnz r2, d7
    jump d7e
d7:
    add r1, 128
d7e:
    edge_save p6, 0
    cap p7, r2, 0, 8
    xor r3, r2
    edge_save p6, 0
    cap p7, r2, 0, 8
    jnz r2, stop_ok
    jump bad
stop_ok:
    set r4, 1
    xor r3, r4
    jnz r3, bad
    host_put r1
    loop r5, frame
    halt
bad:
    set r1, 0xFFFF
    host_put r1
    halt
