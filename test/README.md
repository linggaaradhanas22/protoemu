# Protoemu RTL tests

The bench uses [cocotb](https://docs.cocotb.org/en/stable/) to test the individual RTL blocks and the Tiny Tapeout wrapper.

## How to run

From the repository root in WSL:

```sh
bash scripts/sim.sh
```

Run the pin smoke test, directed stop cases, or shared-issue contention test individually:

```sh
bash scripts/sim.sh COCOTB_TEST_FILTER=test_pin_load_run_smoke
bash scripts/sim.sh COCOTB_TEST_FILTER=test_load_run_stop_boundary
bash scripts/sim.sh COCOTB_TEST_FILTER=test_shared_issue_deadlines
```

The smoke test uses only external pins, with a 60 MHz chip clock and 1 MHz host SPI. The RTL-only tests use a faster host SPI stimulus and observe internal handshakes. The contention test compares pin and capture traces with the G4 model and seeds the cycle counter to reach wrap quickly. These tests do not measure board SPI margins or exercise production firmware.

To run gate-level simulation, first harden the current wrapper and copy its gate-level netlist to `gate_level_netlist.v` in this directory. Gate-level simulation runs the pin-only smoke test, not the RTL-only tests.

Then run:

```sh
cd test
make -B GATES=yes
```

If you wish to save the waveform in VCD format instead of FST format, edit tb.v to use `$dumpfile("tb.vcd");` and then run:

```sh
make -B FST=
```

This will generate `tb.vcd` instead of `tb.fst`.

## How to view the waveform file

Using GTKWave

```sh
gtkwave tb.fst tb.gtkw
```

Using Surfer

```sh
surfer tb.fst
```
