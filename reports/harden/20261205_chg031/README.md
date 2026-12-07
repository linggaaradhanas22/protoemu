# CHG-031 routed timing evidence

`TEST-SYS-001` uses this record for `main` after TASK-131. It checks the exact `chg031-final` archive, not a new build. The [layout manifest](../../../design/evals/EVAL-053/chg031-final-layout.sha256) identifies the ODB, SPEF and netlists. The [candidate precheck report](../../precheck/20261205_chg031/README.md) identifies the GDS and source revision `7dd55ca`. TASK-131 confirmed `src/` and `info.yaml` are byte-identical to that revision.

| Corner | Setup slack (ns) | Hold slack (ns) |
|---|---:|---:|
| Fast | +9.860729 | +0.100439 |
| Typical | +6.202381 | +0.274916 |
| Slow | +0.164674 | +0.588325 |

Worst slack is positive at all three corners, with no reported setup or hold violations. From the archived ODB and SPEF, OpenROAD in `ghcr.io/librelane/librelane:3.1.0.dev4` reproduced the timing metrics with the original final SDC and IHP PDK `89d42ee6d2fd9b50b86a1aada6fee6673c3e6008`. The saved `clock.rpt` and `check_setup.txt` excerpts record the 16.666599 ns period and no constraint diagnostics. The Tcl and full logs are local in `runs/task131/`. The [input manifest](inputs.sha256) binds the tested sources and report excerpts to this evidence.

Run `bash scripts/sim.sh COCOTB_TEST_FILTER=test_routed_timing` to check these records. The test does not run a new hardening flow. The EVAL-051 evidence remains unchanged on `g6-verified`.
