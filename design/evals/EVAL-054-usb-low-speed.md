# EVAL-054 — Low-speed USB SETUP handshake on frozen RTL
- Status: done
- Traces to: REQ-PROTO-006, BLK-CORE
- Compares: One fixed digital SETUP transaction, clock offsets and negative controls
- Model: USB host fixture and pin-level Icarus RTL simulation

Exploration only. Load one USB low-speed device probe over the normal SPI
loader and exercise it on unchanged RTL. Measure image size and digital ACK
timing. This is not USB acceptance or electrical verification.

## Method

The host fixture independently builds a SETUP token for address 0, endpoint 0,
and a DATA0 packet with `80 06 00 01 00 00 08 00` (GET_DESCRIPTOR, first eight
bytes of the device descriptor). It generates PID complements, CRC-5, CRC-16,
NRZI, stuffing and end-of-packet line states. The program compares fixed raw
D− samples and checks both pins at end of packet. It does not decode general
packets or calculate CRC on chip. The selected packets contain no stuff bits.

The test checks both output pins and their enables for the whole ACK and pad
release. It measures the reply from the DATA0 end-of-packet SE0-to-J transition
to the ACK's first K. The conservative digital window is 2 to 6.5 bit times
(USB 2.0 sections 7.1.18 and 8.7.2, detachable cable limit). See the
[USB-IF specification](https://www.usb.org/document-library/usb-20-specification).
Clock offsets are quantized to ASIC clock edges. This does not model subcycle
phase, electrical levels, edge skew, or metastability.

## Results

The probe used **58 of 128 instruction words** and one context. At nominal
speed it replied after **162 ASIC clocks (2.70 µs, 4.05 USB bit times)**.
Both pins matched the expected ACK waveform and released after its end of
packet. The probe stayed silent for a bad CRC, a token addressed elsewhere,
a different valid DATA0 payload, and a malformed end of packet.

| Host bit-period offset | ACKs across two rounding phases | Delay (ASIC clocks) |
|---|---:|---:|
| 0% | 2/2 | 162 |
| −0.2% | 2/2 | 169–170 |
| +0.2% | 2/2 | 154–155 |
| −0.5% | 1/2 | 181 |
| +0.5% | 2/2 | 142–143 |
| −1.0%, +1.0%, −1.5%, +1.5% | 0/2 at each offset | No reply |

See the [raw measurements](EVAL-054/measurements.json) and
[Icarus result](../../test/usb-ls-eval/results.xml). A nominal ACK proves
the timed-I/O path can handle this one waveform without changing the RTL.
Sampling each packet from a single start timestamp accumulates drift. Try
resynchronizing on transitions and receiving a second valid payload before
considering new RTL. No enumeration, contention with the other context,
gate-level replay, board bring-up, or USB compliance was tested.

## Reproduce

RTL matched `g6-verified` commit `462147637656dacdebe913abccf96f3ecc5dda9b`.
Use the software and test in the TASK-126 commit. Git blob IDs: fixture
`28164ee5defce56f7a479f326f6c7b7d9c9c9909`, assembly
`b1ddaf5c54d6fa1d3410996afd7cb87f1660904e`, test
`9de78b28ece002b019257862681b237b18855b0b`.

```sh
git diff --exit-code g6-verified -- src
mkdir -p runs/usb-ls-g6
bash scripts/sim.sh SIM=icarus COCOTB_TEST_MODULES=test_usb_ls_probe \
  COCOTB_PLUSARGS=+NO_WAVES SIM_BUILD=../runs/usb-ls-g6/sim \
  COCOTB_RESULTS_FILE=../runs/usb-ls-g6/results.xml
```

The test writes the measurements to `test/sim_build/usb_ls_measurements.json`.
