# EVAL-035 — Core wait lookahead RTL trial
- Status: running
- Traces to: BLK-CORE, BLK-TIMER, BLK-DRIVE, SPEC-PHY-001, SPEC-RST-001
- Compares: CHG-021 `2cdabb7` versus frozen `1ad975f`, CHG-019 `52fd92d`, and CHG-020 `7a44efc`
- Model: Icarus Verilog RTL simulation, formal reset proof, and LibreLane hardening at 16.667 ns on the IHP 8×4 template

## Candidate

Compute and register the predicates for `cycle + 1` on each edge. Compare the held target unless this edge installs a timed wait in that context. A new `DRIVE` or `GUARD` wait is already known to be future at installation, so its next-cycle equality result supplies both predicates. The reset relation checks the new bits when the corresponding wait kind uses them. No change to ports, encodings, or timing constraints.

## Reproduce

```sh
# In the experiment/chg021 worktree at 2cdabb7:
bash scripts/lint.sh
bash scripts/sim.sh COCOTB_TEST_MODULES=test_issue_core SIM_BUILD=sim_build/chg021-unit \
  COCOTB_RESULTS_FILE=sim_build/chg021-unit/results.xml COCOTB_PLUSARGS=+NO_WAVES

# In the main worktree:
bash design/evals/EVAL-031/compare_rtl.sh ../protoemu-chg021
bash design/evals/EVAL-031/prove_reset.sh ../protoemu-chg021
bash design/evals/EVAL-031/harden.sh 2cdabb7 chg021
```

## Results so far

Lint and TEST-UNIT-001 passed. A stalled drive with deadline `0x000000` retried successfully when credit arrived at `0xFFFFFF`. It faulted without issuing a request when credit first arrived on the deadline itself. A fence installed at `0xFFFFFF` retired at `0x000000` and allowed the next fetch at `0x000001`. The existing test also checks a guard hit while another context is executing. For direct jumps in the unit test's synthetic timer, supply the predecessor edge when the test needs the registered predicate at the destination.

The candidate reset proof passed the base case and induction with Boolector in 128 s. The proof ran at the existing depth with a 600 s limit. The status is in `test/sim_build/formal/chg019.OzCXyt/proof/status` in the candidate worktree. This is a reset independence proof, not a proof of equivalence with frozen RTL.

All 16 selected cocotb tests passed, with no failures or skips. The side-by-side simulation matched frozen `1ad975f` at the pins in all 11 contention scenarios. The boundary integration test also passed its STOP, reset, deselect, fault, and reload checks. Results are in `test/sim_build/chg019-compare-2cdabb707767/results.xml` in the candidate worktree (seed `1795810410`).

Routed timing is pending. Once routed, compare all corners and map the paths into and out of the new wait bits. Check whether the wait comparisons still dominate and whether the bottleneck moves to the incoming target, the timer increment, the wait-write select, or the issue logic.
