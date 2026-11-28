# CHG-028 — Qualify fetch data after the read register
- Status: approved
- Size: small
- Affects: BLK-PROGRAM, BLK-CORE, TEST-INT-001, TEST-INT-002, TEST-SYS-001, TEST-SYS-002, TEST-SYS-012

CHG-027's worst path runs from `core.fault_pending` into the registered instruction. Test a read register that samples the addressed word without waiting for fetch qualification. The unchanged registered valid and fault flags expose the word only for a successful response. Invalid or faulted responses carry zero instead of the last read word. The store's valid data, fault flags, and response edge do not change.

The candidate stays on `experiment/chg028`. Run the checks in [EVAL-046](../evals/EVAL-046-fetch-data-qualification.md) before considering adoption.
