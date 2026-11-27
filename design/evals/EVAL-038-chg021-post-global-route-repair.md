# EVAL-038 — Repair timing after global route on CHG-021
- Status: done
- Traces to: SPEC-PHY-001, BLK-CORE, BLK-DRIVE, BLK-TIMER
- Compares: Standard CHG-021 `2cdabb7` versus CHG-021 with EVAL-036 physical repair
- Model: LibreLane 3.1.0.dev4, IHP 8×4, 16.667 ns, extracted STA only

On CHG-019, the same repair recovered 0.700 ns, but the worst path still went through a core wait-target comparison. Test the physical repair with CHG-021's registered wait predicates. Use that candidate's own global-route checkpoint. No RTL or tracked flow settings change.

```sh
bash design/evals/EVAL-036/post_grt.sh "$HOME/protoemu-chg021.9sQ8oO/runs/chg021"
```

## Extracted results

The run saved [metrics](EVAL-038/candidate-metrics.json) in `$HOME/protoemu-chg021.9sQ8oO/runs/eval036-postgrt.9Anj7c`. It stopped at extracted STA, before the timing checker, Magic DRC, and LVS.

| Corner | Setup slack before / after (ns) | Hold slack before / after (ns) | Setup violations before / after |
|---|---:|---:|---:|
| Fast | +7.969 / +8.378 | +0.101 / +0.099 | 0 / 0 |
| Typical | +3.404 / +4.020 | +0.277 / +0.275 | 0 / 0 |
| Slow | −4.295 / −3.361 | +0.592 / +0.590 | 1,120 / 1,106 |

Worst setup improved by 0.934 ns over standard CHG-021. Slow total negative slack improved from −2,739.481 ns to −1,866.259 ns. Worst setup still trails repaired CHG-019 by 0.989 ns and standard CHG-022 by 1.129 ns. Hold passed at all corners. Routing DRC and the critical disconnected-pin check passed, and the antenna metrics are clear. The die is unchanged. No slew violations were reported. Capacitance violations fell to 38 fast, 34 typical, and 30 slow.

The worst path still launches at `core.wait_kind[0][0]`, but now ends at `core.regs[2][5]`. The slow report shows no recovery or removal failures. See [path counts](EVAL-038/path-counts.txt). Do not adopt this run. Continue with the CHG-022 branch and its follow-up trials.

```sh
run="$HOME/protoemu-chg021.9sQ8oO/runs/eval036-postgrt.9Anj7c"
slow="$run/17-openroad-stapostpnr/nom_slow_1p08V_125C"
python3 design/evals/EVAL-030/compare.py design/evals/EVAL-035/sta-metrics.json "$run/final/metrics.json"
python3 design/evals/EVAL-029/summarize_paths.py "$slow/max.rpt" "$run"/final/nl/*.nl.v
python3 design/evals/EVAL-029/summarize_paths.py "$slow/min.rpt" "$run"/final/nl/*.nl.v
```
