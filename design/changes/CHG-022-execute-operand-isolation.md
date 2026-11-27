# CHG-022 — Separate execute operands from retry arbitration
- Status: approved
- Size: small
- Affects: BLK-CORE, TEST-UNIT-001, TEST-INT-001, TEST-INT-002, TEST-SYS-001, TEST-SYS-002, TEST-SYS-012

Under Lingga's timing-closure authorization, try an isolated change to the operand selectors. Use the latched fetch context for execute operands and the live scheduler choice for retry operands. EVAL-033 shows that scheduler decisions reach distant register and queue endpoints. The old shared operand selectors also feed execute arithmetic, although retry cannot execute a newly fetched instruction on that edge.

Candidate `3236099` adds no pipeline stage. Keep arbitration, live readiness, queue acceptance, and visible edges unchanged. Compare with the CHG-021 parent before considering adoption. See [EVAL-037](../evals/EVAL-037-execute-operand-isolation.md).
