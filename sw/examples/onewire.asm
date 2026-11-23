# SPDX-License-Identifier: Apache-2.0
# 1-Wire reset, presence and READ ROM on open-drain pad 0.
.owners 0x01
.open_drain 0x01
.entry 0

    save_now
    addoff 16
    pad p0, 0, 1, 0
    addoff 16383
    addoff 13617
    pad p0, 1, 1, 0
    addoff 3744
    cap p0, r3, 0, 456
    jnz r3, absent
    addoff 16383
    addoff 9873
    set r1, 52224
    set r4, 8
cmd:
    pad p0, 0, 1, 0
    shift_pin r1, p0, 360, 0
    addoff 3900
    pad p0, 1, 1, 0
    addoff 300
    loop r4, cmd
    set r5, 8
byte:
    set r2, 0
    set r4, 8
rbit:
    pad p0, 0, 1, 0
    pad p0, 1, 1, 360
    addoff 384
    cap p0, r2, 2, 456
    addoff 3816
    loop r4, rbit
    host_put r2
    loop r5, byte
    halt
absent:
    set r2, 65535
    host_put r2
    halt
