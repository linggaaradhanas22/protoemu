# CHG-029 — Shorten the core deadline sums
- Status: approved
- Size: small
- Affects: BLK-CORE, BLK-DRIVE, BLK-CAPTURE, TEST-UNIT-001, TEST-UNIT-003, TEST-UNIT-004, TEST-INT-001, TEST-INT-002, TEST-SYS-001, TEST-SYS-002, TEST-SYS-012

CHG-023's worst paths launch from an opcode bit and cross timing arithmetic before qualifying writes. Test carry-save addition for the fresh deadline and timeout. Keep `offset + imm` for the separate range check. The same 24-bit modular sums must reach the same receivers on the same edges. Keep the trial on `experiment/chg029`; do not adopt it without routed and functional evidence.

Lingga approved adoption for G6 verification only. Adoption takes the complete `c4779f4` RTL tree, including the inherited CHG-019 through CHG-023 changes. It does not take the experiment's test changes. The physical artifact is the exact 100-buffer EVAL-051 layout. See the [adoption record](../../reports/harden/20261204_eval051/README.md) and [EVAL-052](../evals/EVAL-052-chg029-candidate-verification.md) for the checks that remain open.
