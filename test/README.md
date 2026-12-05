# Protoemu RTL tests

The bench uses [cocotb](https://docs.cocotb.org/en/stable/) to test the individual RTL blocks and the Tiny Tapeout wrapper.

For the standard `test/Makefile` smoke test, follow the [repository quick start](../README.md#run-a-smoke-test). Test IDs and recorded results are in the [verification plan](../design/06_verif_plan.md).

## How to run

From the repository root in WSL:

```sh
bash scripts/sim.sh
```

Run an individual wrapper test:

```sh
bash scripts/sim.sh COCOTB_TEST_FILTER=test_pin_load_run_smoke
bash scripts/sim.sh COCOTB_TEST_FILTER=test_load_run_stop_boundary
bash scripts/sim.sh COCOTB_TEST_FILTER=test_shared_issue_deadlines
bash scripts/sim.sh COCOTB_TEST_FILTER=test_external_pin_interface
bash scripts/sim.sh COCOTB_TEST_FILTER=test_reset_state_independence
bash scripts/sim.sh COCOTB_TEST_FILTER=test_reload_without_retained_state
bash scripts/sim.sh COCOTB_TEST_FILTER=test_uart_tx_framing
bash scripts/sim.sh COCOTB_TEST_FILTER=test_uart_rx_readn_stream COCOTB_PLUSARGS=+NO_WAVES
bash scripts/sim.sh COCOTB_TEST_FILTER=test_spi_mode_matrix COCOTB_PLUSARGS=+NO_WAVES
bash scripts/sim.sh COCOTB_TEST_FILTER=test_i2c_bus_timing COCOTB_PLUSARGS=+NO_WAVES
bash scripts/sim.sh COCOTB_TEST_FILTER=test_i2c_transfers COCOTB_PLUSARGS=+NO_WAVES
bash scripts/sim.sh COCOTB_TEST_FILTER=test_baseline_examples_from_source COCOTB_PLUSARGS=+NO_WAVES
bash scripts/sim.sh COCOTB_TEST_FILTER=test_host_load_start_reload COCOTB_PLUSARGS=+NO_WAVES
bash scripts/sim.sh COCOTB_TEST_FILTER=test_host_timeouts_and_recovery COCOTB_PLUSARGS=+NO_WAVES
bash scripts/sim.sh COCOTB_TEST_FILTER=test_post_freeze_protocol COCOTB_PLUSARGS=+NO_WAVES

# The RX tolerance matrix needs a faster simulator than Icarus.
bash scripts/sim.sh SIM=verilator COCOTB_TEST_FILTER=test_uart_rx_tolerance COCOTB_PLUSARGS=+NO_WAVES
```

The smoke test and pad rotation matrix use only external pins, with a 60 MHz chip clock and 1 MHz host SPI. The precise release-edge cases use faster host SPI to place a frame close at a specific clock edge. The contention test observes internal handshakes, compares pin and capture traces with the G4 model, and seeds the cycle counter to reach wrap quickly. These tests do not measure board SPI margins or exercise production firmware.

The UART RX matrix takes longer than the other cases. Use a separate `COCOTB_RESULTS_FILE` under `test/sim_build` if you want to preserve existing results. The matrix uses faster host SPI between bursts; the continuous-stream case uses the specified 1 MHz host SPI while UART traffic is active. The SPI mode matrix compares the pad trace with the G4 reference and checks the pin timing with the independent SPI target.

The reset test compares the external pin trace from one cold instance and two warm states. Use the separate SymbiYosys harness for formal checks. Both RTL copies start with independently unconstrained state and receive identical pin inputs. Only the harness reset counter is initialized.

```sh
bash scripts/formal_reset.sh bounded    # 12-step BMC (includes four reset clocks)
bash scripts/formal_reset.sh convergence  # Prove the pins are known at reset edge four
bash scripts/formal_reset.sh unbounded  # Unbounded proof attempt, 120 s limit
```

The reset read checks use the Yosys slang frontend and Boolector induction:

```sh
bash scripts/formal_reset.sh program  # Published image length is covered by the written prefix
bash scripts/formal_reset.sh store    # A valid fetch returns the latest post-reset write
bash scripts/formal_reset.sh payload  # FIFO reads select only slots written since reset or clear
bash scripts/formal_reset.sh guided   # Reprove loader and FIFO lemmas, then retry the chip proof
bash scripts/formal_reset.sh compose  # Prove all post-reset pin outputs match by induction
```

The store proof assumes the written-prefix bound established by the loader proof. The `compose` command reruns the loader, FIFO and reset-convergence checks first. It proves equality of the block interfaces and of the live internal state as an inductive relation over both complete RTL copies. Program words outside the written prefix, nonlive FIFO entries, and inactive drive and capture data need not match. The pin outputs are asserted equal, not assumed equal.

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
