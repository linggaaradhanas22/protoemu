# EVAL-028 — Routed timing after the asynchronous-reset change
- Status: done
- Traces to: SPEC-PHY-001, CHG-017, BLK-CORE
- Compares: synchronous reset (EVAL-027), asynchronous reset, and asynchronous reset with clean enables
- Model: LibreLane hardening at `CLOCK_PERIOD` 16.667 ns

## Question

Does moving the flop resets to the asynchronous reset pin, and removing
`rst_n` from combinational enables, recover the 60 MHz setup failure found in
[EVAL-027](EVAL-027-routed-timing.md)?

## Method

Three hardening runs on the 8×4 template with the `ihp-sg13cmos5l` PDK:

| Run | RTL change | Report |
|---|---|---|
| 1 | none (synchronous reset) | [20261124_0650](../../reports/harden/20261124_0650) |
| 2 | async reset only | not archived (setup −3.985 ns) |
| 3 | async reset, `rst_n` removed from `flush`, `enabled`, `go`, `fault_safe`, `can_write` | [20261124_1106](../../reports/harden/20261124_1106) |

## Results

| Run | Setup WNS slow (ns) | Setup violations | Hold WNS fast (ns) | Hold violations |
|---|---:|---:|---:|---:|
| 1 | −4.054 | 1177 | −0.0097 | 1 |
| 2 | −3.985 | 1177 | +0.105 | 0 |
| 3 | −4.786 | 1167 | +0.105 | 0 |

- Hold is fixed by run 2 and stays fixed.
- Run 2 left every failing path starting at `rst_n`, because `flush` and the
  block enables still combined `rst_n` combinationally.
- In run 3 the worst path is register to register: 22.165 ns arrival against a
  17.38 ns requirement, about 15 levels of ALU-style logic with slews above
  0.5 ns and one 0.82 pF net. Of the 1,996 reported paths, 1,000 start at a
  flop and 996 at `rst_n`.
- The `rst_n` paths in run 3 are reset recovery: the reset net reaches about
  5,000 flop reset pins without a balanced buffer tree.
- Die 1724 × 711 µm, 55.8 % utilization, 4,992 flops. DRC, LVS and antenna pass.

## Conclusion

The reset change did what it was meant to do: reset no longer drives the worst
data path, and hold passes. It is not sufficient for 60 MHz. The original
interpretation attributed the remaining 4.8 ns to the shared core's execute
path and assumed that reset recovery still failed. [EVAL-029](EVAL-029-routed-path-attribution.md)
mapped the routed flop names back to RTL: the worst path starts at
`host.enabled`, and the reported recovery checks meet timing. The measured
slack in the results table is unchanged.

At 60 MHz the chip needs roughly 5 ns more than the current netlist provides.
A lower clock target would close it without an RTL change, but that is a
specification decision.

## Limits

- Only the default corner set was run.
- Placement and resizing differ between runs, so the deltas mix the RTL change
  with flow noise; the floating reset-path attribution is stable across all three.
- Gate-level simulation has not run on any of these netlists.
