# CHG-025 — Capture wait payload before stall qualification
- Status: approved
- Size: small
- Affects: BLK-CORE, TEST-UNIT-001, TEST-INT-001, TEST-INT-002, TEST-SYS-001, TEST-SYS-002, TEST-SYS-012

On CHG-023, the worst slow path ends at a wait-payload flop after opcode decode and late timing checks. Let an in-flight fetch write its own context's wait payload without waiting for stall qualification. The context has no pending wait while its fetch is live. `wait_kind` still decides whether that payload is used and still changes on the original edge. The other context's live wait payload is not touched.

Try candidate `ad992dc` on `experiment/chg025` under Lingga's timing-closure authorization. Keep the same priorities for flush, fault, launch, retirement, and wait installation. See [EVAL-043](../evals/EVAL-043-early-wait-payload.md). Do not adopt on exploratory results alone.
