# EVAL-035 — Core wait lookahead RTL trial
- Status: done
- Traces to: BLK-CORE, BLK-TIMER, BLK-DRIVE, SPEC-PHY-001, SPEC-RST-001
- Compares: CHG-021 `2cdabb7` versus frozen `1ad975f`, CHG-019 `52fd92d`, and CHG-020 `7a44efc`
- Model: Icarus Verilog RTL simulation, formal reset proof, and LibreLane hardening at 16.667 ns on the IHP 8×4 template

## Candidate

Compute and register the predicates for `cycle + 1` on each edge. Compare the held target unless this edge installs a timed wait in that context. A new `DRIVE` or `GUARD` wait is already known to be future at installation, so its next-cycle equality result supplies both predicates. The reset relation checks the new bits when the corresponding wait kind uses them. No change to ports, encodings, or timing constraints.

## Reproduce

```sh
# In the experiment/chg021 worktree at 2cdabb7:
bash scripts/lint.sh
bash scripts/sim.sh COCOTB_TEST_MODULES=test_issue_core SIM_BUILD=sim_build/chg021-unit \
  COCOTB_RESULTS_FILE=sim_build/chg021-unit/results.xml COCOTB_PLUSARGS=+NO_WAVES

# In the main worktree:
bash design/evals/EVAL-031/compare_rtl.sh runs/worktrees/protoemu-chg021
bash design/evals/EVAL-031/prove_reset.sh runs/worktrees/protoemu-chg021
bash design/evals/EVAL-031/harden.sh 2cdabb7 chg021
```

## Functional results

Lint and TEST-UNIT-001 passed. A stalled drive with deadline `0x000000` retried successfully when credit arrived at `0xFFFFFF`. It faulted without issuing a request when credit first arrived on the deadline itself. A fence installed at `0xFFFFFF` retired at `0x000000` and allowed the next fetch at `0x000001`. The existing test also checks a guard hit while another context is executing. For direct jumps in the unit test's synthetic timer, supply the predecessor edge when the test needs the registered predicate at the destination.

The candidate reset proof passed the base case and induction with Boolector in 128 s. The proof ran at the existing depth with a 600 s limit. The status is in `test/sim_build/formal/chg019.OzCXyt/proof/status` in the candidate worktree. This is a reset independence proof, not a proof of equivalence with frozen RTL.

All 16 selected cocotb tests passed, with no failures or skips. The side-by-side simulation matched frozen `1ad975f` at the pins in all 11 contention scenarios. The boundary integration test also passed its STOP, reset, deselect, fault, and reload checks. Results are in `test/sim_build/chg019-compare-2cdabb707767/results.xml` in the candidate worktree (seed `1795810410`).

## Extracted timing

The run at `$HOME/protoemu-chg021.9sQ8oO/runs/chg021` finished routing and extracted STA. The [STA metrics](EVAL-035/sta-metrics.json) come from the STA step's `state_out.json`. The [final metrics](EVAL-035/final-metrics.json) report the same timing results.

| Corner | Setup slack (ns) | Hold slack (ns) | Setup violations |
|---|---:|---:|---:|
| Fast | +7.969 | +0.101 | 0 |
| Typical | +3.404 | +0.277 | 0 |
| Slow | −4.295 | +0.592 | 1,120 |

Worst setup regressed by 1.117 ns versus CHG-020 and 1.223 ns versus CHG-019. It remains 0.491 ns better than frozen `1ad975f`. Slow total negative slack is −2,739.481 ns. Hold passed at all corners. Routing DRC and the critical disconnected-pin check passed. The 8×4 die is unchanged. No slew violations were reported. Capacitance violations remain at all corners: 46 fast, 43 typical, and 38 slow.

The worst path is `core.wait_kind[0][0]` to `core.wait_target[1][2]`. It crosses the high-fanout arbitration path and the select pin of `_40651_`, a mux between bits from `core.regs[3]` and `core.regs[11]`. The shared timer no longer launches the worst paths in the capped report. Targeted STA also finds setup failures into and out of all four new predicate flops. See the [path summary](EVAL-035/path-counts.txt).

## Full-flow result

Magic DRC, illegal-overlap checks, Netgen LVS, and routing antenna checks reported zero violations. The flow skipped KLayout DRC and RTL-to-netlist equivalence under its existing configuration. It saved the final views and exited with code 1 because the slow corner failed setup. CHG-021 was not adopted.

```sh
run="$HOME/protoemu-chg021.9sQ8oO/runs/chg021"
slow="$run/55-openroad-stapostpnr/nom_slow_1p08V_125C"
python3 design/evals/EVAL-030/compare.py design/evals/EVAL-033/candidate-metrics.json design/evals/EVAL-035/sta-metrics.json
python3 design/evals/EVAL-029/summarize_paths.py "$slow/max.rpt" "$run"/52-openroad-fillinsertion/*.nl.v
python3 design/evals/EVAL-029/summarize_paths.py "$slow/min.rpt" "$run"/52-openroad-fillinsertion/*.nl.v
pdk_root=$(python3 -c 'import json, sys; print(json.load(open(sys.argv[1]))["PDK_ROOT"])' "$run/resolved.json")
docker run --rm --network none -v "$run:/run:ro" -v "$pdk_root/ihp-sg13cmos5l:/pdk:ro" \
  -v "$PWD/design/evals/EVAL-035:/eval:ro" --entrypoint openroad ghcr.io/librelane/librelane:3.1.0.dev4 \
  -no_init -exit /eval/check_wait_sta.tcl
```
