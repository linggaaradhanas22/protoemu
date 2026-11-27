# EVAL-041 — Separate the execute read-bank selector
- Status: running
- Traces to: BLK-CORE, SPEC-PHY-001, SPEC-RST-001
- Compares: CHG-024 `9cee7ed` versus CHG-022 `3236099`
- Model: Icarus Verilog simulation, formal reset proof, and LibreLane extracted STA at 16.667 ns on IHP 8×4

Use a separate flop for the execute register and timestamp read bank. Capture it on the existing fetch edge. Leave control, arbitration, and retry operands on their existing paths. The reset relation checks that the two selectors agree for a live fetch after interpreting the read-bank bit's inverted polarity.

```sh
(cd ../protoemu-chg024 && bash scripts/lint.sh)
bash design/evals/EVAL-031/compare_rtl.sh ../protoemu-chg024 \
  COCOTB_TEST_MODULES=test_issue_core,test_contention,test_integration
bash design/evals/EVAL-031/prove_reset.sh ../protoemu-chg024
bash design/evals/EVAL-031/harden.sh 9cee7ed chg024 --sta-only
```

Lint and all three focused tests passed with no failures or skips. All 11 contention scenarios matched frozen `1ad975f` at the pins. The boundary test also passed its STOP, reset, deselect, fault, and reload checks. Cocotb results are in `test/sim_build/chg019-compare-9cee7ed33879/results.xml` in the candidate worktree (seed `1795816606`).

Boolector passed the composed reset proof's base case and induction in 234 s elapsed. The proof included the read-bank agreement assertion for live fetches. The candidate worktree records `PASS` in `test/sim_build/formal/chg019.flQXfO/proof/status`. This is a candidate reset proof, not an equivalence proof against frozen RTL.

Extracted timing is pending. Check that the mapped netlist keeps the separate selector and whether it reduces the buffer depth on both branches.
