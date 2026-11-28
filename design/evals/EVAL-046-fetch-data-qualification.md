# EVAL-046 — Qualify fetch data after the read register
- Status: running
- Traces to: BLK-PROGRAM, BLK-CORE, SPEC-PHY-001, SPEC-RST-001
- Compares: CHG-028 `4dae574` RTL versus CHG-027 `d37c56a`
- Model: Icarus Verilog simulation, Boolector, and extracted LibreLane STA at 16.667 ns on IHP 8×4

Remove late request qualification from the program store's read-register input. Mask the registered word with the registered response flags so uncommitted words do not reach the core. Compare setup into the read register and setup from the new response mask. Check hold, routing, and electrical limits. The read register now samples every cycle, which may increase switching activity.

```sh
(cd ../protoemu-chg028 && bash scripts/lint.sh && bash scripts/formal_reset.sh store)
(cd ../protoemu-chg028 && bash scripts/sim.sh COCOTB_TEST_MODULES=test_blocks \
  COCOTB_TEST_FILTER=test_program_store_visibility SIM_BUILD=sim_build/chg028-store \
  COCOTB_RESULTS_FILE=sim_build/chg028-store/results.xml)
bash design/evals/EVAL-043/prove_core.sh d37c56a 2cb3ad9 --independent-invalid-instruction
bash design/evals/EVAL-031/compare_rtl.sh ../protoemu-chg028 \
  COCOTB_TEST_MODULES=test_issue_core,test_contention,test_integration,test_system_ps2
bash design/evals/EVAL-031/prove_reset.sh ../protoemu-chg028
bash design/evals/EVAL-031/harden.sh 4dae574 chg028 --sta-only
```

Lint passed. A core miter held successful fetch data equal and allowed the two cores to receive different instruction data on invalid or faulted responses. The proof passed the base case and induction in 12 s. It checks persistent core state, control, and qualified transfer data, not full-chip equivalence.

The standalone `store` freshness proof initially failed on both CHG-027 and CHG-028. Its scoreboard counted writes on the first edge out of reset even though `reset_released` blocks them. The candidate's proof-only commit `2cb3ad9` matches that gate and does not require a pending response to survive reset. With the corrected harness, CHG-028 passed the `store` proof in 3 s. The RTL in `2cb3ad9` is identical to the routed revision `4dae574`.

Four focused simulations passed with seed `1795843522`: issue-context isolation, contention, load/run/stop boundaries, and the PS/2 receiver (TEST-SYS-012). All 11 contention scenarios matched the frozen pin traces. The simulation record is `test/sim_build/chg019-compare-4dae574376b7/results.xml` in the candidate worktree.

The program-store visibility unit test (TEST-UNIT-002) also passed on `2cb3ad9` with seed `1795843891`. It checked all 128 addresses, response timing, faults, and reset. Its result is in `test/sim_build/chg028-store/results.xml` in the candidate worktree.

Boolector passed the composed reset proof's base case and induction in 122 s (`test/sim_build/formal/chg019.Ic1nuP/proof/status`). This proves reset independence, not full-chip equivalence to frozen RTL. Extracted timing is pending.
