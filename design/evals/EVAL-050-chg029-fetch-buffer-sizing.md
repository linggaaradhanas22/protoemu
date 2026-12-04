# EVAL-050 — Upsize buffers on the CHG-029 fetch path
- Status: done
- Traces to: SPEC-PHY-001, BLK-CORE, BLK-PROGRAM
- Compares: Standard CHG-029 `c4779f4` versus the same design with seven targeted buffer upsizes
- Model: LibreLane 3.1.0.dev4, IHP 8×4, 16.667 ns, extracted STA

The extracted slow-corner path from `host.enabled` through the program mux has a chain of minimum-drive buffers on the mux select logic. In the baseline report, the output arc of `fanout440` alone takes 1.875 ns. Swap seven `sg13cmos5l_buf_1` instances for `sg13cmos5l_buf_4` in the saved post-CTS database. Check that each pin still connects to the same net, legalize placement, and rerun global routing with the standard settings. Keep the RTL, clock, footprint, and routing layer limits fixed. Continue to detailed routing only if there is zero global-route overflow. Keep a 55-minute limit on detailed routing through extracted STA, with a DRC report every five iterations.

```sh
bash design/evals/EVAL-050/resize_fetch.sh "$HOME/protoemu-chg029.gt9ZO0/runs/chg029"
```

Judge the result by the extracted `host.enabled`-to-fetch path, worst setup and hold across corners, failing endpoints, route DRC, and antenna checks. Even if the fetch path improves, the other CHG-029 launch group from `core.fetch_instruction[0]` remains a separate timing concern.

## Extracted results

The continuation finished in 19 min 47 s at `$BUILD_DIR/chg029/fetch-resize.QmTXr5/run`. See the [saved metrics](EVAL-050/candidate-metrics.json). Placement legalized after the swaps, global routing reported zero overflow, and the final netlist retained all seven buffer upgrades. Global-routing and extracted STA configs matched the baseline. The detailed-routing config differed only in how often DRC reports were saved.

| Corner | Setup slack, standard / resized (ns) | Hold slack, standard / resized (ns) | Setup violations, standard / resized |
|---|---:|---:|---:|
| Fast | +9.085252 / +9.155875 | +0.087519 / +0.102545 | 0 / 0 |
| Typical | +5.030652 / +5.034562 | +0.279848 / +0.279193 | 0 / 0 |
| Slow | −1.649717 / −1.687491 | +0.595359 / +0.594908 | 306 / 130 |

The slow setup total negative slack improved from −115.285754 to −59.105973 ns. The original path from `host.enabled` to `core.fetch_instruction[18]` improved from −1.649717 to −1.139298 ns, but the path from the same launch flop to fetch bit 1 became worst at −1.687491 ns. That path runs through a different branch with unchanged minimum-drive buffers, including `fanout457` (1.586 ns on the extracted path). The worst reported path from `core.fetch_instruction[0]` ends at `capture.slot[0].deadline[16]` with −1.006786 ns slack.

Hold passed at all three corners. Routing DRC, antenna, and critical disconnected-pin checks passed. Two slow-corner slew violations and 47 slow-corner capacitance violations remain. Magic DRC and LVS were not run. Keep standard CHG-029 as the measured baseline by worst slack. This candidate narrowed the failing set but does not meet 60 MHz. If another sizing trial is approved, use the failing paths across fetch bits to select branches instead of following only the single worst path.

```sh
run="$BUILD_DIR/chg029/fetch-resize.QmTXr5/run"
python3 design/evals/EVAL-030/compare.py design/evals/EVAL-047/candidate-metrics.json "$run/final/metrics.json"
python3 design/evals/EVAL-029/summarize_paths.py "$run/16-openroad-stapostpnr/nom_slow_1p08V_125C/max.rpt" "$run"/final/nl/*.nl.v
```
