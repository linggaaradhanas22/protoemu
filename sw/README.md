# Protoemu toolchain

The released toolchain turns example sources into host-loadable images.

See the [datasheet](../docs/info.md#how-to-test) for the UART transmit example and the [project report](../WRITEUP.md) for the complete RP2350 loading walkthrough.

## Build

From the repository root:

```sh
python3 sw/build.py                # writes sw/build/<name>.hex and <name>.json
python3 sw/build.py --out /tmp/im  # any other output directory
```

Python 3.11 or newer is the only dependency. Generated images are not tracked.

## Image format

`asm.py` writes one instruction per line as six hexadecimal digits of the
24-bit word, least-significant byte first inside the word. The matching `.json`
holds the load configuration: word count, entry PCs, output ownership masks and
the open-drain mask. Load it through the SPI loader as a `BEGIN` frame with that
configuration, a `DATA` frame with the words, and `COMMIT`, then `START`.

## Instruction set

The encoding is frozen to match `src/issue_core.v` (see
[CHG-016](../design/changes/CHG-016-frozen-encoding.md)). Bits 4..0 hold the
opcode; operands follow from bit 5, least-significant field first.

| Opcode | Mnemonic | Operands (field widths in bits) |
|---:|---|---|
| 0 | `halt` | - |
| 1 | `set` | `Rd` 3, immediate 16 |
| 2 | `add` | `Rd` 3, signed immediate 15 |
| 5 | `cap` | pin 3, `Rd` 3, mode 2, delay 9 |
| 6 | `wait_to` | pin 3, level 1, delay 9, `Rt` 3 |
| 7 | `call` | target 7 |
| 8 | `ret` | - |
| 9 | `loop` | `Rd` 3, target 7 |
| 10 | `jnz` | `Rd` 3, target 7 |
| 11 | `jump` | target 7 |
| 14 | `fence` | delay 9 |
| 15 | `save_now` | - |
| 16 | `addoff` | signed offset 15 |
| 17 | `wait_save` | pin 3, level 1, delay 9 |
| 18 | `pad` | pin 3, value 1, enable 1, delay 9 |
| 19 | `pad2` | pin 3, value 1, enable 1, pin 3, value 1, enable 1, delay 9 |
| 20 | `shift_pin` | `Rd` 3, pin 3, delay 9, order 1 (0 MSB, 1 LSB) |
| 21 | `shift_pair` | `Rd` 3, pin 3, pin 3, level 1, delay 9 |
| 22 | `drivev` | `Rd` 3, enable mask 8, delay 8 |
| 23 | `host_get` | `Rd` 3 |
| 24 | `host_put` | `Rd` 3 |
| 25 | `edge_save` | pin 3, polarity 2 |
| 26 | `edge_delta` | pin 3, polarity 2, `Rd` 3 |
| 27 | `shr` | `Rd` 3, amount 4 |
| 28 | `addoff_r` | `Rd` 3 |
| 29 | `xor` | `Rd` 3, `Rs` 3 |
| 30 | `ult` | `Rd` 3, immediate 16 |
| 31 | `mov` | `Rd` 3, `Rs` 3 |

Registers are written `r0`..`r15`: `r0`..`r7` are context 0 and `r8`..`r15`
context 1. Pins are `p0`..`p7`. Delays and offsets are in 60 MHz cycles.

The [host loader contract](../design/05_microarch/BLK-HOST.md#unit-test-plan-and-rtl)
lists the command and reply status bytes also frozen by CHG-016.

## Sources

| File | Purpose |
|---|---|
| `examples/uart_tx_115200.asm` | UART transmit, 115200 baud, 8N1, pad 5 |
| `examples/uart_rx_115200.asm` | UART receive, 115200 baud, 8N1, pad 6 |
| `examples/spi_mode0_1mhz.asm` | SPI controller, mode 0, 1 MHz, pads 0-3 |
| `examples/i2c_fast_combined.asm` | I2C controller, Fast mode, repeated START, pads 6-7 |
| `examples/ws2812.asm` | WS2812 output, pad 0 |
| `examples/onewire.asm` | 1-Wire READ ROM, open-drain pad 0 |
| `examples/rc5.asm` | RC5 receive, pad 6 |
| `examples/ps2_receive.asm` | PS/2 host-to-device receive, clock on pad 6, data on pad 7 |

Directives: `.entry <label|number>` (repeatable), `.owners <mask0>, <mask1>`,
`.open_drain <mask>`. `#` starts a comment.
