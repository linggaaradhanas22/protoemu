# EVAL-042 — Test ABC fanout on CHG-022
- Status: done
- Traces to: SPEC-PHY-001, BLK-CORE
- Compares: Standard CHG-022 `3236099` versus the same RTL with ABC `buffer -N 32`
- Model: LibreLane 3.1.0.dev4, 16.667 ns, IHP 8×4, extracted STA only

Five buffers on CHG-022's worst routed path already appear in its synthesis netlist. The generated `DELAY 4` ABC script runs `buffer -c -N 10` even though `SYNTH_ABC_BUFFERING` is false. Raise the ABC fanout limit from 10 to 32 for an isolated run. This may reduce buffer depth at the cost of load per stage. OpenROAD still runs its normal electrical and timing repair. Do not change the RTL, SDC, PDK, or board target.

```sh
bash design/evals/EVAL-042/run.sh "$HOME/protoemu-chg022.hO3jhO/runs/chg022"
```

The synthesis log confirms ABC loaded the override. The only script difference from the standard run was `-N 10` to `-N 32`.

## Extracted results

LibreLane finished STA and saved the [metrics](EVAL-042/candidate-metrics.json) in `$HOME/protoemu-chg022.yRIY40/runs/chg022`. The older wrapper then exited nonzero with `json: command not found`. The saved reports are available. This run did not include Magic DRC or LVS.

| Corner | Setup, standard / N32 (ns) | Hold, standard / N32 (ns) | Setup violations, standard / N32 |
|---|---:|---:|---:|
| Fast | +8.773 / +8.185 | +0.095 / +0.102 | 0 / 0 |
| Typical | +4.669 / +3.741 | +0.272 / +0.280 | 0 / 0 |
| Slow | −2.232 / −3.832 | +0.588 / +0.599 | 842 / 1,104 |

Worst setup fell by 1.600 ns. Slow total negative slack worsened from −696.192 ns to −1,979.029 ns. Hold and routing DRC passed. No antenna, slew, or critical disconnected-pin violations were reported. Capacitance violations fell to 22 fast, 22 typical, and 17 slow. The die dimensions did not change.

The maximum buffer-only depth from `core.fetch_ctx` fell from 9 to 6 at synthesis, but grew from 17 to 18 after routing. The worst path crosses 16 buffers before its first logic gate, compared with 9 in the standard run. It starts at `core.fetch_ctx` and ends at `host.payload.context_fifo[1].egress[7][1]`. See the [path summary](EVAL-042/path-counts.txt). Do not carry this override into later candidates.

```sh
run="$HOME/protoemu-chg022.yRIY40/runs/chg022"
slow="$run/55-openroad-stapostpnr/nom_slow_1p08V_125C"
python3 design/evals/EVAL-030/compare.py design/evals/EVAL-037/candidate-metrics.json "$run/final/metrics.json"
python3 design/evals/EVAL-029/summarize_paths.py "$slow/max.rpt" "$run"/final/nl/*.nl.v
python3 design/evals/EVAL-029/summarize_paths.py "$slow/min.rpt" "$run"/final/nl/*.nl.v
```
