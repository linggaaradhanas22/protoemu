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

Lint and the directed core unit test passed. Pin comparison, reset proof, and extracted timing are pending. Check that the mapped netlist keeps the separate selector and whether it reduces the buffer depth on both branches.
