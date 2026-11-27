# EVAL-043 — Capture wait payload before stall qualification
- Status: running
- Traces to: BLK-CORE, SPEC-PHY-001, SPEC-RST-001
- Compares: CHG-025 `ad992dc` versus CHG-023 `c32e04f`
- Model: Icarus Verilog simulation, formal reset proof, and extracted LibreLane STA at 16.667 ns on IHP 8×4

CHG-025 writes the wait payload of the fetched context while `fetch_live` is set. On an actual stall this records the same data at the same edge as the parent. If the instruction retires or faults, no wait is installed and the speculative data is not used. Flush, fault, and launch retain priority. The next-cycle timed wait predicates continue to select the incoming target only on a real timed stall.

```sh
(cd ../protoemu-chg025 && bash scripts/lint.sh)
bash design/evals/EVAL-031/compare_rtl.sh ../protoemu-chg025 \
  COCOTB_TEST_MODULES=test_issue_core,test_contention,test_integration
bash design/evals/EVAL-031/prove_reset.sh ../protoemu-chg025
bash design/evals/EVAL-031/harden.sh ad992dc chg025 --sta-only
```

Lint and the directed core test passed. Frozen pin comparison, reset proof, and extracted timing are pending. Check whether the cut removes the failing wait-payload paths or shifts the worst path to wait-kind or capture control.
