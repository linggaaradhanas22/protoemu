# SPDX-License-Identifier: Apache-2.0
# UART receive, 115200 baud, 8N1, LSB first on pad 6.
.owners 0x00
.open_drain 0
.entry 0

    host_get r5
next:
    wait_save p6, 0, 0
    set r1, 0
    addoff 781
    set r4, 8
bit:
    cap p6, r1, 2, 0
    addoff 521
    loop r4, bit
    cap p6, r2, 0, 0
    jnz r2, good
    set r2, 256
    host_put r2
    halt
good:
    host_put r1
    loop r5, next
    halt
