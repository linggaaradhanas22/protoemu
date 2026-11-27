# EVAL-036 — Repair timing after global route on CHG-019
- Status: done
- Traces to: SPEC-PHY-001, BLK-CORE, BLK-DRIVE, BLK-CAPTURE
- Compares: CHG-019's standard run versus repair from its own global-route checkpoint
- Model: LibreLane 3.1.0.dev4, IHP 8×4, 16.667 ns, extracted STA only

At the start of this trial, CHG-019 had the best slow-corner worst setup slack of the completed RTL trials. EVAL-030 tested extra repair on frozen RTL, before the local flush changes. This trial enabled post-global-route design and timing repair on CHG-019 with a 0.20 ns setup repair margin. The clock period, constraints, and tracked flow settings did not change.

```sh
bash design/evals/EVAL-036/post_grt.sh "$HOME/protoemu-chg019.CyAASO/runs/chg019"
```

## Results

The run saved [extracted metrics](EVAL-036/candidate-metrics.json) in `$HOME/protoemu-chg019.CyAASO/runs/eval036-postgrt.MGoVPl`. The flow stopped at extracted STA. Exit success does not mean timing passed: the setup checker runs after that stop point.

| Corner | Setup slack before / after (ns) | Hold slack before / after (ns) | Setup violations before / after |
|---|---:|---:|---:|
| Fast | +8.396 / +8.696 | +0.101 / +0.097 | 0 / 0 |
| Typical | +4.147 / +4.586 | +0.283 / +0.274 | 0 / 0 |
| Slow | −3.072 / −2.372 | +0.605 / +0.591 | 1,116 / 1,106 |

The repair recovered 0.700 ns of worst setup slack. Slow-corner total negative slack improved from −2,355.893 ns to −1,434.077 ns. Setup still fails at 60 MHz. No hold violations were reported. The worst recovery and removal slacks in the slow report were +8.251 ns and +4.175 ns.

The worst path now runs from shared timer bit 18 through the context 1 wait-target comparison to `core.regs[4][7]`. Its comparison gate `_36319_/Y` occurs on 499 of the 1,000 reported failing paths. The original slot 0 deadline gate `_35888_/X` occurs on none of those paths. These are capped report counts, not unique endpoint counts or proof that the original path passes. See the [path summary](EVAL-036/path-counts.txt).

The die footprint is unchanged. Routing DRC and the critical disconnected-pin check passed. Antenna metrics report zero violating nets and pins. Magic DRC and LVS did not run. Slow-corner slew violations rose from 2 to 3. Maximum capacitance violations fell to 73 fast, 67 typical, and 64 slow.

Do not adopt this run. The wait-target comparison still limits timing, so [EVAL-038](EVAL-038-chg021-post-global-route-repair.md) combines the same physical repair with CHG-021's registered wait predicates.
