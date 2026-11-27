# CHG-021 — Register next-cycle core wait predicates
- Status: proposed
- Size: small
- Affects: BLK-CORE, TEST-UNIT-001, TEST-INT-001, TEST-INT-002, TEST-SYS-001, TEST-SYS-002, TEST-SYS-012

[EVAL-033](../evals/EVAL-033-drive-lookahead-trial.md) locates the remaining reported slow-corner paths in the core wait-target comparisons. [EVAL-034](../evals/EVAL-034-core-wait-lookahead.md) checks a register cut in a reduced scheduler model. Lingga approved the model only.

Propose an isolated RTL trial on CHG-020. Register `pending_future` and `guard_hit` for each context. Use the target that will occupy the wait at the next edge. Keep current credit, readiness, and safe controls in the same-cycle path. Do not change interfaces, encodings, the clock target, the tile footprint, or the edges of retries and pad updates. No merge is included.

Before considering adoption, compare exact edges against frozen `1ad975f`. Run lint, directed wait tests, the candidate reset proof, and hardening. Check setup into and out of the new registers and compare routed timing with CHG-019 and CHG-020. The baseline proof timeout remains separate.
