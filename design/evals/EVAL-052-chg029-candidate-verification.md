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

The independent LVS run (`netgen-lvs.XmuYMr`) reused that stream-out checkpoint. Magic reported zero illegal overlaps, and Netgen reported that the circuits match uniquely, with zero LVS errors, unmatched device, net, or pin counts, and property failures. The wrapper checks that the checkpoint and passing STA reference the same ODB, logical and powered netlists, DEF, and SPEF. The standalone Magic DRC run (`magic-drc.1j6YdK`) finished in 1 h 12 min 21 s with exit status 0 and `magic__drc_error__count=0`. The DRC and LVS outputs contain the same GDS (SHA-256 `6f08c8bb0517053990216300249accf4310b9c36a037b2470d25f9ea93005559`). Both outputs also match the recorded ODB, logical netlist, and SPEF hashes. Neither continuation changed the layout or reran timing.

```sh
stream="$BUILD_DIR/chg029/fetch-resize.Pl3oz4/physical.826hXz/05-odb-checkdesignantennaproperties/state_out.json"
bash design/evals/EVAL-052/verify.sh netgen-lvs "$base" "$period" "$stream"
bash design/evals/EVAL-052/verify.sh magic-drc "$base" "$period" "$stream"
```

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

### Focused pad trace

The trace on standard CHG-029 `c4779f4` (`baseline-trace.LE0yIS`, Icarus 12.0, seed 1796368754) reproduced the failure. The bench dumped the last 1.72 µs before the assertion without changing the netlist, cell models, or stimulus. The waveform remains in `test/pad-window.vcd` in the run directory.

| Time (ns) | Observation |
|---|---|
| 642416.666 | Before the capture arm edge, slot 0 deadline bits 13 and 14 and their flop D inputs `_01956_` and `_01957_` are `X`. |
| 642424.999 | Slot 0 enters `ARMED`. Both deadline bits remain `X`. |
| 642624.999 | The deadline/observation logic feeds `X` to the capture control net `net647`. |
| 642641.666 | Both capture state bits become `X`. |
| 642691.666 | `core.fault_pending` becomes `X`. Both pad vectors are still zero. |
| 642708.333 | On the next rising edge, `uio_out` becomes `xxxxx0xx` and `uio_oe` becomes `xxxxxxxx`. |

The two deadline D cones combine each old bit with its complement. With the observed side inputs at the arm edge, each cone reduces to `!(Q | !Q)`. The isolated test uses the original IHP combinational cell models. It produces `D13,D14=00` for each of the four binary assignments and `xx` for `Q13,Q14=xx`. This confirms four-state X pessimism in those cones: their result does not depend on which binary value the old bit held on that edge. It does not prove whole-netlist reset independence or clear `TEST-SYS-014`. In particular, the output enables also go unknown, so ignoring disabled-pad data would not resolve this failure.

```sh
bash design/evals/EVAL-052/verify.sh baseline-trace "$base" "$period"
# The trace run is expected to fail TEST-SYS-014.
trace="$BUILD_DIR/chg029/fetch-resize.Pl3oz4/baseline-trace.LE0yIS"
python3 design/evals/EVAL-052/trace_pad.py "$trace/test/gate_level_netlist.v" "$trace/test/pad-window.vcd" --depth 0
"$ICARUS_BIN_DIR/iverilog" -g2012 -s deadline_x_tb -o "$trace/deadline-x.vvp" \
  "$trace/test/functional_stdcell.v" design/evals/EVAL-052/deadline_x_tb.v
"$ICARUS_BIN_DIR/vvp" "$trace/deadline-x.vvp"
```

### Binary proof of the failing arm event

The RTL replay of `TEST-SYS-014` passed (Icarus 12.0, seed 1796368754, run `rtl-trace.qNszxZ`). At 642424.999 ns it accepted the slot 0 SAMPLE arm and loaded deadline 38554. The 100-buffer candidate has the same logical connectivity and binary cell functions as the standard netlist, after excluding physical-only cells. This lets the proof use the standard run's pre-edge values as a snapshot for the candidate. The SAT log is in `capture-arm-proof-final/proof.log` under the trial directory.

The proof checks that the six slot state/guard flops and eight previous-pin flops receive `rst_n` through non-inverting buffers. It then extracts the candidate's combinational logic feeding the 24 slot 0 deadline flops and both slot 0 state flops. At the captured pre-arm edge, it leaves all old deadline bits, the other inactive slot 0 fields in the cone, and all unknown register values free to take either binary value. It holds the remaining pre-edge values to the trace. Yosys 0.33 with the typical IHP Liberty models proves that the 5,445-gate cone always enters `ARMED` and loads 38554, over 100 free bits. The solver rejected an intentionally wrong deadline of 38555.

