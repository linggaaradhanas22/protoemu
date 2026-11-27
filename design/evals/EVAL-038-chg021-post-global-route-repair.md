# EVAL-038 — Repair timing after global route on CHG-021
- Status: running
- Traces to: SPEC-PHY-001, BLK-CORE, BLK-DRIVE, BLK-TIMER
- Compares: Standard CHG-021 `2cdabb7` versus CHG-021 with EVAL-036 physical repair
- Model: LibreLane 3.1.0.dev4, IHP 8×4, 16.667 ns, extracted STA only

On CHG-019, the same repair recovered 0.700 ns, but the worst path still went through a core wait-target comparison. Test the physical repair with CHG-021's registered wait predicates. Use that candidate's own global-route checkpoint. No RTL or tracked flow settings change.

```sh
bash design/evals/EVAL-036/post_grt.sh "$HOME/protoemu-chg021.9sQ8oO/runs/chg021"
```

Extracted timing is pending. Compare to standard CHG-021 and to the repaired CHG-019 run. A clean timing result would still need the remaining physical checks and a sign-off review.
