# EVAL-033 — Drive deadline lookahead trial
- Status: running
- Traces to: BLK-DRIVE, BLK-CORE, BLK-TIMER, SPEC-PHY-001, SPEC-RST-001
- Compares: CHG-020 candidate `7a44efc` versus CHG-019 `52fd92d` and frozen `1ad975f`
- Model: RTL simulation, formal reset proof, and LibreLane hardening at 16.667 ns on the IHP 8×4 template

## Candidate

Each drive slot stores the deadline match for the next cycle. The held and incoming deadlines are compared in parallel. Allocation chooses which match to store. Live state and flush still control credit and pad retirement on their original edges. No port, clock constraint, or production RTL on `main` changed.

## Reproduce

Use the `experiment/chg020` worktree at `7a44efc`:

```sh
# In the candidate worktree:
bash scripts/lint.sh
bash scripts/sim.sh COCOTB_TEST_MODULES=test_timed_drive SIM_BUILD=sim_build/chg020-unit \
  COCOTB_RESULTS_FILE=sim_build/chg020-unit/results.xml COCOTB_PLUSARGS=+NO_WAVES

# In the main worktree:
bash design/evals/EVAL-031/compare_rtl.sh ../protoemu-chg020
bash design/evals/EVAL-031/prove_reset.sh ../protoemu-chg020
bash design/evals/EVAL-031/harden.sh 7a44efc chg020
```

## Results so far

Lint and TEST-UNIT-003 passed. The added case fills all four slots, retires two disjoint updates on cycle `0xFFFFFF`, and accepts a replacement into a retiring slot on that same edge. The old updates merge into mask `0x21` on `0xFFFFFF`. The replacement drives mask `0x08` on `0x000000`, one cycle after admission. The unit test also passed its existing reject, flush, fault, and seeded randomized cases.

The candidate reset proof passed. Boolector passed the base case and temporal induction in 165 s. The run used a 600 s timeout at the existing proof depth. The proof compares live drive slots, including their new match bits, and checks reset independence for the candidate only. Its `PASS` record is in the candidate worktree at `test/sim_build/formal/chg019.9z8zAM/proof/status`.

All 16 selected cocotb tests passed on `7a44efc` with seed `1795793627`. The side-by-side top-level simulation found no pin mismatch against `1ad975f`, including the 11 contention scenarios. The selected suite also covered stop, reset, deselect, fault, reload, SPI, I2C, PS/2, and the core, capture, and drive unit tests. GNU Make warned about file timestamps; Icarus compiled the sources and cocotb reported zero failures and zero skips. Results are in the candidate worktree at `test/sim_build/chg019-compare-7a44efc777de/results.xml`.

Extracted timing is pending. Compare routed slack and path groups against EVAL-031, including any critical path into the new match registers. The candidate results do not resolve the separate proof timeout on `main`.
