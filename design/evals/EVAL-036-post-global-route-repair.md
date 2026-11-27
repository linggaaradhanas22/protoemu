# EVAL-036 — Repair timing after global route on CHG-019
- Status: running
- Traces to: SPEC-PHY-001, BLK-CORE, BLK-DRIVE, BLK-CAPTURE
- Compares: CHG-019's standard run versus repair from its own global-route checkpoint
- Model: LibreLane 3.1.0.dev4, IHP 8×4, 16.667 ns, extracted STA only

CHG-019 remains the best completed RTL trial by slow-corner worst setup slack. EVAL-030 tested extra repair on frozen RTL, before the local flush changes. Test repair on CHG-019 from the original checkpoint instead. Enable post-global-route design repair and timing repair, with a 0.20 ns setup repair margin. This does not change the clock period, constraints, or tracked flow settings.

```sh
bash design/evals/EVAL-036/post_grt.sh "$HOME/protoemu-chg019.CyAASO/runs/chg019"
```

Extracted STA is pending. Compare setup, hold, and electrical checks across all corners. This exploratory run stops at extracted STA and cannot stand in for DRC, LVS, or a complete hardening run.
