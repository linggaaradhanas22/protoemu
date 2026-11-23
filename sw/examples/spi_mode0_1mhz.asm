# SPDX-License-Identifier: Apache-2.0
# SPI controller, mode 0, 1 MHz, 16-bit exchange on pads 0-3.
.owners 0x0b
.open_drain 0
.entry 0

    host_get r1
    save_now
    set r2, 0
    set r4, 16
    pad p0, 0, 1, 16
    addoff 32
bit:
    shift_pair r1, p1, p3, 0, 0
    pad p3, 1, 1, 30
    cap p2, r2, 1, 33
    addoff 60
    loop r4, bit
    pad p3, 0, 1, 0
    pad p0, 1, 1, 8
    fence 9
    host_put r2
    halt
