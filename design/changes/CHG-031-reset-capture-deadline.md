# CHG-031 — Reset the capture deadline registers
- Status: done
- Size: small
- Affects: BLK-CAPTURE, TEST-UNIT-004, TEST-INT-001, TEST-INT-002, TEST-SYS-001, TEST-SYS-002, TEST-SYS-014, TEST-ACC-014

Try resetting the two stored capture deadlines to zero using `rst_n`. The G6 netlist can propagate an unknown old deadline through its mapped reload cone, even on an arm that writes a known deadline. Leave the arm and observation edges, guard behavior, flush, and interfaces unchanged. Keep the trial separate from the G6 tag. It must pass the unchanged four-state pad test on a mapped netlist. If it does, check its own routed timing, electrical and physical results before considering adoption.

Lingga asked for the four-state pad failure to be resolved. This is a small, block-local change recorded under that direction. It does not change an interface, a spec, or an encoding.

Lingga chose to apply the verified reset to `main` in TASK-131. The RTL and build metadata match `7dd55ca`, the source of the prechecked `chg031-final` archive. The G6 tag and archived layout were not changed.
