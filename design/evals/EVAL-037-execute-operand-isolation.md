# EVAL-037 — Separate execute operands from retry arbitration
- Status: running
- Traces to: BLK-CORE, SPEC-PHY-001, SPEC-RST-001
- Compares: CHG-022 `3236099` versus CHG-021 `2cdabb7`
- Model: Icarus Verilog simulation and LibreLane extracted STA at 16.667 ns on the IHP 8×4 template

This parallel trial tests whether execute-only operands and address arithmetic can avoid the current scheduler's context mux. The existing `fetch_ctx` already identifies the execute context. The retry-only CAP writeback operands and interval use the scheduler's chosen context. No new stage or public interface is added. The measured benefit is not yet known.

```sh
(cd ../protoemu-chg022 && bash scripts/lint.sh)
bash design/evals/EVAL-031/compare_rtl.sh ../protoemu-chg022 \
  COCOTB_TEST_MODULES=test_issue_core,test_contention,test_integration
bash design/evals/EVAL-031/prove_reset.sh ../protoemu-chg022
bash design/evals/EVAL-031/harden.sh 3236099 chg022 --sta-only
```

Lint and the three focused tests passed on `3236099`, with no skips. All 11 contention scenarios matched the frozen pin trace. The boundary integration test also passed its STOP, reset, deselect, fault, and reload checks. The cocotb result is in the candidate worktree at `test/sim_build/chg019-compare-3236099d5e39/results.xml` (seed `1795810675`).

The candidate reset proof passed its base case and temporal induction with Boolector in 237 s elapsed. The raw status is in `test/sim_build/formal/chg019.4j8AXa/proof/status` in the candidate worktree. The proof checks reset independence, not equivalence to frozen RTL.

Extracted STA is pending. This exploratory run stops after extracted STA. Run the full regression and physical checks before adoption if timing warrants it.
