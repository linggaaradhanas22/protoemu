# EVAL-039 — Select request data before late retry qualification
- Status: done
- Traces to: BLK-CORE, BLK-DRIVE, BLK-HOST, SPEC-PHY-001, SPEC-RST-001
- Compares: CHG-023 `c32e04f` versus CHG-022 `3236099`
- Model: Icarus Verilog simulation, formal reset proof, and extracted LibreLane STA at 16.667 ns on IHP 8×4

CHG-021's worst path crosses retry arbitration and a shared execute operand mux. CHG-022 separates those operands. CHG-023 also removes the late `retry` select from the drive request data and egress word. The latched fetch state selects the data source. Keep the valid and push strobes on their original paths. The only intended functional difference is on internal data wires that no receiver samples.

```sh
(cd runs/worktrees/protoemu-chg023 && bash scripts/lint.sh)
bash design/evals/EVAL-031/compare_rtl.sh runs/worktrees/protoemu-chg023 \
  COCOTB_TEST_MODULES=test_issue_core,test_contention,test_integration
bash design/evals/EVAL-031/prove_reset.sh runs/worktrees/protoemu-chg023
bash design/evals/EVAL-031/harden.sh c32e04f chg023 --sta-only
```

Lint and all three focused tests passed, with no failures or skips. All 11 contention scenarios matched the frozen pin trace. The integration test also passed its STOP, reset, deselect, fault, and reload checks. The cocotb result is in `test/sim_build/chg019-compare-c32e04f8b669/results.xml` in the candidate worktree (seed `1795815589`).

The candidate reset proof passed its base case and temporal induction with Boolector in 198 s. The status is in `test/sim_build/formal/chg019.gVoyUJ/proof/status` in the candidate worktree. This establishes reset independence for CHG-023, not equivalence to frozen RTL.

## Extracted results

The run at `$HOME/protoemu-chg023.ITDskm/runs/chg023` saved [metrics](EVAL-039/candidate-metrics.json). It stopped after extracted STA and did not run Magic DRC or LVS.

| Corner | Setup, CHG-022 / CHG-023 (ns) | Hold, CHG-022 / CHG-023 (ns) | Setup violations, CHG-022 / CHG-023 |
|---|---:|---:|---:|
| Fast | +8.773 / +8.736 | +0.095 / +0.100 | 0 / 0 |
| Typical | +4.669 / +4.690 | +0.272 / +0.278 | 0 / 0 |
| Slow | −2.232 / −2.090 | +0.588 / +0.593 | 842 / 552 |

Worst slow setup improved by 0.142 ns. Slow total negative slack improved from −696.192 ns to −458.247 ns. Hold, routing DRC, antenna, and critical disconnected-pin checks passed. The IHP 8×4 die is unchanged. No slew violations were reported. Capacitance violations fell to 36 fast, 33 typical, and 26 slow.

Opcode bit `core.fetch_instruction[0]` launches 528 of the 552 reported failures, including the worst path to `core.wait_mode[0][1]`. The other 24 launch from `core.fault_pending`. The worst path crosses opcode decode and timing arithmetic on the way to a wait-payload write enable. See the [slow path summary](EVAL-039/path-counts.txt). Use CHG-023 as the next trial base, but keep it unmerged.

```sh
run="$HOME/protoemu-chg023.ITDskm/runs/chg023"
slow="$run/55-openroad-stapostpnr/nom_slow_1p08V_125C"
python3 design/evals/EVAL-030/compare.py design/evals/EVAL-037/candidate-metrics.json "$run/final/metrics.json"
python3 design/evals/EVAL-029/summarize_paths.py "$slow/max.rpt" "$run"/final/nl/*.nl.v
python3 design/evals/EVAL-029/summarize_paths.py "$slow/min.rpt" "$run"/final/nl/*.nl.v
```
