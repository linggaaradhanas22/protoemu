# EVAL-039 — Select request data before late retry qualification
- Status: running
- Traces to: BLK-CORE, BLK-DRIVE, BLK-HOST, SPEC-PHY-001, SPEC-RST-001
- Compares: CHG-023 `c32e04f` versus CHG-022 `3236099`
- Model: Icarus Verilog simulation, formal reset proof, and extracted LibreLane STA at 16.667 ns on IHP 8×4

CHG-021's worst path crosses retry arbitration and a shared execute operand mux. CHG-022 separates those operands. CHG-023 also removes the late `retry` select from the drive request data and egress word. The latched fetch state selects the data source. Keep the valid and push strobes on their original paths. The only intended functional difference is on internal data wires that no receiver samples.

```sh
(cd ../protoemu-chg023 && bash scripts/lint.sh)
bash design/evals/EVAL-031/compare_rtl.sh ../protoemu-chg023 \
  COCOTB_TEST_MODULES=test_issue_core,test_contention,test_integration
bash design/evals/EVAL-031/prove_reset.sh ../protoemu-chg023
bash design/evals/EVAL-031/harden.sh c32e04f chg023 --sta-only
```

Lint and all three focused tests passed, with no failures or skips. All 11 contention scenarios matched the frozen pin trace. The integration test also passed its STOP, reset, deselect, fault, and reload checks. The cocotb result is in `test/sim_build/chg019-compare-c32e04f8b669/results.xml` in the candidate worktree (seed `1795815589`).

The candidate reset proof passed its base case and temporal induction with Boolector in 198 s. The status is in `test/sim_build/formal/chg019.gVoyUJ/proof/status` in the candidate worktree. This establishes reset independence for CHG-023, not equivalence to frozen RTL.

Extracted timing is pending. This STA-only run skips the later physical sign-off steps.
