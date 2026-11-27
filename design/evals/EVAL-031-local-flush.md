# EVAL-031 — Cut shared flush loads without adding a cycle
- Status: running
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
bash design/evals/EVAL-031/compare_rtl.sh ../protoemu-chg019
bash design/evals/EVAL-031/prove_reset.sh ../protoemu-chg019
```

Pass the baseline and trial `06-yosys-synthesis/*.nl.v.json` files to `inspect_control.py` to reproduce the mapped counts. After routing, use `EVAL-030/compare.py` with the baseline and trial `final/metrics.json` files, and inspect the slow-corner path report.

## Intermediate results

Verilator lint passed on the candidate. The [mapped connectivity check](EVAL-031/mapped-control.txt) shows 52 fewer capture D pins reachable from `host.enabled`. The core and host counts are unchanged; neither their timing nor 60 MHz closure is established by this count.

The isolated physical run is `$HOME/protoemu-chg019.CyAASO/runs/chg019`. The pin comparison and composed reset proof have been launched separately. No candidate result changes a sign-off status on `main`.
