# EVAL-049 — Repair setup after global routing on CHG-029
- Status: done
- Traces to: SPEC-PHY-001, BLK-CORE, BLK-PROGRAM
- Compares: Standard CHG-029 `c4779f4` versus the same RTL with post-global-route timing repair
- Model: LibreLane 3.1.0.dev4, IHP 8×4, 16.667 ns, extracted STA

CHG-029 gives a clean detailed route with −1.650 ns worst setup slack and 306 failing endpoints at the slow corner. CHG-030 has yet to finish detailed routing, so use the known routable design to test setup repair directly. Start from its global-route checkpoint. Enable post-global-route timing repair, set a 0.20 ns setup margin, and request repair across all failing endpoints. Keep the normal hold repair, original routing settings, clock constraint, and footprint. Prior repair on CHG-022 regressed timing (EVAL-040), so require extracted results before judging this trial.

```sh
bash design/evals/EVAL-049/repair.sh "$HOME/protoemu-chg029.gt9ZO0/runs/chg029"
```

The run is at `runs/chg029/repair.2gtkkL/` with a 55 minute limit. Compare setup and hold at each corner, failing endpoints, routing DRC, antenna, and electrical checks with EVAL-047. Extracted STA is not full sign-off. Neither CHG-030 run was stopped for this trial.

## Extracted results

The run finished in 28 min 34 s and returned 0. It stopped after extracted STA, before the timing checkers, Magic DRC, and LVS. See the [saved metrics](EVAL-049/candidate-metrics.json).

| Corner | Setup slack before / after (ns) | Hold slack before / after (ns) | Setup violations before / after |
|---|---:|---:|---:|
| Fast | +9.085 / +9.157 | +0.088 / +0.103 | 0 / 0 |
| Typical | +5.031 / +5.014 | +0.280 / +0.280 | 0 / 0 |
| Slow | −1.650 / −1.738 | +0.595 / +0.596 | 306 / 265 |

Slow total negative slack improved from −115.286 ns to −84.978 ns, but worst slack lost 0.088 ns. The worst path still starts at `host.enabled` and ends at the fetch instruction register. The endpoint changed from bit 18 to bit 1. The next worst launch group is `core.fetch_instruction[0]`, with 246 failing paths and worst slack of −0.810 ns in the path report.

Hold, routing DRC, antenna, and critical disconnected-pin checks passed. Two slow-corner slew violations remain. The resizer loaded all three timing libraries but reported no setup or hold violations in its pre-extraction view. Missing-route warnings also appeared during that step. Those warnings are not the final connectivity result, and the extracted timing supersedes the estimate. Keep standard CHG-029 as the best measured baseline. Do not adopt this repair.

```sh
run=runs/chg029/repair.2gtkkL/run
slow="$run/17-openroad-stapostpnr/nom_slow_1p08V_125C"
python3 design/evals/EVAL-030/compare.py design/evals/EVAL-047/candidate-metrics.json "$run/final/metrics.json"
python3 design/evals/EVAL-029/summarize_paths.py "$slow/max.rpt" "$run"/final/nl/*.nl.v
python3 design/evals/EVAL-029/summarize_paths.py "$slow/min.rpt" "$run"/final/nl/*.nl.v
```
