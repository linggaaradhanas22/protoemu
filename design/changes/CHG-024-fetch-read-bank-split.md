# CHG-024 — Separate the execute read-bank selector
- Status: approved
- Size: small
- Affects: BLK-CORE, TEST-UNIT-001, TEST-INT-001, TEST-INT-002, TEST-SYS-001, TEST-SYS-002, TEST-SYS-012

Try a separate local read-bank flop under Lingga's timing-closure authorization. EVAL-037 traced 834 failing reported paths back to `core.fetch_ctx`. Candidate `9cee7ed` keeps that flop for control and latches the inverse bank for execute operands on the same fetch edge. The two reset values match electrically but are not complementary while idle, so synthesis cannot replace the read-bank flop with an inverter on the control flop for all states. The active instruction still reads the same bank. No stage, interface, constraint, or visible edge changes.

Keep this candidate isolated. Compare against CHG-022 in [EVAL-041](../evals/EVAL-041-fetch-read-bank-split.md).
