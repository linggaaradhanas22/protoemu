# EVAL-052 — Verify the timing-passing CHG-029 layout
- Status: running
- Traces to: SPEC-PHY-001, SPEC-RST-001, BLK-CORE, BLK-PROGRAM
- Compares: EVAL-051's exact routed candidate against physical sign-off and regression checks
- Model: LibreLane 3.1.0.dev4, IHP 8×4, Magic, Netgen, cocotb, Icarus Verilog, Verilator

Continue from the saved 16.6666 ns STA checkpoint. Do not place or route again. Run Magic DRC, Netgen LVS, and the flow's electrical checkers. Keep the verification results separate from the released RTL and template settings. Run the full RTL suite against `c4779f4` and run pin-level tests on the exact routed netlist. The RTL suite uses the footprint assertion from `cb6324c` and the exact candidate's STA metrics in a separate sandbox.

The original routed database, logical netlist, and SPEF are identified by [their SHA-256 checksums](EVAL-052/candidate.sha256). Paths in that file are relative to `fetch-resize.Pl3oz4/run/final/`.

```sh
source scripts/env.sh
base="$HOME/protoemu-chg029.gt9ZO0/runs/chg029"
period="$BUILD_DIR/chg029/fetch-resize.Pl3oz4/period.XWwfZK"
bash design/evals/EVAL-052/verify.sh physical "$base" "$period"
bash design/evals/EVAL-052/verify.sh rtl-short "$base" "$period"
bash design/evals/EVAL-052/verify.sh rtl-rc5 "$base" "$period"
bash design/evals/EVAL-052/verify.sh rtl-uart "$base" "$period"
bash design/evals/EVAL-052/verify.sh gates "$base" "$period"
```

## Physical checks

The physical continuation (`physical.826hXz`) completed Magic and KLayout stream-out and reached Magic DRC. It hit the 40-minute limit during Magic DRC and exited 137 after the kill grace period. The DRC log was empty and the step did not produce a completed result. The flow did not reach Netgen LVS or the post-DRC electrical checkers. This is an incomplete run, not a DRC failure or pass. The prior OpenROAD routing DRC result still stands.

## Electrical review

All seven max-slew violations are slow-corner mux select inputs on `net397`, driven by one `sg13cmos5l_buf_1` instance, `fanout397`. The worst transition is 2.601868 ns against a 2.507400 ns limit. This same buffer has the largest capacitance overage: 0.403592 pF against 0.300000 pF at the fast corner. All capacitance violations are on `sg13cmos5l_buf_1` outputs: 51 fast, 44 typical, and 42 slow. There are 344 max-fanout violations per corner, down from 348 on standard CHG-029. See the [pin and net report](EVAL-052/electrical.txt).

```sh
python3 design/evals/EVAL-052/electrical.py "$period/01-openroad-stapostpnr" \
  "$BUILD_DIR/chg029/fetch-resize.Pl3oz4/run"/final/nl/*.nl.v
```

## Gate-level simulation method

The installed IHP Verilog models drive flop primitives with delayed inputs that Icarus does not drive when it ignores timing checks. The unmodified model run returned unknown pin values after reset. The retry drives those inputs directly in a temporary, zero-delay model copy. It does not change the netlist, PDK installation, or STA. The gate-level run selects pin-only tests; the full RTL run covers tests that need hierarchical probes or RTL-only fixtures.

The gate-level retry (`gates.YsSLva`) passed the pin-only load/run smoke test. The external pin test (`TEST-SYS-014`) later observed an unknown `uio_out` value during the pad-rotation sequence. The retry timed out partway through UART TX, so it is not a passing gate regression. To isolate the pin failure, run the same test and models on the two routed netlists:

```sh
bash design/evals/EVAL-052/verify.sh baseline-pins "$base" "$period"
bash design/evals/EVAL-052/verify.sh gates-pins "$base" "$period"
python3 design/evals/EVAL-052/compare_netlists.py "$base"/final/nl/*.nl.v \
  "$BUILD_DIR/chg029/fetch-resize.Pl3oz4/run"/final/nl/*.nl.v \
  design/evals/EVAL-051/standard-top120-buf4.swaps
```

The structural comparison found 41,365 matching logical instances, including pin connectivity, after normalizing the 100 specified buffer swaps and excluding antenna diodes and unconnected fillers and decaps. Non-instance Verilog also matched. This does not explain the unknown output or substitute for the pin test or LVS.

The isolated candidate run (`gates-pins.RuhOzB`) and the standard-netlist control (`baseline-pins.lGorR9`) both failed `TEST-SYS-014` at 642716.67 ns with seed 1796368754. Both used Icarus 12.0 and the same test and model-preparation procedure. In each case the test could not convert `uio_out` to an integer during pad rotation because at least one bit was unknown. The failure is not specific to the buffer swaps in this simulation. The result does not distinguish a model issue from a shared netlist behavior. Keep the failure open and preserve the routed candidate.

## RTL regression retries

The first Icarus run (`rtl.AndX2j`) passed the first seven tests and timed out in the UART RX tolerance sweep. The Verilator rerun (`rtl.2QpKsK`) passed that sweep, but failed the untouched-instance assertion in `TEST-SYS-003`: the test expects an undriven clock and reset to be unknown, while Verilator resolves them. Icarus passed that same assertion and test. The Verilator run then timed out during the RC5 test. The revised commands split coverage between Icarus for 29 tests and Verilator for the UART RX tolerance sweep, as recommended for that sweep in `test/README.md`. Neither timed-out run counts as a complete regression.

The dedicated Verilator job (`rtl-uart.L4YkVj`, seed 1796368887) passed `test_uart_rx_tolerance` with exit status 0. All 810 baud-error and start-phase combinations passed, 162 at each of the five baud rates. This is the UART portion of the split RTL regression, not a gate-level result or a full regression pass.

The 29-test Icarus job (`rtl.PTW7vp`) logged 15 passes, including the RTL pad test and the untouched-instance reset test, before hitting the 35-minute limit in the RC5 benchmark. It exited 124. RC5 logged an intermediate result but did not report a test pass. The job did not write `results.xml`, and the remaining 13 tests did not start. No assertion failure was logged in this run. A follow-up should run RC5 separately from the shorter tests so a timeout cannot block their results.

The follow-up (`rtl-rc5.83J6ot`) ran the unchanged RC5 test, including its timer-wrap case, alone on Verilator with a 60-minute cap. A separate Icarus job (`rtl-short.hOHHOO`) ran the other 28 tests, excluding only RC5 and the already-passed UART RX sweep. The first Icarus launch stopped before executing any tests because Make expanded the regex end anchor. Using Python's `\Z` anchor fixed the filter.

The Icarus retry passed all 28 selected tests in 606.87 s (seed 1796371395, exit 0). The job's `test/results.xml` confirms that only RC5 and the UART RX sweep were filtered out. The RTL pad-interface test passed, and `test_routed_timing` passed using the candidate's saved extracted metrics.

The standalone RC5 test passed in 1303.79 s (seed 1796371386, exit 0). It reported both frames in each case, with and without timer wrap, with a minimum margin of 26,669 clocks in both cases. The three split `test/results.xml` files account for 30 distinct passing checks with no uncovered cases. This completes the RTL regression and saved-metrics timing check for the candidate, not gate-level or physical sign-off.