```sh
bash design/evals/EVAL-052/verify.sh rtl-trace "$base" "$period"
# Set rtl to the new rtl-trace directory printed by verify.sh.
candidate="$BUILD_DIR/chg029/fetch-resize.Pl3oz4/run/final"
liberty=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["CELL_LIBS"]["*_typ_1p20V_25C"][0])' "$base/resolved.json")
python3 design/evals/EVAL-052/prove_capture_arm.py "$base"/final/nl/*.nl.v \
  "$candidate"/nl/*.nl.v design/evals/EVAL-051/standard-top120-buf4.swaps \
  "$trace/test/pad-window.vcd" "$rtl/test/capture-rtl.vcd" "$liberty" \
  "$BUILD_DIR/chg029/fetch-resize.Pl3oz4/capture-arm-proof-new"
```

This proves the mapped state and deadline load for this arm snapshot. It does not prove all post-reset sequences or compare subsequent capture and pad outputs. Keep the timing-passing layout unchanged. The next check should compare observable outputs through the subsequent capture and pad-update sequence without masking unknowns. The full gate-level pin test remains open.

### Binary gate-level pad regression

Run the full pin-interface test on the exact 100-buffer logical netlist, with zero-delay signal-cell models generated from the IHP typical Liberty file. The runner checks that all signal-cell models are present and supplies inert stubs only for unconnected filler/decap and antenna diodes. Verilator starts binary simulations with three independent random seeds (17, 109, and 271); the cocotb stimulus seed stays fixed. This checks the pad trace over several concrete startup states. It is not exhaustive proof and does not replace the four-state result.

```sh
bash design/evals/EVAL-052/verify.sh binary-pins "$base" "$period"
```

Run `binary-pins.NAFqEa` built the gate-level executable, but cocotb could not import the archived `models` package. No test ran. The retry adds the sandbox root to `PYTHONPATH`; the test, simulator settings, and candidate netlist are unchanged.

The retry (`binary-pins.Xoujue`) exited 0. Each of the three XML reports contains one passing `test_external_pin_interface` result with no skips. Each run completed 8.7223 ms of simulated time. Wall time was 1262.73 s for seed 17, 1587.90 s for seed 109, and 1988.43 s for seed 271. The netlist hash in the run matches `candidate.sha256`. All three binary startup samples passed the full pad rotation and release-edge test. This supports the X-pessimism diagnosis for the reported failure but is not an exhaustive startup proof or a pass of the four-state run.

### G6 readiness

The strict-period extracted reports list no issues from `check_setup` at any of the three corners. The candidate passes the routed system timing check in the sandbox. The repository checker still lists `TEST-SYS-001` and its dependent `SPEC-PHY-001` because the candidate has not been adopted. Magic DRC and LVS passed, but the electrical issues and full final-netlist functional regression (`TEST-ACC-014`) remain open. Do not update the canonical test status or tag G6 on candidate-only evidence.

## RTL regression retries

The first Icarus run (`rtl.AndX2j`) passed the first seven tests and timed out in the UART RX tolerance sweep. The Verilator rerun (`rtl.2QpKsK`) passed that sweep, but failed the untouched-instance assertion in `TEST-SYS-003`: the test expects an undriven clock and reset to be unknown, while Verilator resolves them. Icarus passed that same assertion and test. The Verilator run then timed out during the RC5 test. The revised commands split coverage between Icarus for 29 tests and Verilator for the UART RX tolerance sweep, as recommended for that sweep in `test/README.md`. Neither timed-out run counts as a complete regression.

The dedicated Verilator job (`rtl-uart.L4YkVj`, seed 1796368887) passed `test_uart_rx_tolerance` with exit status 0. All 810 baud-error and start-phase combinations passed, 162 at each of the five baud rates. This is the UART portion of the split RTL regression, not a gate-level result or a full regression pass.

The 29-test Icarus job (`rtl.PTW7vp`) logged 15 passes, including the RTL pad test and the untouched-instance reset test, before hitting the 35-minute limit in the RC5 benchmark. It exited 124. RC5 logged an intermediate result but did not report a test pass. The job did not write `results.xml`, and the remaining 13 tests did not start. No assertion failure was logged in this run. A follow-up should run RC5 separately from the shorter tests so a timeout cannot block their results.

The follow-up (`rtl-rc5.83J6ot`) ran the unchanged RC5 test, including its timer-wrap case, alone on Verilator with a 60-minute cap. A separate Icarus job (`rtl-short.hOHHOO`) ran the other 28 tests, excluding only RC5 and the already-passed UART RX sweep. The first Icarus launch stopped before executing any tests because Make expanded the regex end anchor. Using Python's `\Z` anchor fixed the filter.

The Icarus retry passed all 28 selected tests in 606.87 s (seed 1796371395, exit 0). The job's `test/results.xml` confirms that only RC5 and the UART RX sweep were filtered out. The RTL pad-interface test passed, and `test_routed_timing` passed using the candidate's saved extracted metrics.

The standalone RC5 test passed in 1303.79 s (seed 1796371386, exit 0). It reported both frames in each case, with and without timer wrap, with a minimum margin of 26,669 clocks in both cases. The three split `test/results.xml` files account for 30 distinct passing checks with no uncovered cases. This completes the RTL regression and saved-metrics timing check for the candidate, not gate-level or physical sign-off.
