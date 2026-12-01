# EVAL-049 — Repair setup after global routing on CHG-029
- Status: running
- Traces to: SPEC-PHY-001, BLK-CORE, BLK-PROGRAM
- Compares: Standard CHG-029 `c4779f4` versus the same RTL with post-global-route timing repair
- Model: LibreLane 3.1.0.dev4, IHP 8×4, 16.667 ns, extracted STA

CHG-029 gives a clean detailed route with −1.650 ns worst setup slack and 306 failing endpoints at the slow corner. CHG-030 has yet to finish detailed routing, so use the known routable design to test setup repair directly. Start from its global-route checkpoint. Enable post-global-route timing repair, set a 0.20 ns setup margin, and request repair across all failing endpoints. Keep the normal hold repair, original routing settings, clock constraint, and footprint. Prior repair on CHG-022 regressed timing (EVAL-040), so require extracted results before judging this trial.

```sh
bash design/evals/EVAL-049/repair.sh "$HOME/protoemu-chg029.gt9ZO0/runs/chg029"
```

The run is at `runs/chg029/repair.2gtkkL/` with a 55 minute limit. Compare setup and hold at each corner, failing endpoints, routing DRC, antenna, and electrical checks with EVAL-047. Extracted STA is not full sign-off. Neither CHG-030 run was stopped for this trial.
