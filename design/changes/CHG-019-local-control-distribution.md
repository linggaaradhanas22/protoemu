# CHG-019 — Distribute run and flush control locally
- Status: done
- Size: medium
- Affects: BLK-HOST, BLK-CORE, BLK-DRIVE, BLK-CAPTURE, BLK-PADS, TEST-SYS-001, TEST-SYS-002, TEST-SYS-012

## Reason

[EVAL-030](../evals/EVAL-030-post-route-repair.md) improved slow-corner setup by 0.581 ns but still missed 60 MHz by 4.205 ns. The worst path starts at `host.enabled`. More than half of the reported paths end outside the core, so a core pipeline would not address them.

## Proposed change

Prototype block-local enable and flush logic on a separate candidate. Reduce the load on the shared host control path, and inspect the synthesized netlist to confirm that synthesis did not merge the local logic back into one path. Keep the two-flop external synchronizer, the same safe edges for `STOP`, deselect, and fault, the 60 MHz target, and the frozen encodings. Do not add a pipeline stage in this trial.

Compare the candidate against `1ad975f` for cycle-level behavior, including coincident safe edges. Rerun the reset proof, contention and protocol regressions, and extracted timing at every required corner. Check the IHP tile fit and the physical checks before adopting any candidate. A production RTL change reopens TEST-SYS-012.

## Approval

Lingga approved an isolated prototype on 2026-11-27. This does not authorize adopting the prototype or changing the 60 MHz target. The frozen RTL is unchanged on `main`.

The prototype passed the selected functional checks and reset proof. [EVAL-031](../evals/EVAL-031-local-flush.md) measured a 1.714 ns setup gain over the frozen baseline, but the prototype still misses 60 MHz by 3.072 ns. The trial is complete and was not merged.
