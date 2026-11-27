# CHG-026 — Add the timing immediate after the target base
- Status: approved
- Size: small
- Affects: BLK-CORE, TEST-UNIT-001, TEST-INT-001, TEST-INT-002, TEST-SYS-001, TEST-SYS-002, TEST-SYS-012

CHG-023's slow paths run through opcode decode and timestamp arithmetic. Candidate `2c308f8`, based on CHG-025, adds the saved stamp to the offset in parallel with immediate decode. The immediate then feeds only the final target adder. The target still wraps at 24 bits. The separate relative-offset sum still feeds the original range and validity checks. No cycle, interface, or encoding changes.

Keep the candidate isolated and compare its routed paths against CHG-025 in [EVAL-044](../evals/EVAL-044-late-timing-immediate.md).
