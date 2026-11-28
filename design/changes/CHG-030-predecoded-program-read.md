# CHG-030 — Predecode the program read address
- Status: approved
- Size: small
- Affects: BLK-PROGRAM, TEST-UNIT-002, TEST-INT-001, TEST-INT-002, TEST-SYS-001, TEST-SYS-002, TEST-SYS-012

CHG-029's worst path runs through issue arbitration into bit 0 of the program read address. Replace the binary read mux with a two-stage, one-hot read across eight 16-word banks. Keep the storage, write port, read-register enable, response flags, and edge unchanged. Measure whether this improves the routed fetch path without worsening execute timing or exceeding the 8×4 footprint. Keep the trial isolated.
