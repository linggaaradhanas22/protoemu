# EVAL-030 — Repair fanout and timing after global routing
- Status: running
- Traces to: SPEC-PHY-001, BLK-HOST, BLK-CORE, BLK-DRIVE, BLK-CAPTURE, BLK-PADS
- Compares: EVAL-029 baseline versus additional OpenROAD repair after global routing
- Model: Frozen RTL `1ad975f`, LibreLane 3.1.0.dev4, 8×4 tiles and 16.667 ns clock period

Use the archived run's global-route checkpoint as the starting point for the candidate. Enable `RUN_POST_GRT_DESIGN_REPAIR` and `RUN_POST_GRT_RESIZER_TIMING` for this run only. The first pass can modify buffers and cell sizing based on global-route parasitics. The second repairs setup and hold. Resume through detailed routing and extracted timing. Do not change RTL, clock constraints, timing exceptions, or the tracked Tiny Tapeout configuration.

Run from the repository root while the baseline workspace is available:

```sh
bash design/evals/EVAL-030/run.sh
```

Compare the per-corner setup and hold, violating endpoints, fanout and capacitance violations, asynchronous checks, physical checks, and the identity of the worst paths. Use `compare.py` with the baseline and candidate `final/metrics.json` files, in that order. Keep candidate reports separate from sign-off evidence until a candidate meets the requirements and is accepted for the canonical flow.

The IHP 8×4 DEF provides a 1,724.16 µm × 710.64 µm die. The current automated test has a separate issue: `test/test_system_timing.py` calculates the tile area using 202 µm × 155 µm per tile, which would reject the template die even after timing closes. Check the candidate against the IHP DEF here. Correct the sign-off test separately; it is unchanged in this trial.

## Functional sanity checks

All five selected RTL simulations passed on the unchanged source, including TEST-INT-002, reset, reload, and PS/2. The composed reset proof passed its base case but timed out during induction. These tests do not certify the candidate netlist or its timing.
