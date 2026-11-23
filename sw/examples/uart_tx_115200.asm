# SPDX-License-Identifier: Apache-2.0
# UART transmit, 115200 baud, 8N1, LSB first on pad 5.
.owners 0x20
.open_drain 0
.entry 0

    host_get r5
    save_now
    addoff 64
frame:
    host_get r1
    pad p5, 0, 1, 0
    addoff 521
    set r4, 8
bit:
    shift_pin r1, p5, 0, 1
    addoff 521
    loop r4, bit
    pad p5, 1, 1, 0
    addoff 521
    loop r5, frame
    fence 0
    halt
