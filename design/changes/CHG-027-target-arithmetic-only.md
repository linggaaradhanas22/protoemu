# CHG-027 — Test target arithmetic without the wait-payload change
- Status: approved
- Size: small
- Affects: BLK-CORE, TEST-UNIT-001, TEST-INT-001, TEST-INT-002, TEST-SYS-001, TEST-SYS-002, TEST-SYS-012

Try the CHG-026 arithmetic change on CHG-023, the candidate with the best routed setup slack. Keep CHG-023's wait-payload writes and all cycle behavior. Candidate `d37c56a` is isolated on `experiment/chg027`. See [EVAL-045](../evals/EVAL-045-target-arithmetic-only.md).
