## How it works

Protoemu runs short programs that generate or observe digital protocols. An external host loads 24-bit instructions over SPI into a volatile program store. Two execution contexts share the instruction engine. Separate timed I/O logic applies output changes and samples pins using the 60 MHz chip clock, so the host does not have to service each pin transition.

Programs choose which of the eight bidirectional pads to use. The load configuration assigns output ownership and selects push-pull or open-drain drive. The repository includes UART, SPI and I2C examples. The SPI loader uses dedicated pins and does not take any of the programmable pads.

## How to test

To test in simulation, install the dependencies listed in `test/requirements.txt`. From `test/`, run `make COCOTB_TEST_FILTER=test_pin_load_run_smoke` with Icarus Verilog. The test drives the Tiny Tapeout ports, checks a timed pad output and a payload reply, and checks that `STOP` releases the pads.

The UART transmit example is a starting point for board bring-up. Its loading sequence has been checked in simulation; board wiring and timing are not yet verified.

1. From the repository root, run `python3 sw/asm.py sw/examples/uart_tx_115200.asm -o sw/build/uart_tx_115200.hex`. Use the generated `.hex` for the program words and the matching `.json` for the load configuration.
2. Connect the host as shown below. Supply the 60 MHz clock and keep the design selected. With `CS_N` high and `SCK` low, hold `rst_n` low for at least four rising clock edges. After releasing reset, leave `CS_N` high for at least 2 µs and check that `READY` is low.
3. Use SPI mode 0 at the intended 1 MHz host rate, most-significant bit first within each byte. Send `BEGIN`, one `DATA` frame containing the binary instruction words, and `COMMIT`. Wait for `READY` and read each reply in a separate SPI frame. Check that `COMMIT` returns `COMPLETE`.
4. For one UART byte, send two `WRITE` requests for context 0: first the count (`1`), then the byte (`0x55`). Send `START` and look for `0x55` on `uio[5]` at 115200 baud, 8N1. Send `STOP` when done. Reload the program after `STOP` or reset.

The [project repository](https://github.com/linggaaradhanas22/protoemu) links to the full RP2350 walkthrough, including framing, CRC and example payloads. The cocotb host model is a reference for firmware, not a ready-to-flash RP2350 image.

## External hardware

Use an RP2350 or equivalent SPI host, a shared ground and a UART receiver or logic analyzer for the example above. Use signal levels compatible with the Tiny Tapeout carrier. Provide external pull-ups when running programs that use open-drain outputs, such as I2C.

| Tiny Tapeout pin | Signal | Host or peer connection |
|---|---|---|
| `ui[0]` | `CS_N` | Active-low chip-select GPIO |
| `ui[1]` | `SCK` | SPI clock output |
| `ui[2]` | `MOSI` | SPI data output |
| `uo[3]` | `MISO` | SPI data input |
| `uo[4]` | `READY` | Reply-ready GPIO input |
| `uio[0]` to `uio[7]` | `PAD0` to `PAD7` | Protocol pins. The UART transmit example uses `uio[5]`. |

The other dedicated inputs are ignored and the other dedicated outputs are held low.
