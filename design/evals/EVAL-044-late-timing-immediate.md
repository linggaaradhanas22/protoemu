# EVAL-044 — Add the timing immediate after the target base
- Status: running
- Traces to: BLK-CORE, SPEC-PHY-001
- Compares: CHG-026 `2c308f8` versus CHG-025 `ad992dc`
- Model: Core-level Boolector equivalence, Icarus Verilog simulation, LibreLane extracted STA at 16.667 ns on IHP 8×4

Compute `saved_stamp + offset` without waiting for the decoded immediate. Then add the immediate. A synthesis `keep` attribute preserves the intermediate sum. This changes only how the same 24-bit target is computed. The separate `offset + imm` result still feeds the checks that need it.

```sh
(cd ../protoemu-chg026 && bash scripts/lint.sh)
bash design/evals/EVAL-043/prove_core.sh ad992dc 2c308f8
bash design/evals/EVAL-031/compare_rtl.sh ../protoemu-chg026 \
  COCOTB_TEST_MODULES=test_issue_core,test_contention,test_integration
bash design/evals/EVAL-031/harden.sh 2c308f8 chg026 --sta-only
```

Lint passed. The core-level proof against CHG-025 passed its base case and induction in 19 s. The focused comparison against frozen pins and extracted STA are pending. Check whether the timing gain from the shorter immediate path outweighs the cost of the separate base sum. Rerun reset and full sign-off on the exact candidate if timing warrants adoption.
