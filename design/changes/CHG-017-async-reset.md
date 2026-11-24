# CHG-017 — Reset the flops asynchronously
- Status: approved
- Size: medium
- Affects: BLK-CORE, BLK-HOST, BLK-PROGRAM, BLK-DRIVE, BLK-CAPTURE, BLK-TIMER, BLK-PADS, TEST-SYS-012

## Reason

[EVAL-027](../evals/EVAL-027-routed-timing.md) shows that the routed design
misses 60 MHz because every failing setup path starts at `rst_n`. The blocks
write `if (!rst_n)` inside `always @(posedge clk)`, so synthesis builds a
reset-enable mux on every flop data input; `rst_n` fans out through
combinational logic to about 5,000 data pins.

## Change

Every flop resets from `rst_n` on a `negedge rst_n` sensitivity term, so the
reset reaches the flop reset pin instead of the data path. Flush, fault and
start remain synchronous clears. `program_store` gains a one-flop
`reset_released` gate for its write enable so `rst_n` is no longer used
synchronously in that module.

Observable behavior changes only in the first instant after `rst_n` falls:
outputs clear immediately instead of at the next rising edge. SPEC-RST-001
still holds. The block unit tests were updated to expect the asynchronous
clear.

The first retry still failed setup because `rst_n` reached flop data through
combinational enables: the loader's `flush` and `enabled`, the drive and
capture `enabled`, the core's `go` and `fault_safe`, and the payload
`can_write`. Those signals now depend only on `selected`, `flush`, fault and
start. Queue capacity no longer drops during reset; the flops are held by
their reset pins instead.

## Evidence

- EVAL-027: all 1,000 reported setup paths start at `rst_n`; the worst spends
  about 17.4 ns in reset-enable logic.
- The reset formal proof (`scripts/formal_reset.sh compose`) still passes.
- The full system suite and a new 60 MHz hardening run must pass before this
  change is closed.

## Approval

Lingga chose this fix on 2026-11-24, keeping the 60 MHz target.
