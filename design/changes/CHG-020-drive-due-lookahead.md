# CHG-020 — Compute drive slot deadline matches one cycle ahead
- Status: approved
- Size: small
- Affects: BLK-DRIVE, TEST-UNIT-003, TEST-INT-001, TEST-INT-002, TEST-SYS-001, TEST-SYS-002, TEST-SYS-012

[EVAL-032](../evals/EVAL-032-drive-due-path.md) traces 884 of 1,000 reported failing paths through the drive queue's slot 0 deadline comparison. Prototype four local deadline-match bits on an isolated branch based on `52fd92d`. Do not change a port, add an externally visible cycle, or alter admission, retry, flush, or fault rules. Leave `main` and the 60 MHz target unchanged.

Compute the next-cycle match for the held and incoming deadlines in parallel. Select the incoming match when allocation wins, including when the incoming deadline is one cycle away and the slot was due on the current edge. Test the four-slot timing and exact pad edges against the frozen RTL, rerun the reset proof, then synthesize and reroute. Compare the remaining path groups and check any new lookahead-register paths before considering a core pipeline or adoption.

Lingga approved the isolated prototype on 2026-11-27. Adoption still requires review. The candidate is `7a44efc` on `experiment/chg020`; `main` keeps the frozen RTL. See [EVAL-033](../evals/EVAL-033-drive-lookahead-trial.md) for candidate evidence.

The trial passed the selected functional checks but still fails routed 60 MHz setup at −3.178 ns with 1,115 violating endpoints. Worst slack is 0.106 ns worse than CHG-019. The reported failures now run through the core wait-target comparisons. Keep CHG-020 unmerged. The approval covers this prototype only, not a follow-on change.
