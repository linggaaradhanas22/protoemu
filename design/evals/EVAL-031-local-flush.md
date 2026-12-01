# EVAL-031 — Cut shared flush loads without adding a cycle
- Status: done
- Traces to: SPEC-PHY-001, SPEC-RST-001, BLK-CORE, BLK-DRIVE, BLK-CAPTURE
- Compares: Frozen RTL `1ad975f` versus the `experiment/chg019` candidate
- Model: Cycle-level RTL simulation and LibreLane hardening at 16.667 ns, 8×4 tiles

## Candidate

Flush still invalidates drive and capture slots and stops issue on the original edge. The core register file clears on reset and at a fresh start; it is unreachable between stop or fault and the next start. The drive and capture payload registers have separate local write conditions, without an extra flush-priority branch. State and validity still mask all discarded slot payloads. Host logic, pad safety, the two-flop synchronizer, and both encodings are unchanged. This trial removes sinks from the shared control path rather than duplicating the synchronizer or registering `flush`.

The candidate is not a replacement for the frozen RTL. Its verification results are separate from `main`.

## Reproduce

The candidate RTL is commit `52fd92d`. The test worktree at `ec46d55` adds a frozen reference and mirrors the wrap test's timer stimulus. Run from the main worktree:

```sh
bash design/evals/EVAL-031/harden.sh 52fd92d
bash design/evals/EVAL-031/compare_rtl.sh runs/worktrees/protoemu-chg019
bash design/evals/EVAL-031/prove_reset.sh runs/worktrees/protoemu-chg019
```

Pass the baseline and trial `06-yosys-synthesis/*.nl.v.json` files to `inspect_control.py` to reproduce the mapped counts. After routing, use `EVAL-030/compare.py` with the baseline and trial `final/metrics.json` files, and inspect the slow-corner path report.

## Intermediate results

Verilator lint passed on the candidate. The [mapped connectivity check](EVAL-031/mapped-control.txt) shows 52 fewer capture D pins reachable from `host.enabled`. The core and host counts are unchanged; neither their timing nor 60 MHz closure is established by this count.

TEST-INT-001 passed on `ec46d55` with the frozen reference driven in parallel and both timers set to the same epochs. All 11 contention scenarios passed, including timer wrap and queue overcommit, with no pin mismatch. Minimum admission slack was 11 clocks in the stretched I2C plus SPI cases. This is functional timing in RTL simulation, not routed clock slack. Reproduce with `bash design/evals/EVAL-031/compare_rtl.sh runs/worktrees/protoemu-chg019 COCOTB_TEST_MODULES=test_contention`.

The candidate reset proof passed. The loader and payload lemmas and the four-clock convergence proof passed. The composed proof passed the base case and induction with Boolector in 171 s with a 600 s limit. The script changed the time limit only, not the property or proof depth. The run is in the candidate worktree at `test/sim_build/formal/chg019.xGxlmf/proof`. This does not resolve the separate proof timeout on `main`.

The broader candidate suite reported 16 passed, 0 failed, and 0 skipped on `e309ee8`. It covered pin load/run, stop/reset/deselect/fault ordering, SPI modes, I2C transfers and stretch timeout, toolchain images, PS/2, and the core, drive, and capture units. The [simulation result](EVAL-031/simulation-summary.txt) separates the cocotb results from the wrapper exit status. The timer-wrap comparison uses the separate `ec46d55` run described above, which mirrored the timer stimulus.

## Routed results

The isolated run at `$HOME/protoemu-chg019.CyAASO/runs/chg019` saved final views and exited with a slow-corner setup error. See the [raw metrics](EVAL-031/candidate-metrics.json) and [path counts](EVAL-031/path-counts.txt).

| Corner | Frozen setup (ns) | CHG-018 setup (ns) | CHG-019 setup (ns) | CHG-019 hold (ns) | CHG-019 setup violations |
|---|---:|---:|---:|---:|---:|
| Fast | +7.673 | +7.911 | +8.396 | +0.101 | 0 |
| Typical | +3.052 | +3.434 | +4.147 | +0.283 | 0 |
| Slow | −4.786 | −4.205 | −3.072 | +0.605 | 1,116 |

Worst setup slack improved by 1.714 ns versus the frozen baseline and by 1.133 ns versus the CHG-018 trial. The paths from `host.enabled` no longer appear among the 1,000 paths in the capped slow-corner report; that does not prove they meet timing. The shared cycle counter, named `capture.cycle[4]` in the mapped netlist, launches 903 of those paths. The worst two end in the host egress FIFO and the core register file. Paths starting at drive deadline registers also fail, including paths that stay inside the drive block.

Hold and the reported reset recovery/removal checks pass. Routing DRC, Magic DRC, LVS, and antenna checks pass; KLayout DRC was not run. The die still fits the same IHP 8×4 template. The candidate has two slow-corner maximum slew violations and capacitance violations at all three corners.

Keep the candidate as a comparison point, not a merge or sign-off candidate. Map the worst timer and drive paths through their actual logic before choosing a register cut. First check whether deadline comparisons and same-edge drive credit are the long part of the paths; if so, evaluate computing their predicates one cycle earlier without moving any observable edge. A core-only pipeline would not address the drive-to-drive failures. No candidate result changes a sign-off status on `main`.
