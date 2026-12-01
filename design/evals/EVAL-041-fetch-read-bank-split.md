# EVAL-041 — Separate the execute read-bank selector
- Status: done
- Traces to: BLK-CORE, SPEC-PHY-001, SPEC-RST-001
- Compares: CHG-024 `9cee7ed` versus CHG-022 `3236099`
- Model: Icarus Verilog simulation, formal reset proof, and LibreLane extracted STA at 16.667 ns on IHP 8×4

Use a separate flop for the execute register and timestamp read bank. Capture it on the existing fetch edge. Leave control, arbitration, and retry operands on their existing paths. The reset relation checks that the two selectors agree for a live fetch after interpreting the read-bank bit's inverted polarity.

```sh
(cd runs/worktrees/protoemu-chg024 && bash scripts/lint.sh)
bash design/evals/EVAL-031/compare_rtl.sh runs/worktrees/protoemu-chg024 \
  COCOTB_TEST_MODULES=test_issue_core,test_contention,test_integration
bash design/evals/EVAL-031/prove_reset.sh runs/worktrees/protoemu-chg024
bash design/evals/EVAL-031/harden.sh 9cee7ed chg024 --sta-only
```

Lint and all three focused tests passed with no failures or skips. All 11 contention scenarios matched frozen `1ad975f` at the pins. The boundary test also passed its STOP, reset, deselect, fault, and reload checks. Cocotb results are in `test/sim_build/chg019-compare-9cee7ed33879/results.xml` in the candidate worktree (seed `1795816606`).

Boolector passed the composed reset proof's base case and induction in 234 s elapsed. The proof included the read-bank agreement assertion for live fetches. The candidate worktree records `PASS` in `test/sim_build/formal/chg019.flQXfO/proof/status`. This is a candidate reset proof, not an equivalence proof against frozen RTL.

## Extracted results

LibreLane finished extracted STA and saved the [metrics](EVAL-041/candidate-metrics.json) in `$HOME/protoemu-chg024.WBLDk6/runs/chg024`. After that, the shell wrapper exited nonzero with `ot: command not found`. The current wrapper passes Bash's syntax check and has no `ot` command. Use the saved STA metrics, not the wrapper exit code, to assess timing. This run did not include Magic DRC or LVS.

| Corner | Setup, CHG-022 / CHG-024 (ns) | Hold, CHG-022 / CHG-024 (ns) | Setup violations, CHG-022 / CHG-024 |
|---|---:|---:|---:|
| Fast | +8.773 / +8.306 | +0.095 / +0.108 | 0 / 0 |
| Typical | +4.669 / +4.011 | +0.272 / +0.287 | 0 / 0 |
| Slow | −2.232 / −3.267 | +0.588 / +0.606 | 842 / 811 |

Worst slow setup fell by 1.036 ns. Slow total negative slack worsened from −696.192 ns to −1,336.739 ns. Hold, routing DRC, and critical disconnected-pin checks passed. The die size stayed unchanged. The router reported one antenna violation and STA reported no slew violations. Capacitance violations fell to 39 fast, 36 typical, and 35 slow.

Synthesis and routing kept `core.fetch_ctx` and `core.fetch_read_bank_n` as separate flops. The longest buffer-only chain to a non-buffer sink fell from 17 levels on the old select net to 4 on control and 13 on the read bank. Neither selector launches a violation in the slow report. Instead, `host.enabled` launches 777 of the 811 reported failures. The worst path ends at `core.regs[15][5]`. See the [path summary](EVAL-041/path-counts.txt).

Do not adopt CHG-024. The split shortened the selector buffer chains, but the new bottleneck worsened overall setup. CHG-023 remains the best measured candidate at −2.090 ns.

```sh
run="$HOME/protoemu-chg024.WBLDk6/runs/chg024"
slow="$run/55-openroad-stapostpnr/nom_slow_1p08V_125C"
python3 design/evals/EVAL-030/compare.py design/evals/EVAL-037/candidate-metrics.json "$run/final/metrics.json"
python3 design/evals/EVAL-029/summarize_paths.py "$slow/max.rpt" "$run"/final/nl/*.nl.v
python3 design/evals/EVAL-029/summarize_paths.py "$slow/min.rpt" "$run"/final/nl/*.nl.v
```
