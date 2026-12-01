# EVAL-046 — Qualify fetch data after the read register
- Status: done
- Traces to: BLK-PROGRAM, BLK-CORE, SPEC-PHY-001, SPEC-RST-001
- Compares: CHG-028 `4dae574` RTL versus CHG-027 `d37c56a`
- Model: Icarus Verilog simulation, Boolector, and extracted LibreLane STA at 16.667 ns on IHP 8×4

Remove late request qualification from the program store's read-register input. Mask the registered word with the registered response flags so uncommitted words do not reach the core. Compare setup into the read register and setup from the new response mask. Check hold, routing, and electrical limits. The read register now samples every cycle, which may increase switching activity.

```sh
(cd runs/worktrees/protoemu-chg028 && bash scripts/lint.sh && bash scripts/formal_reset.sh store)
(cd runs/worktrees/protoemu-chg028 && bash scripts/sim.sh COCOTB_TEST_MODULES=test_blocks \
  COCOTB_TEST_FILTER=test_program_store_visibility SIM_BUILD=sim_build/chg028-store \
  COCOTB_RESULTS_FILE=sim_build/chg028-store/results.xml)
bash design/evals/EVAL-043/prove_core.sh d37c56a 2cb3ad9 --independent-invalid-instruction
bash design/evals/EVAL-031/compare_rtl.sh runs/worktrees/protoemu-chg028 \
  COCOTB_TEST_MODULES=test_issue_core,test_contention,test_integration,test_system_ps2
bash design/evals/EVAL-031/prove_reset.sh runs/worktrees/protoemu-chg028
bash design/evals/EVAL-031/harden.sh 4dae574 chg028 --sta-only
```

Lint passed. A core miter held successful fetch data equal and allowed the two cores to receive different instruction data on invalid or faulted responses. The proof passed the base case and induction in 12 s. It checks persistent core state, control, and qualified transfer data, not full-chip equivalence.

The standalone `store` freshness proof initially failed on both CHG-027 and CHG-028. Its scoreboard counted writes on the first edge out of reset even though `reset_released` blocks them. The candidate's proof-only commit `2cb3ad9` matches that gate and does not require a pending response to survive reset. With the corrected harness, CHG-028 passed the `store` proof in 3 s. The RTL in `2cb3ad9` is identical to the routed revision `4dae574`.

Four focused simulations passed with seed `1795843522`: issue-context isolation, contention, load/run/stop boundaries, and the PS/2 receiver (TEST-SYS-012). All 11 contention scenarios matched the frozen pin traces. The simulation record is `test/sim_build/chg019-compare-4dae574376b7/results.xml` in the candidate worktree.

The program-store visibility unit test (TEST-UNIT-002) also passed on `2cb3ad9` with seed `1795843891`. It checked all 128 addresses, response timing, faults, and reset. Its result is in `test/sim_build/chg028-store/results.xml` in the candidate worktree.

Boolector passed the composed reset proof's base case and induction in 122 s (`test/sim_build/formal/chg019.Ic1nuP/proof/status`). This proves reset independence, not full-chip equivalence to frozen RTL.

## Extracted results

The run at `$HOME/protoemu-chg028.Ujpfu0/runs/chg028` saved [metrics](EVAL-046/candidate-metrics.json). It stopped after extracted STA and did not run Magic DRC or LVS.

| Corner | Setup slack, CHG-023 / CHG-027 / CHG-028 (ns) | Hold slack, CHG-023 / CHG-027 / CHG-028 (ns) | Setup violations, CHG-023 / CHG-027 / CHG-028 |
|---|---:|---:|---:|
| Fast | +8.736 / +8.809 / +8.516 | +0.100 / +0.099 / +0.102 | 0 / 0 / 0 |
| Typical | +4.690 / +4.543 / +4.311 | +0.278 / +0.276 / +0.279 | 0 / 0 / 0 |
| Slow | −2.090 / −2.472 / −2.821 | +0.593 / +0.591 / +0.595 | 552 / 219 / 1,093 |

Worst setup fell by 0.349 ns from CHG-027. Slow total negative slack widened from −133.332 ns to −1,466.992 ns (CHG-023: −458.247 ns). The footprint stayed 8×4. Standard cell area decreased from 678,662 to 672,039 µm². Hold, routing DRC, antenna, and critical disconnected-pin checks passed. No slew violations were reported. Capacitance violations fell to 18 fast, 15 typical, and 14 slow. STA still reported 343 fanout violations per corner.

The [slow path report summary](EVAL-046/path-counts.txt) shows no paths to `store.read_word` or through the response flags among the 1,000 reported setup failures. All 1,000 launch from `core.fetch_ctx`, with the worst ending at `drive.live[2]`. The worst path includes a long selector buffer chain before `core.target_base[0]`. The cap leaves the remaining failing endpoints unclassified. Do not adopt CHG-028. CHG-023 remains the best measured base by worst slack.

```sh
run="$HOME/protoemu-chg028.Ujpfu0/runs/chg028"
slow="$run/55-openroad-stapostpnr/nom_slow_1p08V_125C"
python3 design/evals/EVAL-030/compare.py design/evals/EVAL-045/candidate-metrics.json "$run/final/metrics.json"
python3 design/evals/EVAL-030/compare.py design/evals/EVAL-039/candidate-metrics.json "$run/final/metrics.json"
python3 design/evals/EVAL-029/summarize_paths.py "$slow/max.rpt" "$run"/final/nl/*.nl.v
python3 design/evals/EVAL-029/summarize_paths.py "$slow/min.rpt" "$run"/final/nl/*.nl.v
```
