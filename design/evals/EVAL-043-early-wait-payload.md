# EVAL-043 — Capture wait payload before stall qualification
- Status: done
- Traces to: BLK-CORE, SPEC-PHY-001, SPEC-RST-001
- Compares: CHG-025 `ad992dc` versus CHG-023 `c32e04f`
- Model: Icarus Verilog simulation, formal reset proof, and extracted LibreLane STA at 16.667 ns on IHP 8×4

CHG-025 writes the wait payload of the fetched context while `fetch_live` is set. On an actual stall this records the same data at the same edge as the parent. If the instruction retires or faults, no wait is installed and the speculative data is not used. Flush, fault, and launch retain priority. The next-cycle timed wait predicates continue to select the incoming target only on a real timed stall.

```sh
(cd runs/worktrees/protoemu-chg025 && bash scripts/lint.sh)
bash design/evals/EVAL-031/compare_rtl.sh runs/worktrees/protoemu-chg025 \
  COCOTB_TEST_MODULES=test_issue_core,test_contention,test_integration
bash design/evals/EVAL-031/prove_reset.sh runs/worktrees/protoemu-chg025
bash design/evals/EVAL-043/prove_core.sh
bash design/evals/EVAL-031/harden.sh ad992dc chg025 --sta-only
```

Lint and all three focused tests passed with no failures or skips. All 11 contention scenarios matched the frozen RTL at the pins. The boundary test passed its STOP, reset, deselect, fault, and reload checks. Cocotb results are in `test/sim_build/chg019-compare-ad992dc3d64d/results.xml` in the candidate worktree (seed `1795821477`). The composed reset proof passed its base case and temporal induction in 165 s. Its status is in `test/sim_build/formal/chg019.acDZBD/proof/status`.

A separate Boolector proof compared the CHG-025 issue core against its CHG-023 parent. It shares arbitrary inputs after the initial reset, compares control outputs every cycle, and compares drive and egress payload on valid transfers. It also proves that a live fetch owns a context with no installed wait and that both revisions' payloads agree whenever a wait is installed. Yosys passed `check -assert` after optimization. Base case and induction passed in 11 s. This is a core-level proof against CHG-023, not full-chip equivalence against frozen RTL.

## Extracted results

The run at `$HOME/protoemu-chg025.mFvsh3/runs/chg025` saved [metrics](EVAL-043/candidate-metrics.json) before the older wrapper reported `json: command not found`. The flow stopped after STA, before Magic DRC and LVS.

| Corner | Setup, CHG-023 / CHG-025 (ns) | Hold, CHG-023 / CHG-025 (ns) | Setup violations, CHG-023 / CHG-025 |
|---|---:|---:|---:|
| Fast | +8.736 / +8.362 | +0.100 / +0.107 | 0 / 0 |
| Typical | +4.690 / +3.784 | +0.278 / +0.285 | 0 / 0 |
| Slow | −2.090 / −3.885 | +0.593 / +0.603 | 552 / 671 |

Worst slow setup fell by 1.795 ns. Slow total negative slack worsened from −458.247 ns to −646.026 ns. The worst path moved from the wait-payload write to `host.enabled` → `core.fetch_instruction[2]`. The `core.fetch_ctx` paths also returned. Hold, routing DRC, antenna, and critical disconnected-pin checks passed. STA reported no slew violations. The footprint remained unchanged. The standalone wait-payload change is not a better base than CHG-023.

```sh
run="$HOME/protoemu-chg025.mFvsh3/runs/chg025"
slow="$run/55-openroad-stapostpnr/nom_slow_1p08V_125C"
python3 design/evals/EVAL-030/compare.py design/evals/EVAL-039/candidate-metrics.json "$run/final/metrics.json"
python3 design/evals/EVAL-029/summarize_paths.py "$slow/max.rpt" "$run"/final/nl/*.nl.v
python3 design/evals/EVAL-029/summarize_paths.py "$slow/min.rpt" "$run"/final/nl/*.nl.v
```
