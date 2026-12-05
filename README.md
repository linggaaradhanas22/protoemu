# Protoemu: Programmable protocol emulator

[![GDS build](../../actions/workflows/gds.yaml/badge.svg)](../../actions/workflows/gds.yaml)
[![Datasheet build](../../actions/workflows/docs.yaml/badge.svg)](../../actions/workflows/docs.yaml)
[![RTL tests](../../actions/workflows/test.yaml/badge.svg)](../../actions/workflows/test.yaml)
[![FPGA build](../../actions/workflows/fpga.yaml/badge.svg)](../../actions/workflows/fpga.yaml)

Protoemu is a Verilog ASIC for the Jane Street × Tiny Tapeout competition, targeting an 8×4 tile area on IHP. A host loads a program over SPI, and the chip drives and samples eight programmable pins on its own 60 MHz clock. The same hardware runs the UART, SPI and I²C examples. Two program contexts share one instruction engine while scheduled pin operations run independently.

Read the [Tiny Tapeout datasheet source](docs/info.md) for the pinout and UART example. The [project report](WRITEUP.md) explains the architecture, trade-offs and verification evidence. Board bring-up and submission sign-off are still open; see the [project status](design/00_status.md).

## Run a smoke test

On Linux or WSL, install Python 3.11 or newer, `make` and Icarus Verilog. From the repository root:

```sh
python3 -m venv ~/ttsetup/venv
. ~/ttsetup/venv/bin/activate
python -m pip install -r test/requirements.txt
cd test
make COCOTB_TEST_FILTER=test_pin_load_run_smoke
python -m cocotb_tools.check_results results.xml
```

The test loads and starts a small image through the external pins, checks a timed output and a host payload reply, and verifies that `STOP` releases the pins. See the [test guide](test/README.md) for the full suite and gate-level runs.

## Find your way around

| Tiny Tapeout path | What to look for |
|---|---|
| [`info.yaml`](info.yaml) | Project metadata, top module, RTL file list and pin names |
| [`docs/info.md`](docs/info.md) | Datasheet source: how it works, how to test, and external hardware |
| [`src/`](src/) | Verilog RTL. Start with the [Tiny Tapeout wrapper](src/tt_um_linggaaradhanas22_protoemu.v). |
| [`test/`](test/README.md) | Cocotb testbench, Makefile and local test instructions |
| [`.github/workflows/`](.github/workflows/) | GDS, precheck, datasheet, RTL test and FPGA workflows |

Project-specific material lives alongside the template:

- [Programs and assembler](sw/README.md): build the examples and look up instruction encodings.
- [Design records](design/README.md): follow the numbered files, or find a task, journal entry or test by ID.
- [Simulation models](models/README.md) and [verification reports](reports/README.md): inspect the reference models and evidence.
- [Local setup](SETUP.md): configure the project's WSL tools for formal verification and hardening.

Based on the [Tiny Tapeout IHP Verilog template](https://github.com/TinyTapeout/ttihp-verilog-template). See the [license](LICENSE).
