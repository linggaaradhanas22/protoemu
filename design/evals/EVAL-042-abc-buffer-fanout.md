# EVAL-042 — Test ABC fanout on CHG-022
- Status: running
- Traces to: SPEC-PHY-001, BLK-CORE
- Compares: Standard CHG-022 `3236099` versus the same RTL with ABC `buffer -N 32`
- Model: LibreLane 3.1.0.dev4, 16.667 ns, IHP 8×4, extracted STA only

Five buffers on CHG-022's worst routed path already appear in its synthesis netlist. The generated `DELAY 4` ABC script runs `buffer -c -N 10` even though `SYNTH_ABC_BUFFERING` is false. Raise the ABC fanout limit from 10 to 32 for an isolated run. This may reduce buffer depth at the cost of load per stage. OpenROAD still runs its normal electrical and timing repair. Do not change the RTL, SDC, PDK, or board target.

```sh
bash design/evals/EVAL-042/run.sh "$HOME/protoemu-chg022.hO3jhO/runs/chg022"
```

The wrapper checks the reference metrics and copies the generated ABC script with only the fanout argument changed. The isolated trial at `$HOME/protoemu-chg022.yRIY40/runs/chg022` loaded the override. Compare the synthesized and routed buffer depths, all setup and hold corners, electrical violations, and routing DRC before considering this setting for a later candidate.
