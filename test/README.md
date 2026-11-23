# Protoemu RTL tests

The bench uses [cocotb](https://docs.cocotb.org/en/stable/) to test the individual RTL blocks and the Tiny Tapeout wrapper.

## How to run

From the repository root in WSL:

```sh
bash scripts/sim.sh
```

Run the nominal 60 MHz chip clock and 1 MHz SPI smoke test or the directed RTL boundary cases individually:

```sh
bash scripts/sim.sh COCOTB_TEST_FILTER=test_pin_load_run_smoke
bash scripts/sim.sh COCOTB_TEST_FILTER=test_load_run_stop_boundary
```

The nominal smoke test uses external pins only. The directed cases use a faster SPI stimulus to place a frame close on a specific clock edge and observe internal handshakes. They do not measure board SPI margins or exercise production firmware.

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
