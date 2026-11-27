# EVAL-044 — Add the timing immediate after the target base
- Status: running
- Traces to: BLK-CORE, SPEC-PHY-001, SPEC-RST-001
- Compares: CHG-026 `2c308f8` versus CHG-025 `ad992dc`
- Model: Core-level Boolector equivalence, Icarus Verilog simulation, LibreLane extracted STA at 16.667 ns on IHP 8×4

Compute `saved_stamp + offset` without waiting for the decoded immediate. Then add the immediate. A synthesis `keep` attribute preserves the intermediate sum. This changes only how the same 24-bit target is computed. The separate `offset + imm` result still feeds the checks that need it.

```sh
(cd ../protoemu-chg026 && bash scripts/lint.sh)
bash design/evals/EVAL-043/prove_core.sh ad992dc 2c308f8
bash design/evals/EVAL-031/compare_rtl.sh ../protoemu-chg026 \
  COCOTB_TEST_MODULES=test_issue_core,test_contention,test_integration
bash design/evals/EVAL-031/prove_reset.sh ../protoemu-chg026
bash design/evals/EVAL-031/harden.sh 2c308f8 chg026 --sta-only
```

Lint passed. The core-level proof against CHG-025 passed its base case and induction in 19 s.

All three focused simulations passed with no failures or skips. The pins matched frozen RTL in all 11 contention scenarios. The integration test passed its STOP, reset, deselect, fault, and reload checks. The candidate worktree records the results in `test/sim_build/chg019-compare-2c308f8bb7ab/results.xml` (seed `1795821786`).

Boolector passed the composed reset proof's base case and induction in 197 s elapsed. The candidate worktree records `PASS` in `test/sim_build/formal/chg019.OLZ9mR/proof/status`. This proof checks reset independence, not equivalence with frozen RTL.

Extracted timing is pending. Compare routed slack and area with CHG-025. Run full sign-off on the exact candidate if it meets timing.
