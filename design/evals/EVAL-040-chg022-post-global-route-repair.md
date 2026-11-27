# EVAL-040 — Repair timing after global route on CHG-022
- Status: done
- Traces to: SPEC-PHY-001, BLK-CORE, BLK-DRIVE, BLK-CAPTURE
- Compares: Standard CHG-022 `3236099` versus CHG-022 with EVAL-036 physical repair
- Model: LibreLane 3.1.0.dev4, IHP 8×4, 16.667 ns, extracted STA only

CHG-022 has the best measured worst setup slack at the start of this trial. Apply the EVAL-036 repair from its own global-route checkpoint. Keep RTL and timing constraints unchanged.

```sh
bash design/evals/EVAL-036/post_grt.sh "$HOME/protoemu-chg022.hO3jhO/runs/chg022"
```

## Extracted results

The run at `$HOME/protoemu-chg022.hO3jhO/runs/eval036-postgrt.pZ5xmN` saved [metrics](EVAL-040/candidate-metrics.json). It stopped after STA, before the timing checker, Magic DRC, and LVS.

| Corner | Setup slack before / after (ns) | Hold slack before / after (ns) | Setup violations before / after |
|---|---:|---:|---:|
| Fast | +8.773 / +8.671 | +0.095 / +0.101 | 0 / 0 |
| Typical | +4.669 / +4.496 | +0.272 / +0.277 | 0 / 0 |
| Slow | −2.232 / −2.506 | +0.588 / +0.594 | 842 / 844 |

Worst setup lost 0.274 ns, and slow total negative slack worsened from −696.192 ns to −795.768 ns. The same worst path runs from `core.fetch_ctx` to `core.regs[11][2]`. See the [slow path summary](EVAL-040/path-counts.txt).

Hold, routing DRC, antenna, and critical disconnected-pin checks passed. The die dimensions stayed unchanged. No slew violations were reported. Capacitance violations fell to 35 fast, 30 typical, and 25 slow. Keep standard CHG-022 as the reference; do not adopt this repair.

```sh
run="$HOME/protoemu-chg022.hO3jhO/runs/eval036-postgrt.pZ5xmN"
slow="$run/17-openroad-stapostpnr/nom_slow_1p08V_125C"
python3 design/evals/EVAL-030/compare.py design/evals/EVAL-037/candidate-metrics.json "$run/final/metrics.json"
python3 design/evals/EVAL-029/summarize_paths.py "$slow/max.rpt" "$run"/final/nl/*.nl.v
python3 design/evals/EVAL-029/summarize_paths.py "$slow/min.rpt" "$run"/final/nl/*.nl.v
```
