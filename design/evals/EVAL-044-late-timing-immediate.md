# EVAL-044 — Add the timing immediate after the target base
- Status: done
- Traces to: BLK-CORE, SPEC-PHY-001, SPEC-RST-001
- Compares: CHG-026 `2c308f8` versus CHG-025 `ad992dc`
- Model: Core-level Boolector equivalence, Icarus Verilog simulation, LibreLane extracted STA at 16.667 ns on IHP 8×4

Compute `saved_stamp + offset` without waiting for the decoded immediate. Then add the immediate. A synthesis `keep` attribute preserves the intermediate sum. This changes only how the same 24-bit target is computed. The separate `offset + imm` result still feeds the checks that need it.

```sh
(cd runs/worktrees/protoemu-chg026 && bash scripts/lint.sh)
bash design/evals/EVAL-043/prove_core.sh ad992dc 2c308f8
bash design/evals/EVAL-031/compare_rtl.sh runs/worktrees/protoemu-chg026 \
  COCOTB_TEST_MODULES=test_issue_core,test_contention,test_integration
bash design/evals/EVAL-031/prove_reset.sh runs/worktrees/protoemu-chg026
bash design/evals/EVAL-031/harden.sh 2c308f8 chg026 --sta-only
```

Lint passed. The core-level proof against CHG-025 passed its base case and induction in 19 s.

All three focused simulations passed with no failures or skips. The pins matched frozen RTL in all 11 contention scenarios. The integration test passed its STOP, reset, deselect, fault, and reload checks. The candidate worktree records the results in `test/sim_build/chg019-compare-2c308f8bb7ab/results.xml` (seed `1795821786`).

Boolector passed the composed reset proof's base case and induction in 197 s elapsed. The candidate worktree records `PASS` in `test/sim_build/formal/chg019.OLZ9mR/proof/status`. This proof checks reset independence, not equivalence with frozen RTL.

## Extracted results

The run at `$HOME/protoemu-chg026.gU8MZV/runs/chg026` saved [metrics](EVAL-044/candidate-metrics.json) before the older wrapper reported `json: command not found`. The flow stopped after STA, before Magic DRC and LVS.

| Corner | Setup, CHG-025 / CHG-026 (ns) | Hold, CHG-025 / CHG-026 (ns) | Setup violations, CHG-025 / CHG-026 |
|---|---:|---:|---:|
| Fast | +8.362 / +8.587 | +0.107 / +0.108 | 0 / 0 |
| Typical | +3.784 / +4.359 | +0.285 / +0.287 | 0 / 0 |
| Slow | −3.885 / −2.701 | +0.603 / +0.604 | 671 / 458 |

Worst slow setup recovered 1.184 ns over CHG-025. It still trails CHG-023 by 0.611 ns, despite fewer violating endpoints and better total negative slack (−250.546 ns versus −458.247 ns). Standard cell area grew from 671,428 to 676,205 µm². The die dimensions stayed unchanged. Hold, routing DRC, antenna, and the critical disconnected-pin checks passed. STA reported no slew violations. Capacitance violations rose to 48 fast, 42 typical, and 35 slow.

The worst path runs from `host.stop_pending` to `capture.capture_pin[1]`, the mapped alias of instruction bit 6. Paths to other instruction bits also fail. The [path summary](EVAL-044/path-counts.txt) separates these from the paths that still start at `core.fetch_ctx`. CHG-026 did not meet timing. Test the arithmetic change without CHG-025's wait-payload change.

```sh
run="$HOME/protoemu-chg026.gU8MZV/runs/chg026"
slow="$run/55-openroad-stapostpnr/nom_slow_1p08V_125C"
python3 design/evals/EVAL-030/compare.py design/evals/EVAL-043/candidate-metrics.json "$run/final/metrics.json"
python3 design/evals/EVAL-029/summarize_paths.py "$slow/max.rpt" "$run"/final/nl/*.nl.v
python3 design/evals/EVAL-029/summarize_paths.py "$slow/min.rpt" "$run"/final/nl/*.nl.v
```
