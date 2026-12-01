# EVAL-045 — Test target arithmetic on CHG-023
- Status: done
- Traces to: BLK-CORE, SPEC-PHY-001, SPEC-RST-001
- Compares: CHG-027 `d37c56a` versus CHG-023 `c32e04f` and CHG-026 `2c308f8`
- Model: Core-level Boolector equivalence, Icarus Verilog simulation, and extracted LibreLane STA at 16.667 ns on IHP 8×4

CHG-026 improved setup by 1.184 ns over CHG-025, but still trailed CHG-023. This trial applies the arithmetic change alone to CHG-023. It computes the stamp-plus-offset sum in parallel with immediate decode and retains the original wait-payload write enable.

```sh
(cd runs/worktrees/protoemu-chg027 && bash scripts/lint.sh)
bash design/evals/EVAL-043/prove_core.sh c32e04f d37c56a
bash design/evals/EVAL-031/compare_rtl.sh runs/worktrees/protoemu-chg027 \
  COCOTB_TEST_MODULES=test_issue_core,test_contention,test_integration
bash design/evals/EVAL-031/prove_reset.sh runs/worktrees/protoemu-chg027
bash design/evals/EVAL-031/harden.sh d37c56a chg027 --sta-only
```

Lint passed. The core proof against CHG-023 passed the base case and induction in 6 s. All three focused simulations passed with no skips, and all 11 contention scenarios matched the frozen RTL at the pins. The candidate worktree records the results in `test/sim_build/chg019-compare-d37c56a84dc5/results.xml` (seed `1795827565`).

Boolector passed the composed reset proof's base case and induction in 142 s. The candidate worktree records `PASS` in `test/sim_build/formal/chg019.mSHiB5/proof/status`. This proves reset independence, not full-chip equivalence against frozen RTL.

## Extracted results

The STA-only run at `$HOME/protoemu-chg027.IWW02P/runs/chg027` saved [metrics](EVAL-045/candidate-metrics.json). It did not run Magic DRC or LVS.

| Corner | Setup, CHG-023 / CHG-027 (ns) | Hold, CHG-023 / CHG-027 (ns) | Setup violations, CHG-023 / CHG-027 |
|---|---:|---:|---:|
| Fast | +8.736 / +8.809 | +0.100 / +0.099 | 0 / 0 |
| Typical | +4.690 / +4.543 | +0.278 / +0.276 | 0 / 0 |
| Slow | −2.090 / −2.472 | +0.593 / +0.591 | 552 / 219 |

Worst slack worsened by 0.382 ns relative to CHG-023, but slow total negative slack improved from −458.247 ns to −133.332 ns. CHG-027 also improved both worst slack and total negative slack over CHG-026. Standard cell area was 678,662 µm², up from 673,928 µm² on CHG-023. The die dimensions were unchanged. Hold, routing DRC, antenna, and critical disconnected-pin checks passed. Eight slew violations remain at the slow corner. Capacitance violations are 44 fast, 38 typical, and 37 slow.

The worst path starts at `core.fault_pending` and ends at `capture.capture_pin[1]`, the mapped alias of fetch instruction bit 6. The opcode bit `core.fetch_instruction[0]` launches 198 of the 219 reported failures. See the [slow path summary](EVAL-045/path-counts.txt). CHG-023 still has the best worst slack. Keep CHG-027 isolated as the base for a trial targeting the fetch-data path.
