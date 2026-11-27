# CHG-018 — Repair enable and flush distribution before pipelining
- Status: done
- Size: medium
- Affects: BLK-HOST, BLK-CORE, BLK-DRIVE, BLK-CAPTURE, BLK-PADS, TEST-SYS-001

## Reason

[EVAL-029](../evals/EVAL-029-routed-path-attribution.md) found that 940 of the 1,000 reported failing data paths start at `host.enabled`. Of those, 489 end outside the core. A core-only pipeline cannot repair the host-to-host paths. The drive-to-capture and drive-to-core path groups also need a check after rerouting.

## Proposed change

Try physical fanout repair on the existing enable/flush cone first, with the existing RTL and the 16.667 ns clock constraint. Compare routed per-corner timing and path groups against EVAL-029. If flow tuning does not help, evaluate same-cycle local control distribution before proposing an RTL change. Do not register `flush` or add a cycle to `STOP`, deselect, or fault handling. Preserve the tile limit, programming model, and instruction and host encodings.

Accept only with positive routed setup and hold, zero setup and hold violations, and passing recovery/removal and physical checks. Check the safe-edge tests, reset proof and protocol regressions before sign-off. Any RTL change reopens TEST-SYS-012.

## Approval

Lingga approved the physical fanout trial. Use per-run overrides and keep TASK-092 paused while measuring the result. This approval does not apply to a later RTL change.

The trial completed in [EVAL-030](../evals/EVAL-030-post-route-repair.md). The candidate misses slow-corner setup by 4.205 ns and was not adopted. The change is closed as an experiment, not as timing closure. Follow-up RTL work requires approval of [CHG-019](CHG-019-local-control-distribution.md).
