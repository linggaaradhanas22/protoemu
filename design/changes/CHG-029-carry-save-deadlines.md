# CHG-029 — Shorten the core deadline sums
- Status: approved
- Size: small
- Affects: BLK-CORE, TEST-UNIT-001, TEST-INT-001, TEST-INT-002, TEST-SYS-001, TEST-SYS-002, TEST-SYS-012

CHG-023's worst paths launch from an opcode bit and cross timing arithmetic before qualifying writes. Test carry-save addition for the fresh deadline and timeout. Keep `offset + imm` for the separate range check. The same 24-bit modular sums must reach the same receivers on the same edges. Keep the trial on `experiment/chg029`; do not adopt it without routed and functional evidence.
