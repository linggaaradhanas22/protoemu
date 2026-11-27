# CHG-023 — Select request data before late retry qualification
- Status: approved
- Size: small
- Affects: BLK-CORE, TEST-UNIT-001, TEST-INT-001, TEST-INT-002, TEST-SYS-001, TEST-SYS-002, TEST-SYS-012

Under Lingga's timing-closure authorization, test another cut in the arbitration path. On CHG-022, replace the late `retry` selector for drive payload and egress word with the registered `fetch_live` selector. Leave all valid, push, readiness, and arbitration logic unchanged. On valid execute transfers `fetch_live` is one. On valid retry transfers it is zero. The receiving blocks discard the data when no transfer occurs.

Candidate `c32e04f` is isolated on `experiment/chg023`. Compare against its CHG-022 parent in [EVAL-039](../evals/EVAL-039-early-request-data-select.md). Do not adopt without timing and behavior checks.
