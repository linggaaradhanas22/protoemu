# SPDX-License-Identifier: Apache-2.0
# I2C controller, Fast mode, write then repeated-START read on pads 6-7.
.owners 0xc0
.open_drain 0xc0
.entry 0

    host_get r1
    save_now
    addoff 16
    set r2, 0
    set r3, 0
    call start
    set r5, 40960
    call write5
    jnz r3, finish
    call write
    jnz r3, finish
    call write
    jnz r3, finish
    pad p7, 1, 1, 20
    call rise
    addoff 48
    call start
    set r5, 41216
    call write5
    jnz r3, finish
    call read
    pad p7, 0, 1, 20
    call rise
    call fall
    call read
    pad p7, 1, 1, 20
    call rise
    call fall
    host_put r2
finish:
    call stop
    host_put r3
    halt
start:
    pad p7, 0, 1, 0
    pad p6, 0, 1, 48
    addoff 48
    ret
stop:
    pad p7, 0, 1, 20
    call rise
    pad p7, 1, 1, 48
    fence 49
    ret
rise:
    pad p6, 1, 1, 94
    wait_save p6, 1, 94
    ret
fall:
    pad p6, 0, 1, 56
    addoff 56
    ret
write5:
    set r4, 8
w5bit:
    shift_pin r5, p7, 20, 0
    call rise
    call fall
    loop r4, w5bit
    jump ack
write:
    set r4, 8
wbit:
    shift_pin r1, p7, 20, 0
    call rise
    call fall
    loop r4, wbit
ack:
    pad p7, 1, 1, 20
    call rise
    cap p7, r3, 0, 14
    call fall
    ret
read:
    set r4, 8
rbit:
    pad p7, 1, 1, 20
    call rise
    cap p7, r2, 1, 14
    call fall
    loop r4, rbit
    ret
