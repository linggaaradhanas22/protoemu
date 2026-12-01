# EVAL-037 — Separate execute operands from retry arbitration
- Status: done
- Traces to: BLK-CORE, SPEC-PHY-001, SPEC-RST-001
- Compares: CHG-022 `3236099` versus CHG-021 `2cdabb7`
- Model: Icarus Verilog simulation and LibreLane extracted STA at 16.667 ns on the IHP 8×4 template

This trial moves execute-only operands and address arithmetic off the scheduler's context mux. The existing `fetch_ctx` identifies the execute context. CAP retry operands and interval arithmetic use the scheduler's chosen context. No new stage or public interface is added.

```sh
(cd runs/worktrees/protoemu-chg022 && bash scripts/lint.sh)
bash design/evals/EVAL-031/compare_rtl.sh runs/worktrees/protoemu-chg022 \
  COCOTB_TEST_MODULES=test_issue_core,test_contention,test_integration
bash design/evals/EVAL-031/prove_reset.sh runs/worktrees/protoemu-chg022
bash design/evals/EVAL-031/harden.sh 3236099 chg022 --sta-only
```

Lint and the three focused tests passed on `3236099`, with no skips. All 11 contention scenarios matched the frozen pin trace. The boundary integration test also passed its STOP, reset, deselect, fault, and reload checks. The cocotb result is in the candidate worktree at `test/sim_build/chg019-compare-3236099d5e39/results.xml` (seed `1795810675`).

The candidate reset proof passed its base case and temporal induction with Boolector in 237 s elapsed. The raw status is in `test/sim_build/formal/chg019.4j8AXa/proof/status` in the candidate worktree. The proof checks reset independence, not equivalence to frozen RTL.

## Extracted timing

The run at `$HOME/protoemu-chg022.hO3jhO/runs/chg022` saved [metrics](EVAL-037/candidate-metrics.json) and exited after STA. This exit does not indicate timing passed. The timing checker, Magic DRC, and LVS run later and were skipped.

| Corner | Setup slack, CHG-021 / CHG-022 (ns) | Hold slack, CHG-021 / CHG-022 (ns) | Setup violations, CHG-021 / CHG-022 |
|---|---:|---:|---:|
| Fast | +7.969 / +8.773 | +0.101 / +0.095 | 0 / 0 |
| Typical | +3.404 / +4.669 | +0.277 / +0.272 | 0 / 0 |
| Slow | −4.295 / −2.232 | +0.592 / +0.588 | 1,120 / 842 |

Worst setup improved by 2.063 ns over CHG-021 and by 0.140 ns over the repaired CHG-019 trial. Slow total negative slack is −696.192 ns, down in magnitude from −2,739.481 ns on CHG-021. Setup still fails at 60 MHz. Hold, routing DRC, and the critical disconnected-pin check passed. No antenna or slew violations were reported. Capacitance violations remain: 44 fast, 39 typical, and 36 slow. The die is unchanged.

`core.fetch_ctx` launches 834 of the 842 failing paths in the slow report. The worst path goes to `core.regs[11][2]`. It crosses nine buffers before its first logic gate, then goes through logic that selects the capture result stamp and computes the interval. The worst path to the host FIFO shares the first nine buffers, then goes through the execute read-bank cone. See the [path summary](EVAL-037/path-counts.txt).

Keep CHG-022 unmerged. [EVAL-040](EVAL-040-chg022-post-global-route-repair.md) applies the earlier physical repair to its checkpoint. [EVAL-041](EVAL-041-fetch-read-bank-split.md) separates the execute read-bank load from `fetch_ctx` in RTL.

```sh
run="$HOME/protoemu-chg022.hO3jhO/runs/chg022"
slow="$run/55-openroad-stapostpnr/nom_slow_1p08V_125C"
python3 design/evals/EVAL-030/compare.py design/evals/EVAL-035/sta-metrics.json "$run/final/metrics.json"
python3 design/evals/EVAL-029/summarize_paths.py "$slow/max.rpt" "$run"/final/nl/*.nl.v
python3 design/evals/EVAL-029/summarize_paths.py "$slow/min.rpt" "$run"/final/nl/*.nl.v
```
