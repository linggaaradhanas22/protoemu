# EVAL-030 — Repair fanout and timing after global routing
- Status: done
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

## Routed results

The candidate `runs/chg018-postgrt.tH08eA` completed detailed routing and extracted STA. LibreLane saved the final views and exited with a deferred slow-corner setup error. See the [raw metrics](EVAL-030/candidate-metrics.json) and [path summary](EVAL-030/path-counts.txt).

| Corner | Setup slack, baseline → trial (ns) | Hold slack, baseline → trial (ns) | Setup violations, baseline → trial |
|---|---:|---:|---:|
| Fast | +7.673 → +7.911 | +0.105 → +0.106 | 0 → 0 |
| Typical | +3.052 → +3.434 | +0.284 → +0.285 | 0 → 0 |
| Slow | −4.786 → −4.205 | +0.603 → +0.604 | 1,167 → 1,164 |

The trial gained 0.581 ns of worst setup slack but removed only three violating endpoints. Host-origin paths occupy all 1,000 entries in the capped slow-corner report, with 526 ending outside the core. The worst path is `host.enabled` → `core.regs[6][1]`. The drive-origin paths no longer appear in the capped report; this does not establish that they pass.

Hold, reported recovery/removal, routing DRC, Magic DRC, LVS, and antenna checks passed. The die dimensions are unchanged. Maximum fanout violations rose from 354 to 355; maximum capacitance violations dropped from 55 to 46 but remain. The repair steps emitted missing-route warnings while estimating parasitics; final routing reported zero critical disconnected pins. The comparison uses extracted results, not the intermediate estimates.

Do not adopt this candidate for sign-off. Recommend [CHG-019](../changes/CHG-019-local-control-distribution.md) before returning to a core pipeline. No tracked RTL or flow configuration changed.

## Functional sanity checks

All five selected RTL simulations passed on the unchanged source, including TEST-INT-002, reset, reload, and PS/2. The composed reset proof passed its base case but timed out during induction. These tests do not certify the candidate netlist or its timing.
