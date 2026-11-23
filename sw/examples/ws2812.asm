# SPDX-License-Identifier: Apache-2.0
# WS2812 output on pad 0; two pixel words from the host.
.owners 0x01
.open_drain 0
.entry 0

    host_get r5
    save_now
    addoff 16
word:
    host_get r1
    set r4, 16
bit:
    pad p0, 1, 1, 0
    shift_pin r1, p0, 18, 0
    pad p0, 0, 1, 51
    addoff 75
    loop r4, bit
    loop r5, word
    addoff 16383
    addoff 1617
    fence 0
    halt
