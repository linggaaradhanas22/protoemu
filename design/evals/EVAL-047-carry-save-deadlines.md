# EVAL-047 — Carry-save deadline and timeout sums
- Status: done
- Traces to: BLK-CORE, SPEC-PHY-001, SPEC-RST-001
- Compares: CHG-029 `c4779f4` versus CHG-023 `c32e04f`
- Model: Core-level Boolector equivalence, Icarus Verilog simulation, and extracted LibreLane STA at 16.667 ns on IHP 8×4

CHG-023's worst routed path crosses opcode decode and timing arithmetic before enabling a wait-payload write. Replace two serial additions into `target` with a carry-save stage and a final adder. Form `expiry` from the same carry-save terms instead of waiting for the final target sum. Keep the separate `offset + imm` range check. The arithmetic is still modulo 2²⁴; the issue, retry, and fault conditions stay on the same edges. EVAL-019 tried related arithmetic in a placement-only probe with a stubbed host. This trial measures the full routed design.

```sh
(cd runs/worktrees/protoemu-chg029 && bash scripts/lint.sh)
bash design/evals/EVAL-043/prove_core.sh c32e04f c4779f4
bash design/evals/EVAL-031/compare_rtl.sh runs/worktrees/protoemu-chg029 \
  COCOTB_TEST_MODULES=test_issue_core,test_contention,test_integration,test_system_ps2
bash design/evals/EVAL-031/prove_reset.sh runs/worktrees/protoemu-chg029
bash design/evals/EVAL-031/harden.sh c4779f4 chg029 --sta-only
```

Lint passed. The core miter against CHG-023 passed its base case and induction in 9 s. It compares persistent core state, control, and qualified transfer data, not full-chip equivalence.

All four focused simulations passed, including TEST-SYS-012. All 11 contention scenarios matched the frozen pin traces. The candidate worktree records the results in `test/sim_build/chg019-compare-c4779f43eb38/results.xml` (seed `1795871491`). Boolector passed the composed reset proof in 96 s. The status is in `test/sim_build/formal/chg019.Rs6xf0/proof/status`.

The first hardening attempt stopped before routing because Docker Desktop's Linux engine was unavailable. The rerun on the same revision saved [extracted metrics](EVAL-047/candidate-metrics.json) at `$HOME/protoemu-chg029.gt9ZO0/runs/chg029`. It did not run Magic DRC or LVS.

| Corner | Setup slack, CHG-023 / CHG-029 (ns) | Hold slack, CHG-023 / CHG-029 (ns) | Setup violations, CHG-023 / CHG-029 |
|---|---:|---:|---:|
| Fast | +8.736 / +9.085 | +0.100 / +0.088 | 0 / 0 |
| Typical | +4.690 / +5.031 | +0.278 / +0.280 | 0 / 0 |
| Slow | −2.090 / −1.650 | +0.593 / +0.595 | 552 / 306 |

Worst slow setup improved by 0.440 ns. Slow total negative slack improved from −458.247 ns to −115.286 ns. Standard cell area rose from 673,928 to 678,223 µm² and the 8×4 footprint stayed fixed. All hold checks passed. The router reported no DRC or antenna violations. STA reported two slew violations and capacitance violations at all three corners (61 fast, 52 typical, 48 slow). No critical pin is disconnected.

The [slow path summary](EVAL-047/path-counts.txt) shows 284 failures launched from opcode bit `core.fetch_instruction[0]` and 22 from `host.enabled`. The worst path now crosses arbitration, the net derived from `core.pc[0][0]` and `core.pc[1][0]`, and two program mux cells before reaching instruction bit 18. The worst path from the opcode bit improved from −2.090 ns to −0.916 ns. Keep CHG-029 isolated as the next trial base. It does not yet meet 60 MHz.

```sh
run="$HOME/protoemu-chg029.gt9ZO0/runs/chg029"
slow="$run/55-openroad-stapostpnr/nom_slow_1p08V_125C"
python3 design/evals/EVAL-030/compare.py design/evals/EVAL-039/candidate-metrics.json "$run/final/metrics.json"
python3 design/evals/EVAL-029/summarize_paths.py "$slow/max.rpt" "$run"/final/nl/*.nl.v
python3 design/evals/EVAL-029/summarize_paths.py "$slow/min.rpt" "$run"/final/nl/*.nl.v
```
