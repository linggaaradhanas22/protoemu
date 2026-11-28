# EVAL-045 — Test target arithmetic on CHG-023
- Status: running
- Traces to: BLK-CORE, SPEC-PHY-001, SPEC-RST-001
- Compares: CHG-027 `d37c56a` versus CHG-023 `c32e04f` and CHG-026 `2c308f8`
- Model: Core-level Boolector equivalence, Icarus Verilog simulation, and extracted LibreLane STA at 16.667 ns on IHP 8×4

CHG-026 improved setup by 1.184 ns over CHG-025, but still trailed CHG-023. This trial applies the arithmetic change alone to CHG-023. It computes the stamp-plus-offset sum in parallel with immediate decode and retains the original wait-payload write enable.

```sh
(cd ../protoemu-chg027 && bash scripts/lint.sh)
bash design/evals/EVAL-043/prove_core.sh c32e04f d37c56a
bash design/evals/EVAL-031/compare_rtl.sh ../protoemu-chg027 \
  COCOTB_TEST_MODULES=test_issue_core,test_contention,test_integration
bash design/evals/EVAL-031/prove_reset.sh ../protoemu-chg027
bash design/evals/EVAL-031/harden.sh d37c56a chg027 --sta-only
```

Lint passed. The core proof against CHG-023 passed the base case and induction in 6 s. All three focused simulations passed with no skips, and all 11 contention scenarios matched the frozen RTL at the pins. The candidate worktree records the results in `test/sim_build/chg019-compare-d37c56a84dc5/results.xml` (seed `1795827565`).

Boolector passed the composed reset proof's base case and induction in 142 s. The candidate worktree records `PASS` in `test/sim_build/formal/chg019.mSHiB5/proof/status`. This proves reset independence, not full-chip equivalence against frozen RTL. Extracted STA is pending.
